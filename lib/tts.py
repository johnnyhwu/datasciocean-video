"""逐句旁白合成：本機 VoxCPM2（mlx-community/VoxCPM2-bf16，Apache-2.0），複製使用者本人的聲音。長片與 Short 共用。

用法：uv run python lib/tts.py <影片 ID> [--only s1,s2] [--force] [--candidates 1 --steps 10（草稿）]

- 讀 videos/<id>/script.json：每句 `say`（唸法稿；省略就用 `display`）、`speaker`。`style` 對這個模型沒有作用，不會送進去。
- 設定在 config/voice.json：參考錄音、逐字稿、steps、cfg、candidates。參考錄音是使用者的聲音，不進 git。
- Mode 3 Continuation（prompt_audio＋prompt_text）。每句抽 N 次，用 Whisper 轉錄相似度 65%＋WavLM 聲紋相似度 35%－健康度扣分，自動挑最高分。
- 快取：檔名 = sha256(送出的文字, 參考錄音內容, 參考逐字稿, 模型, steps, cfg, candidates)。內容沒變就不重做；每句做完就存檔，中斷後跑同一個指令會接續。
- 產出：out/<id>/audio/<句 id>.wav（24 kHz 單聲道 PCM_16，已修剪頭尾靜音）與 out/<id>/audio/report.json（每句時長與挑軌分數）。
- 沒有固定 seed，重跑就是重骰；同一句失敗 3 次就停下回報。避雷清單見 .agents/skills/narrate/SKILL.md。
"""
import argparse
import difflib
import hashlib
import json
import os
import re
import sys
import time
import wave
from math import gcd
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from checks.stt import MODELS as STT_MODELS, norm  # noqa: E402
from paths import ROOT, load_script, out_dir  # noqa: E402

os.environ.setdefault("HF_HUB_OFFLINE", "1")
SR = 24000
STT_MODEL = STT_MODELS["whisper"]
SV_MODEL = "microsoft/wavlm-base-plus-sv"
CFG_LIMIT = 2.5         # 到這個值以上，長句後半會出現低頻底噪與金屬嗡聲
CPS_RANGE = (4.0, 8.0)  # 健康語速（字元／秒），只用來挑軌，不是放行標準
MAX_FAILS = 3

# 著：讀 zhù 的詞保留，其餘（助詞 zhe、zháo、zhuó）一律改成「着」，避免誤讀。
# 「著名」「著作」後面接特定字時是「跟著＋名單」「看著＋作業」，不算 zhù。
_ZHU = re.compile(
    r"[显名原巨专论编合土卓昭拙译遗新]著"
    r"|著(?:名(?![单字额次片])|作(?![业者法用答])|称|述|书|录|者)")
_CC = None


# ---------------- 文字 ----------------
def preprocess(text: str) -> str:
    """只處理送進 TTS 的文字：繁轉簡、著→着。報表、字幕與回聽比對仍用原稿。"""
    global _CC
    if _CC is None:
        from opencc import OpenCC
        _CC = OpenCC("t2s")
    s = _CC.convert(text)
    keep = {i for m in _ZHU.finditer(s) for i in range(*m.span())}
    return "".join("着" if c == "著" and i not in keep else c for i, c in enumerate(s))


def load_voice(speaker="narrator", **override) -> dict:
    voices = json.loads((ROOT / "config/voice.json").read_text())
    v = voices[speaker]
    v = {**voices[v["same_as"]], **v} if "same_as" in v else dict(v)
    v.update({k: x for k, x in override.items() if x is not None})
    if v["cfg"] >= CFG_LIMIT:
        sys.exit(f"cfg={v['cfg']} 不能用：{CFG_LIMIT} 以上會有底噪與金屬聲。")
    if v["candidates"] < 1 or v["steps"] < 1:
        sys.exit("candidates 與 steps 至少是 1。")
    ref = ROOT / v["ref_audio"]
    if not ref.is_file():
        sys.exit(f"缺少參考錄音 {v['ref_audio']}（不進 git）。worktree 要從主 clone 連結，見 docs/setup.md。")
    v["ref_path"], v["ref_hash"] = str(ref), hashlib.sha256(ref.read_bytes()).hexdigest()
    return v


def spoken(s: dict) -> str:
    return s.get("say") or s["display"]


