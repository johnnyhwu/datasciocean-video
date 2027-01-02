"""v015 衍生 Short（沿用 v012 產線） 的輕量產線（9:16，雙片尾）。共用 lib/ 的 TTS、響度、ffmpeg 工具，只把路徑換到 short/。

用法（在 repo 根目錄）：
    uv run python videos/v015-bitter-lesson-tool-calling/short/build.py tts        # 本機 VoxCPM2 → out/<id>/short/audio/
    uv run python videos/v015-bitter-lesson-tool-calling/short/build.py timeline   # 實測時長 → short/timeline.json
    uv run python videos/v015-bitter-lesson-tool-calling/short/build.py render [-q l|h] [--scenes Main,OutroYT]
    uv run python videos/v015-bitter-lesson-tool-calling/short/build.py package    # 混音＋loudnorm → short-yt.mp4 / short-social.mp4
"""
import argparse
import json
import os
import re
import subprocess
import sys
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
VID = HERE.parent.name
sys.path.insert(0, str(ROOT / "lib"))
from paths import ffmpeg  # noqa: E402

OUT = ROOT / "out" / VID / "short"
FPS = 30
DEFAULT_TEMPO = 1.25
SEG_SCENE = {"main": "Main", "outro_yt": "OutroYT", "outro_social": "OutroSocial"}
FINAL = {"outro_yt": "short-yt.mp4", "outro_social": "short-social.mp4"}


def audio_dir(tempo):
    return OUT / ("audio" if abs(tempo - 1.0) < 1e-6 else f"audio-x{int(round(tempo * 100))}")


def atempo_chain(tempo):
    """將任意正數倍速拆成 ffmpeg atempo 允許範圍 [0.5, 2.0] 的保音高濾鏡鏈。"""
    parts, t = [], float(tempo)
    while t > 2.0:
        parts.append("atempo=2.0")
        t /= 2.0
    while t < 0.5:
        parts.append("atempo=0.5")
        t /= 0.5
    parts.append(f"atempo={t:.6g}")
    return ",".join(parts)


def spec():
    return json.loads((HERE / "script.json").read_text())


# ---------------- TTS ----------------
def cmd_tts(a):
    import tts as V
    sents = [s for g in spec()["segments"] for s in g["sentences"]]
    rep = V.synth_sentences(sents, OUT / "audio", filter(None, a.only.split(",")), a.force)
    for g in spec()["segments"]:
        print(g["id"], " ".join(f"{s['id']}={rep[s['id']]['dur']:.2f}" for s in g["sentences"] if s["id"] in rep))


