"""claims.py --short：沒有長片的探測 Short 也能查核（不連線）。"""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from checks import claims  # noqa: E402


@pytest.mark.parametrize("tag,code", [("framing", 0), ("card_claim", 1)])     # card_claim 沒有來源要擋
def test_short_reads_and_writes_own_folder(tmp_path, monkeypatch, tag, code):
    d = tmp_path / "p001-x/short"
    d.mkdir(parents=True)
    (d / "script.json").write_text(json.dumps({"segments": [{"id": "main", "sentences": [{"id": "k1", "display": "你有沒有遇過這種事"}]}]}))
    (d / "factcheck.json").write_text(json.dumps({"sentences": {"k1": {"tag": tag, "verdict": "pass"}}}))
    monkeypatch.setattr(claims, "video_dir", lambda v: tmp_path / v)
    monkeypatch.setattr(sys, "argv", ["claims.py", "p001-x", "--short", "1"])
    with pytest.raises(SystemExit) as e:
        claims.main()
    assert e.value.code == code
    assert (d / "factcheck-program.json").exists()
