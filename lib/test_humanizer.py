"""Humanizer 朗讀去 AI 味閘門的單元測試：uv run pytest lib/test_humanizer.py"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "checks"))
import humanizer  # noqa: E402


def sent(i, display, **kw):
    return {"id": i, "display": display, **kw}


LONG = "聽起來很合理對吧，但實際跑起來才發現事情完全不是這樣"


def v3(scenes, **kw):
    return {"narrative": "v3", "scenes": scenes, **kw}


def core_scene(beats=("誤解", "比喻", "本質", "驗證")):
    ss = [sent(f"c{k}", f"{LONG}，等一下就會看到第 {k} 拍" if k < 2 else LONG, beat=b) for k, b in enumerate(beats)]
    return {"id": "sc02", "core": True, "sentences": ss}


class ReportTest(unittest.TestCase):
    def test_two_bare_numbers_blocked(self):
        spec = v3([{"id": "sc01", "sentences": [sent("a1", "每題 Token 從 945k 降到 264k，省了 72%。"),
                                                sent("a2", "帳單從 1.20 美元掉到 0.37 美元。")]}, core_scene()])
        must, _ = humanizer.check(spec, True)
        self.assertTrue(any("報表連唸" in m and "a2" in m for m in must))

    def test_number_with_context_passes(self):
        spec = v3([{"id": "sc01", "sentences": [sent("a1", "每題消耗的總 Token，直接從 945k 砍到 264k，整整省掉 72%。"),
                                                sent("a2", "換算成實際帳單，一題原本要燒掉 1.20 美元，換成 Bash 只要 0.37 美元。")]},
                    core_scene()])
        must, _ = humanizer.check(spec, True)
        self.assertFalse([m for m in must if "報表連唸" in m])


class TelegraphTest(unittest.TestCase):
    def test_three_short_in_a_row(self):
        spec = {"scenes": [{"id": "sc01", "sentences": [sent("a1", "A 是 X。"), sent("b1", "B 是 Y。"),
                                                        sent("c1", "差三倍。"), sent("d1", LONG)]}]}
        must, should = humanizer.check(spec)
        self.assertEqual(must, [])                      # 舊稿不擋
        self.assertTrue(any("電報體" in s and "a1～c1" in s for s in should))


class V3StructureTest(unittest.TestCase):
    def test_complete_v3_passes(self):
        must, _ = humanizer.check(v3([core_scene()]), True)
        self.assertEqual(must, [])

    def test_missing_prose_and_core(self):
        must, _ = humanizer.check(v3([{"id": "sc01", "sentences": [sent("a1", LONG)]}]), False)
        self.assertTrue(any("prose.md" in m for m in must))
        self.assertTrue(any("core" in m for m in must))
        self.assertTrue(any("懸念迴圈" in m for m in must))

    def test_beats_out_of_order(self):
        must, _ = humanizer.check(v3([core_scene(("比喻", "誤解", "本質", "驗證"))]), True)
        self.assertTrue(any("順序" in m for m in must))

    def test_beat_missing(self):
        must, _ = humanizer.check(v3([core_scene(("誤解", "本質", "驗證", "本質"))]), True)
        self.assertTrue(any("缺「比喻」" in m for m in must))

    def test_style_blacklist_and_ai_phrases(self):
        sc = core_scene()
        sc["sentences"][0]["style"] = "放慢一點"
        for k, p in enumerate(("值得注意的是", "總而言之", "至關重要")):
            sc["sentences"][k + 1]["display"] += p
        must, should = humanizer.check(v3([sc]), True)
        self.assertTrue(any("style 黑名單" in m for m in must))
        self.assertTrue(any("AI 腔：全片 3 處" in m for m in must))
        self.assertEqual(sum("AI 腔：c" in s for s in should), 3)

    def test_screen_word_budget(self):
        sc = core_scene()
        sc["sentences"][0]["screen"] = ["工具介面設計決定了代理的成本與答對率", "945k → 264k"]
        _, should = humanizer.check(v3([sc]), True)
        self.assertTrue(any("畫面字太多：c0" in s for s in should))


class ShortTest(unittest.TestCase):
    def test_segments_and_one_loop(self):
        sc = core_scene()
        sc["sentences"][1]["display"] = LONG                 # 只剩 1 句 Open Loop
        spec = {"narrative": "v3", "kind": "short", "segments": [sc]}
        self.assertEqual(humanizer.check(spec, True, min_loops=1)[0], [])
        self.assertTrue(any("懸念迴圈" in m for m in humanizer.check(spec, True)[0]))


if __name__ == "__main__":
    unittest.main()
