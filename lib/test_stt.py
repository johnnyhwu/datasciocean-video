"""stt.py 的 norm()：唸法稿的中文數字要和語音辨識寫的阿拉伯數字對得上，唸錯時要對不上。uv run python -m pytest lib/test_stt.py"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from checks.stt import norm  # noqa: E402


class NormTest(unittest.TestCase):
    def test_numbers_match_digits(self):
        for say, heard in [
            ("一千三百六十美元", "1,360美元"), ("兩百九十八", "298"), ("一千零五", "1005"), ("一百零三", "103"), ("三百題", "300題"),
            ("兩百五", "250"), ("一千八", "1800"), ("十五", "15"), ("二十", "20"), ("七十五支臂", "75支臂"), ("三千零五十", "3050"),
            ("十五萬", "150000"), ("十五萬", "15萬"), ("一點五萬", "1.5萬"), ("三萬五", "35000"), ("十五萬三千", "153000"),
            ("百分之五十八點五", "58.5%"), ("零點八三", "0.83"), ("三分之二", "2/3"), ("二零二六", "2026"),
        ]:
            self.assertEqual(norm(say), norm(heard), say)

    def test_misread_numbers_differ(self):
        self.assertNotEqual(norm("一千三百六十"), norm("1306"))
        self.assertNotEqual(norm("兩百九十八"), norm("290"))

    def test_words_survive(self):
        for w in ("千萬別這樣", "萬一", "成百上千"):
            self.assertEqual(norm(w)[0], w[0])
        norm("三四十個")        # 約數不是正規數詞，不能出錯


if __name__ == "__main__":
    unittest.main()