# ---------------- 時間軸 ----------------
def cmd_timeline(a):
    sp = spec()
    tempo = round(float(a.tempo), 4)
    if tempo <= 0:
        sys.exit("--tempo 必須大於 0")
    adir = audio_dir(tempo)
    rp = OUT / "audio/report.json"
    rep = json.loads(rp.read_text()) if rp.exists() else {}
    import tts as V
    from textutil import units
    v = V.load_voice()
    est = []
    for g in sp["segments"]:            # 只認內容與聲音設定都對得上的實測；其餘用語速估算（--estimate）
        for s in g["sentences"]:
            k = V.key_of(V.spoken(s), v)
            cache = OUT / "audio/cache" / f"{k}.wav"
            if rep.get(s["id"], {}).get("key") != k and cache.exists():
                with wave.open(str(cache)) as w:
                    rep[s["id"]] = {"key": k, "dur": round(w.getnframes() / w.getframerate(), 3)}
                (OUT / "audio" / f"{s['id']}.wav").write_bytes(cache.read_bytes())
            if rep.get(s["id"], {}).get("key") != k:
                if not a.estimate:
                    sys.exit(f"{s['id']} 沒有對應的實測音檔；先跑 tts，或加 --estimate。")
                rep[s["id"]] = {"dur": round(units(s["say"]) / 4.1 / tempo, 3)}
                est.append(s["id"])
            elif abs(tempo - 1.0) >= 1e-6:
                adir.mkdir(parents=True, exist_ok=True)
                src = OUT / "audio" / f"{s['id']}.wav"
                dst = adir / f"{s['id']}.wav"
                subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(src), "-af", atempo_chain(tempo), str(dst)], check=True)
                with wave.open(str(dst)) as w:
                    rep[s["id"]] = {**rep[s["id"]], "dur": round(w.getnframes() / w.getframerate(), 3)}
    gap = sp.get("gap", 0.2)
    segs = {}
    for g in sp["segments"]:
        t = g.get("lead", 0.0)
        sents = []
        for s in g["sentences"]:
            d = rep[s["id"]]["dur"]
            caps, tot = [], sum(len("".join(c)) for c in s["caps"])
            c0 = t
            for c in s["caps"]:
                c1 = c0 + d * len("".join(c)) / tot
                caps.append({"lines": c, "start": round(c0, 3), "end": round(c1, 3)})
                c0 = c1
            sents.append({**s, "start": round(t, 3), "end": round(t + d, 3), "dur": d, "cap_t": caps})
            t += d + gap + s.get("hold", 0)
        t += g.get("tail", 0.0) - gap
        frames = round(t * FPS)
        segs[g["id"]] = {"scene": SEG_SCENE[g["id"]], "duration": round(frames / FPS, 3), "frames": frames, "sentences": sents}
    out = {"video": VID, "kind": "short", "tempo": tempo, "audio_dir": adir.name, "estimated": est,
           "fps": FPS, "width": 1080, "height": 1920, "segments": segs,
           "totals": {k: round(segs["main"]["duration"] + segs[k]["duration"], 3) for k in FINAL}}
    (HERE / "timeline.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"tempo={tempo}x  audio_dir={adir.name}")
    for k, v in segs.items():
        print(f"{k:13} {v['duration']:6.2f}s  " + " ".join(f"{s['id']}@{s['start']:.2f}" for s in v["sentences"]))
    for k, v in out["totals"].items():
        ok = 45 <= v <= 115
        print(f"{FINAL[k]}: {v:.2f}s {'✓' if ok else '✗ 超出 45–115 秒'}{'（目標 60–95）' if ok and not 60 <= v <= 95 else ''}")


# ---------------- 渲染 ----------------
def cmd_render(a):
    T = json.loads((HERE / "timeline.json").read_text())
    scenes = [s for s in a.scenes.split(",") if s] or [v["scene"] for v in T["segments"].values()]
    env = {**os.environ, "PYTHONPATH": str(ROOT / "lib"), "SHORT_Q": a.q}
    procs = []
    for cls in scenes:
        media = OUT / "media" / cls
        log = OUT / f"log-{cls}-{a.q}.txt"
        OUT.mkdir(parents=True, exist_ok=True)
        cmd = [sys.executable, "-m", "manim", "-q" + ("l" if a.q == "l" else "h"), "--fps", "30", "--disable_caching",
               "--media_dir", str(media), "-o", cls, str(HERE / "scenes.py"), cls]
        procs.append((cls, log, subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=open(log, "w"), stderr=subprocess.STDOUT)))
    bad = False
    for cls, log, p in procs:
        p.wait()
        rep = OUT / f"layout-{cls}.txt"
        print(f"{cls}: rc={p.returncode}  {rep.read_text().strip() if rep.exists() else ''}")
        if p.returncode:
            bad = True
            print("\n".join(log.read_text().splitlines()[-15:]))
    sys.exit(1 if bad else 0)


def clip_of(cls, q="h"):
    m = sorted((OUT / "media" / cls).rglob(f"{'1920p30' if q == 'h' else '960p30'}/{cls}.mp4"), key=lambda p: p.stat().st_mtime)
    if not m:
        sys.exit(f"找不到 {cls} 的渲染檔")
    return m[-1]


# ---------------- 混音＋成片 ----------------
def cmd_package(a):
    import numpy as np
    import soundfile as sf
    import mix as MX
    from package import ebur128, measure_loudnorm, stream_durations
    T = json.loads((HERE / "timeline.json").read_text())
    SR = MX.SR
    # worktree 的音效檔連結放在 assets/sfx/sfx/（主 clone 的 assets/sfx）；sfx_bank 只找 assets/sfx/<名>.wav，這裡給它一個指向正確位置的根目錄
    if not any((ROOT / "assets/sfx").glob("*.wav")) and (ROOT / "assets/sfx/sfx").exists():
        fake = OUT / "_sfxroot"
        (fake / "assets").mkdir(parents=True, exist_ok=True)
        for name, tgt in (("sfx", (ROOT / "assets/sfx/sfx").resolve()), ("sfx-library.yaml", ROOT / "assets/sfx-library.yaml")):
            link = fake / "assets" / name
            if not link.exists():
                link.symlink_to(tgt)
        MX.ROOT = fake
    bank = MX.sfx_bank()
    cache = {}

    adir = OUT / T.get("audio_dir", "audio")

    def seg_audio(seg):
        S = T["segments"][seg]
        n = round(S["frames"] / FPS * SR)
        voice = np.zeros(n)
        for s in S["sentences"]:
            x = MX.load_mono(adir / f"{s['id']}.wav")
            x = x * MX.db(-20) / MX.rms_active(x)
            pk = np.abs(x).max()
            if pk > 0.95:
                x *= 0.95 / pk
            i = int(s["start"] * SR)
            voice[i:i + len(x)] += x[:max(0, n - i)]
        fx = np.zeros(n)
        cf = OUT / f"sfx-{S['scene']}.json"
        for c in (json.loads(cf.read_text()) if cf.exists() else []):
            k = c["kind"]
            if k not in cache:
                cache[k] = MX.calibrate(k, bank.get(k))
            y = cache[k][0]
            i = int(c["t"] * SR)
            m = min(len(y), n - i)
            if m > 0:
                fx[i:i + m] += c.get("gain", 1.0) * y[:m]
        fx *= 1 - 0.37 * MX.follow(voice)
        return voice + fx

    main = seg_audio("main")
    dl = OUT / "deliver"
    dl.mkdir(parents=True, exist_ok=True)
    report = {}
    for seg, name in FINAL.items():
        mix = np.concatenate([main, seg_audio(seg)])
        mix = mix / max(1.0, np.abs(mix).max() / 0.97)
        wav = OUT / f"mix-{seg}.wav"
        sf.write(wav, np.stack([mix, mix], 1).astype(np.float32), SR)
        lst = OUT / f"concat-{seg}.txt"
        lst.write_text(f"file '{clip_of('Main')}'\nfile '{clip_of(SEG_SCENE[seg])}'\n")
        vtmp = OUT / f"video-{seg}.mp4"
        subprocess.run([ffmpeg(), "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(vtmp)], check=True)
        m = measure_loudnorm(wav)
        af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
              f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
        final = OUT / name
        subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(vtmp), "-i", str(wav), "-map", "0:v:0", "-map", "1:a:0",
                        "-c:v", "copy", "-af", af, "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
                        "-movflags", "+faststart", "-shortest", str(final)], check=True)
        lufs, peak = ebur128(final)
        sd = stream_durations(final)
        want = T["segments"]["main"]["frames"] + T["segments"][seg]["frames"]
        report[name] = {"path": str(final), "seconds": sd["video"], "frames": sd["frames"], "frames_expected": want,
                        "audio_seconds": sd.get("audio"), "lufs": lufs, "peak_dbfs": peak,
                        "ok": sd["frames"] == want and abs(lufs + 14) <= 1 and peak <= -1.0 and 45 <= sd["video"] <= 115}
        print(name, json.dumps(report[name], ensure_ascii=False))
    (OUT / "checks.json").write_text(json.dumps(report, ensure_ascii=False, indent=1))


