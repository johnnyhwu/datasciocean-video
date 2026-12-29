"""concept-wiki 唯讀 hook（.agents/hooks/protect_wiki.py）的回歸測試，Antigravity 與 Claude Code 兩種介面都跑。"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
HOOK = ROOT / ".agents/hooks/protect_wiki.py"
W = "concept-wiki"
EDITS = [  # (路徑, 應該擋)
    (f"/x/{W}/wiki/a.md", True),
    (f"{W}/wiki/a.md", True),
    (f"lib/../{W}/wiki/a.md", True),
    (f"/x/Concept-Wiki/wiki/a.md", True),
    ("/x/lib/kit.py", False),
    (f"/x/datasciocean-{W}/wiki/a.md", False),      # 上游 repo 不歸這個 hook 管
    (f"/x/docs/{W}.md", False),
]
COMMANDS = [
    (f"echo hi > {W}/x", True),
    (f'echo hi >> "{W}/x"', True),
    (f"rm -rf {W}/wiki", True),
    (f"rm -rf '{W}/wiki'", True),
    (f"git -C {W} commit -m x", True),
    (f"cd {W} && git reset --hard", True),
    (f"cd {W}/wiki && rm a.md", True),
    (f"cd {W}; echo x > a.md", True),
    (f"sed -i '' s/a/b/ {W}/wiki/x.md", True),
    (f"cp /tmp/a.md {W}/wiki/concepts/", True),
    (f"git submodule update --remote {W}", False),
    (f"git -C {W} log --oneline", False),
    (f"cat {W}/wiki/index.md > /tmp/x", False),
    (f"grep -r foo {W} 2>/dev/null", False),
    (f"cd {W} && grep -r foo . 2>&1 > /tmp/x", False),
    (f"cp {W}/wiki/figures/a.png /tmp/", False),
    (f'git commit -m "{W} 唯讀，加 git add 說明"', False),
    ("uv run python lib/cards.py rrf-rank-fusion", False),
]


def run(payload):
    r = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(payload), capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout) if r.stdout.strip() else None


def claude_denied(tool, args, cwd="/x"):
    out = run({"hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": args, "cwd": cwd})
    if out is None:
        return False        # 不擋時不能印 allow，否則會跳過使用者的權限確認
    assert out["hookSpecificOutput"]["permissionDecision"] == "deny"
    return True


@pytest.mark.parametrize("path,block", EDITS)
def test_edits(path, block):
    assert run({"toolCall": {"name": "write_file", "args": {"Path": path}}})["decision"] == ("deny" if block else "allow")
    for tool, key in (("Edit", "file_path"), ("Write", "file_path"), ("NotebookEdit", "notebook_path")):
        assert claude_denied(tool, {key: path}) == block


@pytest.mark.parametrize("cmd,block", COMMANDS)
def test_commands(cmd, block):
    assert run({"toolCall": {"name": "run_command", "args": {"CommandLine": cmd}}})["decision"] == ("deny" if block else "allow")
    assert claude_denied("Bash", {"command": cmd}) == block


def test_shell_already_inside_wiki():
    """Claude Code 的 cd 會留到下一個指令，所以要看 cwd。"""
    assert claude_denied("Bash", {"command": "git commit -am x"}, f"/x/{W}")
    assert claude_denied("Edit", {"file_path": "wiki/a.md"}, f"/x/{W}")
    assert not claude_denied("Bash", {"command": "git log"}, f"/x/{W}")


def test_symlink_into_wiki(tmp_path):
    (tmp_path / W).mkdir()
    (tmp_path / "alias").symlink_to(tmp_path / W)
    assert claude_denied("Write", {"file_path": str(tmp_path / "alias/a.md")})


def test_registered_in_claude_settings():
    hooks = json.loads((ROOT / ".claude/settings.json").read_text())["hooks"]["PreToolUse"]
    h = next(h for h in hooks if "protect_wiki.py" in h["hooks"][0]["command"])
    assert {"Edit", "Write", "NotebookEdit", "Bash"} <= set(h["matcher"].split("|"))
