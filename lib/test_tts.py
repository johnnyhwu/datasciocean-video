"""tts.py：文字前處理、設定、快取與挑軌邏輯（不載入模型）。uv run python -m pytest lib/test_tts.py"""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tts as V  # noqa: E402

T = np.arange(V.SR) / V.SR
TONE = (.3 * np.sin(2 * np.pi * 220 * T)).astype(np.float32)
CLEAN = np.concatenate([np.zeros(4800), TONE, np.zeros(4800)]).astype(np.float32)


class PreprocessTest(unittest.TestCase):
    def test_particle_and_other_readings_become_zhe(self):
        for src, want in [("寫著", "写着"), ("意味著", "意味着"), ("睡著了", "睡着了"), ("著手", "着手"), ("執著", "执着"),
                          ("跟著名單走", "跟着名单走"), ("看著作業", "看着作业")]:
            self.assertEqual(V.preprocess(src), want)

    def test_zhu_words_keep(self):
        for src, want in [("顯著提升", "显著提升"), ("著名論文", "著名论文"), ("這本著作", "这本著作"), ("原著", "原著"), ("以快著稱", "以快著称")]:
            self.assertEqual(V.preprocess(src), want)
        self.assertEqual(V.preprocess("顯著地藏著"), "显著地藏着")

    def test_english_untouched(self):
        self.assertEqual(V.preprocess("Agent 跑 Terminal Bench"), "Agent 跑 Terminal Bench")


class VoiceTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "config").mkdir()
        (self.root / "ref.wav").write_bytes(b"voice")
        self.cfg = {"narrator": {"model": "m", "ref_audio": "ref.wav", "ref_text": "你好", "steps": 15, "cfg": 2.0, "candidates": 3},
                    "mascot": {"same_as": "narrator"}}
        self.save()
        p = mock.patch.object(V, "ROOT", self.root)
        p.start()
        self.addCleanup(p.stop)

    def save(self):
        (self.root / "config/voice.json").write_text(json.dumps(self.cfg))

    def run_batch(self, engine, **kw):
        sents = [{"id": "a", "display": "第一句"}, {"id": "b", "display": "2", "say": "第二句", "speaker": "mascot"}]
        with mock.patch.object(V, "Engine", engine):
            return V.synth_sentences(sents, self.root / "audio", **kw)

    def engine(self):
        e = mock.Mock()
        e.return_value.best_of.side_effect = lambda text: (TONE, {"take": 2, "tail_clipped": False, "cps": 5.0, "score": .98})
        return e

    def test_cfg_limit_and_missing_reference(self):
        with self.assertRaises(SystemExit):
            V.load_voice(cfg=2.5)
        (self.root / "ref.wav").unlink()
        with self.assertRaises(SystemExit):
            V.load_voice()

    def test_key_tracks_everything_audible(self):
        base = V.key_of("你好", V.load_voice())
        self.assertEqual(base, V.key_of("你好", V.load_voice("mascot")))
        self.assertNotEqual(base, V.key_of("您好", V.load_voice()))
        self.assertNotEqual(base, V.key_of("你好", V.load_voice(steps=10)))
        self.assertNotEqual(base, V.key_of("你好", V.load_voice(candidates=1)))
        (self.root / "ref.wav").write_bytes(b"other")
        self.assertNotEqual(base, V.key_of("你好", V.load_voice()))

    def test_batch_outputs_report_and_reuses_cache(self):
        e = self.engine()
        rep = self.run_batch(e)
        self.assertEqual((e.call_count, e.return_value.best_of.call_count), (1, 2))     # 模型只載入一次
        self.assertEqual((rep["b"]["text"], rep["b"]["dur"], rep["b"]["take"]), ("第二句", 1.0, 2))
        import soundfile as sf
        info = sf.info(str(self.root / "audio/a.wav"))
        self.assertEqual((info.samplerate, info.channels, info.subtype), (24000, 1, "PCM_16"))
        (self.root / "audio/report.json").unlink()
        again = self.engine()
        self.assertEqual(self.run_batch(again), rep)        # 全部命中快取：不載入模型，分數也還在
        again.assert_not_called()

    def test_force_only_and_unknown_id(self):
        self.run_batch(self.engine())
        e = self.engine()
        self.run_batch(e, only=["a"], force=True)
        self.assertEqual(e.return_value.best_of.call_count, 1)
        with self.assertRaises(SystemExit):
            self.run_batch(e, only=["zz"])

    def test_interrupted_batch_resumes(self):
        e = self.engine()
        e.return_value.best_of.side_effect = [(TONE, {"take": 1, "tail_clipped": False, "cps": 5.0, "score": .9}), RuntimeError("壞了")]
        with self.assertRaises(SystemExit):
            self.run_batch(e)
        self.assertEqual(list(json.loads((self.root / "audio/report.json").read_text())), ["a"])
        e2 = self.engine()
        self.run_batch(e2)
        e2.return_value.best_of.assert_called_once_with("第二句")


class PickTest(unittest.TestCase):
    def engine(self, raws, scores=(), n=3):
        e = V.Engine.__new__(V.Engine)
        e.v = {"candidates": n}
        e.generate = mock.Mock(side_effect=raws)
        e.judge = mock.Mock(side_effect=[(a, b, "") for a, b in scores])
        return e

    def test_best_score_wins(self):
        _, m = self.engine([CLEAN] * 3, [(.8, .99), (1.0, .98), (.9, .99)]).best_of("一二三四五")
        self.assertEqual((m["take"], m["stt_sim"]), (2, 1.0))

    def test_clipped_tail_loses(self):
        _, m = self.engine([TONE, CLEAN], [(1.0, .98), (.98, .98)], n=2).best_of("一二三四五")
        self.assertEqual((m["take"], m["tail_clipped"]), (2, False))

    def test_failed_take_is_redrawn_then_gives_up(self):
        silent = np.zeros(V.SR, np.float32)
        _, m = self.engine([silent, CLEAN], n=1).best_of("一二三四五")
        self.assertEqual(m["take"], 1)
        with self.assertRaises(RuntimeError):
            self.engine([silent] * 3).best_of("一二三四五")


if __name__ == "__main__":
    unittest.main()