def cmd_keyframes(a):
    """從最終成片輸出全尺寸 1080×1920 PNG：每 1.5 秒＋每個換場淡出中點＋片尾每 0.75 秒；另寫 watch.md 逐句時間表。"""
    T = json.loads((HERE / "timeline.json").read_text())
    kd = OUT / "keyframes"
    if kd.exists():
        for f in kd.glob("*.png"):
            f.unlink()
    kd.mkdir(parents=True, exist_ok=True)
    main = T["segments"]["main"]
    sents = main["sentences"]
    trans = [s["end"] + 0.14 + 0.09 for s in sents[:-1]
             if s["id"] in ("k1", "k2", "k3", "k4", "k5", "k6", "k7", "k8", "k9", "k10b", "k11")]          # 換場：淡出進行到一半（scenes.py 的 clear 點）
    n = 0
    for seg, name in FINAL.items():
        tot = main["duration"] + T["segments"][seg]["duration"]
        times = set(round(x * 1.5, 2) for x in range(int(tot / 1.5) + 1)) | {0.0, 1.0}
        times |= {round(t, 2) for t in trans} | {round(t + 0.45, 2) for t in trans}
        o = main["duration"]
        times |= {round(o + x * 0.75, 2) for x in range(int(T["segments"][seg]["duration"] / 0.75) + 1)}
        times = sorted(t for t in times if t < tot - 0.02)
        if seg == "outro_social":            # 前段與 YT 版完全共用，只抽片尾
            times = [t for t in times if t >= o - 0.5]
        tag = "yt" if seg == "outro_yt" else "social"
        for t in times:
            out = kd / f"{tag}_{t:06.2f}s.png"
            subprocess.run([ffmpeg(), "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(OUT / name), "-frames:v", "1", str(out)], check=True)
            n += 1
    rows = ["| 時間 | 句 | 旁白（＝字幕） |", "|---|---|---|"]
    for s in sents:
        rows.append(f"| {s['start']:.1f}–{s['end']:.1f}s | {s['id']} | {s['display']} |")
    for seg in ("outro_yt", "outro_social"):
        for s in T["segments"][seg]["sentences"]:
            o = main["duration"]
            rows.append(f"| {o + s['start']:.1f}–{o + s['end']:.1f}s | {s['id']}（{seg}） | {s['display']} |")
    (kd / "watch.md").write_text("# 逐句時間表（Short，9:16）\n\n" + "\n".join(rows) + "\n\n"
                                 f"換場淡出中點：{', '.join(f'{t:.2f}s' for t in trans)}\n"
                                 "檔名：yt_<秒>.png 來自 short-yt.mp4；social_<秒>.png 來自 short-social.mp4（只抽片尾）。\n")
    print(f"keyframes：{n} 張 → {kd}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["tts", "timeline", "render", "package", "keyframes"])
    ap.add_argument("--only", default="")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--estimate", action="store_true")
    ap.add_argument("--tempo", type=float, default=DEFAULT_TEMPO)
    ap.add_argument("-q", default="l", choices=["l", "h"])
    ap.add_argument("--scenes", default="")
    a = ap.parse_args()
    globals()["cmd_" + a.cmd](a)


if __name__ == "__main__":
    main()