def key_of(text: str, v: dict) -> str:
    parts = [preprocess(text), v["ref_hash"], preprocess(v["ref_text"]), v["model"], v["steps"], v["cfg"], v["candidates"]]
    return hashlib.sha256(json.dumps(parts, ensure_ascii=False).encode()).hexdigest()[:20]


# ---------------- 音訊 ----------------
def resample(x: np.ndarray, a: int, b: int) -> np.ndarray:
    if a == b:
        return x.astype(np.float32)
    from scipy.signal import resample_poly
    g = gcd(a, b)
    return resample_poly(x, b // g, a // g).astype(np.float32)


def trim(x: np.ndarray, thr_db=-45, pad=0.05) -> np.ndarray:
    hop = int(0.01 * SR)
    e = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2) + 1e-12) for i in range(0, len(x), hop)])
    on = np.where(20 * np.log10(e) > thr_db)[0]
    if len(on) == 0:
        raise RuntimeError("音檔是靜音")
    a = max(0, on[0] * hop - int(pad * SR))
    b = min(len(x), (on[-1] + 1) * hop + int(pad * SR))
    return x[a:b]


def write_wav(path: Path, x: np.ndarray):
    tmp = Path(path).with_suffix(".part")   # 先寫暫存再改名，中斷時不會留下半個快取檔
    with wave.open(str(tmp), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
    tmp.replace(path)


def wav_dur(path: Path) -> float:
    with wave.open(str(path)) as w:
        return w.getnframes() / w.getframerate()


def health(raw: np.ndarray, x: np.ndarray, text: str) -> tuple[float, bool, float]:
    """(扣分, 尾音是否被截斷, 語速)。尾音看修剪前的最後 50 ms，語速看修剪後。"""
    tail = np.sqrt(np.mean(raw[-int(.05 * SR):] ** 2))
    clipped = bool(tail > .4 * np.sqrt(np.mean(raw ** 2)))
    cps = len(text) / (len(x) / SR)
    return .08 * clipped + .05 * (not CPS_RANGE[0] <= cps <= CPS_RANGE[1]), clipped, cps


# ---------------- 模型 ----------------
class Engine:
    """一次載入、整批重用。只有真的要合成時才建立。"""

    def __init__(self, v: dict):
        from mlx_audio.tts.utils import load_model
        self.v = v
        self.tts = load_model(v["model"])
        self.ref_text = preprocess(v["ref_text"])
        self.stt = None

    def _load_judges(self):
        import soundfile as sf
        from mlx_audio.stt.utils import load_model
        from transformers import AutoFeatureExtractor, WavLMForXVector
        self.stt = load_model(STT_MODEL)
        self.fe = AutoFeatureExtractor.from_pretrained(SV_MODEL)
        self.sv = WavLMForXVector.from_pretrained(SV_MODEL).eval()
        x, sr = sf.read(self.v["ref_path"], dtype="float32")
        self.ref_emb = self.embed(x if x.ndim == 1 else x.mean(1), sr)

    def embed(self, x, sr=SR):
        import torch
        with torch.no_grad():
            e = self.sv(**self.fe(resample(x, sr, 16000), sampling_rate=16000, return_tensors="pt")).embeddings[0].numpy()
        return e / (np.linalg.norm(e) + 1e-8)

    def generate(self, text: str) -> np.ndarray:
        send = preprocess(text)
        chunks = [resample(np.array(r.audio, dtype=np.float32).reshape(-1), r.sample_rate, SR) for r in self.tts.generate(
            text=send, prompt_audio=self.v["ref_path"], prompt_text=self.ref_text,
            inference_timesteps=self.v["steps"], cfg_value=self.v["cfg"],
            max_tokens=50 + 5 * len(send))]     # 每個 token 約 0.16 秒；上限防止短句停不下來
        if not chunks:
            raise RuntimeError("模型沒有回傳音訊")
        import mlx.core as mx
        mx.clear_cache()        # 每抽一次就還掉暫存，壓低尖峰記憶體
        return np.concatenate(chunks)

    def judge(self, x: np.ndarray, text: str) -> tuple[float, float, str]:
        if self.stt is None:
            self._load_judges()
        g = self.stt.generate(resample(x, SR, 16000), language="zh", temperature=0.0, condition_on_previous_text=False)
        sim = difflib.SequenceMatcher(None, norm(text), norm(g.text), autojunk=False).ratio()
        return sim, float(np.dot(self.embed(x), self.ref_emb)), g.text.strip()

    def best_of(self, text: str) -> tuple[np.ndarray, dict]:
        """抽 candidates 次，回傳最高分的（音訊, 分數資料）。失敗的抽籤補抽，累計 3 次就放棄這一句。"""
        n, best, fails, take = self.v["candidates"], None, 0, 0
        while take < n:
            try:
                raw = self.generate(text)
                x = trim(raw)
                pen, clipped, cps = health(raw, x, text)
                m = {"take": take + 1, "tail_clipped": clipped, "cps": round(cps, 2)}
                score = 1 - pen
                if n > 1:
                    sim, spk, heard = self.judge(x, text)
                    score = .65 * sim + .35 * spk - pen
                    m |= {"stt_sim": round(sim, 3), "spk_sim": round(spk, 3), "heard": heard}
            except Exception as e:  # noqa: BLE001
                fails += 1
                print(f"    第 {fails} 次失敗：{str(e)[:160]}", flush=True)
                if fails == MAX_FAILS:
                    raise
                continue
            take += 1
            m["score"] = round(score, 4)
            if best is None or score > best[1]["score"]:
                best = (x, m)
        return best


# ---------------- 整批 ----------------
def synth_sentences(sents: list, od: Path, only=(), force=False, **override) -> dict:
    """合成一批句子到 od/<id>.wav 與 od/report.json，回傳 report。長片與 Short 都走這裡。"""
    od, only = Path(od), set(only)
    unknown = only - {s["id"] for s in sents}
    if unknown:
        sys.exit(f"--only 有不存在的句子：{'、'.join(sorted(unknown))}")
    (od / "cache").mkdir(parents=True, exist_ok=True)
    rp = od / "report.json"
    rep = json.loads(rp.read_text()) if rp.exists() else {}
    voices, engines, t0, n_new = {}, {}, time.time(), 0
    for s in sents:
        if only and s["id"] not in only:
            continue
        spk = s.get("speaker", "narrator")
        if spk not in voices:
            voices[spk] = load_voice(spk, **override)
        v = voices[spk]
        text, k = spoken(s), key_of(spoken(s), v)
        cache, meta = od / "cache" / f"{k}.wav", od / "cache" / f"{k}.json"
        if force or not cache.exists():
            print(f"  {s['id']}：{text[:30]}…", flush=True)
            ek = (v["model"], v["ref_hash"], v["ref_text"])
            try:
                if ek not in engines:
                    engines[ek] = Engine(v)
                x, m = engines[ek].best_of(text)
            except Exception as e:  # noqa: BLE001
                sys.exit(f"{s['id']} 合成失敗，停下來回報使用者（已完成的句子都已存檔）。最後的錯誤：{str(e)[:300]}")
            meta.write_text(json.dumps(m, ensure_ascii=False))
            write_wav(cache, x)
            n_new += 1
            print("    " + " ".join(f"{a}={m[a]}" for a in ("take", "score", "stt_sim", "spk_sim", "cps") if a in m)
                  + ("  ⚠ 尾音疑似截斷" if m["tail_clipped"] else ""), flush=True)
        (od / f"{s['id']}.wav").write_bytes(cache.read_bytes())
        rep[s["id"]] = {"key": k, "dur": round(wav_dur(cache), 3), "text": text, "voice": Path(v["ref_audio"]).name, "model": v["model"],
                        **(json.loads(meta.read_text()) if meta.exists() else {})}
        rp.write_text(json.dumps(rep, ensure_ascii=False, indent=1))
    total = sum(rep[s["id"]]["dur"] for s in sents if s["id"] in rep)
    print(f"完成：新生成 {n_new} 句，用時 {time.time() - t0:.0f} 秒；旁白總長 {total:.1f} 秒（不含停頓）")
    return rep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vid")
    ap.add_argument("--only", default="")
    ap.add_argument("--force", action="store_true", help="忽略快取重新生成（重骰）")
    ap.add_argument("--candidates", type=int, help="每句抽幾次（預設看 config/voice.json；草稿用 1）")
    ap.add_argument("--steps", type=int, help="擴散步數（草稿用 10）")
    a = ap.parse_args()
    sents = [s for sc in load_script(a.vid)["scenes"] for s in sc["sentences"]]
    synth_sentences(sents, out_dir(a.vid) / "audio", filter(None, a.only.split(",")), a.force, candidates=a.candidates, steps=a.steps)


if __name__ == "__main__":
    main()
