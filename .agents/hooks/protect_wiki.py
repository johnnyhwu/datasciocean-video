"""PreToolUse hook：擋住任何寫入 concept-wiki submodule 的動作（唯一資料來源，唯讀）。

只看「寫入目標」是不是 concept-wiki：檔案編輯的路徑、重新導向／tee／rm／mv／cp／sed -i 的目標、
以及 `git -C …concept-wiki` 或 `cd concept-wiki` 之後的寫入型指令。單純提到這個字（例如 commit 訊息）不擋。
`git submodule update` 允許（那是更新指標，不改卡）。
Shell 指令只能擋常見寫法（例如 `python -c` 裡面開檔寫入就看不出來），是防手誤的護欄，不是沙箱。

兩套介面共用這支：
- Antigravity（.agents/hooks.json）：stdin {"toolCall": {"name", "args"}}；stdout {"decision": "allow"|"deny", "reason"}
- Claude Code（.claude/settings.json）：stdin {"tool_name", "tool_input", "cwd"}；擋的時候輸出 hookSpecificOutput 的 deny，
  不擋就什麼都不印（印 allow 會跳過使用者的權限確認）。
"""
import json
import os
import re
import sys

W = r"['\"]?(?:[^\s'\";|&]*/)?concept-wiki(?=[/\s'\";|&)]|$)"  # 指向 concept-wiki 的路徑（datasciocean-concept-wiki 不算）
VERBS = r"(commit|add|rm|mv|checkout|switch|reset|push|stash|clean|restore|apply|am|merge|rebase|pull|cherry-pick|revert)\b"
PATTERNS = [
    rf">>?\|?\s*{W}",                                # echo x > concept-wiki/...
    rf"\btee\s+(-a\s+)?{W}",
    rf"\b(rm|mv|touch|mkdir|rmdir|chmod|truncate|unlink)\b[^|;&]*\s{W}",
    rf"\b(cp|rsync|ln|install)\b[^|;&]*\s{W}[^\s|;&]*\s*($|[|;&])",   # 最後一個參數（目標）在 concept-wiki
    rf"\b(sed|perl)\s+(-\S+\s+)*-\w*i[^|;&]*\s{W}",
    rf"\bgit\s+-C\s+{W}\S*\s+{VERBS}",
]
CD = re.compile(rf"\bcd\s+{W}[^\s;&|]*\s*(?:&&|;|\n)(.*)", re.S)
# 已經在 concept-wiki 裡面時，指到相對路徑的寫入（絕對路徑、~、$、.. 是寫到外面，不算）
INSIDE = [
    rf"\bgit\s+{VERBS}",
    r"(?<![\d&])>>?\s*(?![/~$&]|\.\./)[\w.'\"]",
    r"\b(rm|mv|touch|mkdir|rmdir|chmod|truncate|unlink)\s+(-\S+\s+)*(?![-/~$]|\.\./)\S",
    r"\btee\s+(-a\s+)?(?![-/~$]|\.\./)\S",
    r"\b(sed|perl)\s+(-\S+\s+)*-\w*i",
]
REASON = "concept-wiki 是唯讀的唯一資料來源，不可寫入。要更新卡請到 datasciocean-concept-wiki repo 處理。"


def in_wiki(path, cwd=""):
    """路徑（含 ..、軟連結、大小寫不同）是不是落在 concept-wiki 裡。"""
    if not path:
        return False
    full = os.path.join(cwd or os.getcwd(), os.path.expanduser(path))
    return any("concept-wiki" in p.lower().split(os.sep) for p in (os.path.normpath(full), os.path.realpath(full)))


def bad_command(cmd, cwd=""):
    if any(re.search(p, cmd) for p in PATTERNS):
        return True
    m = CD.search(cmd)
    inside = cmd if cwd and in_wiki(cwd) else (m.group(1) if m else "")
    return any(re.search(p, inside) for p in INSIDE)


def main():
    d = json.load(sys.stdin)
    claude = "tool_name" in d
    call = {"name": d["tool_name"], "args": d.get("tool_input")} if claude else d.get("toolCall", {})
    args, cwd = call.get("args") or {}, d.get("cwd", "")
    cmd = args.get("CommandLine") or args.get("command")
    if cmd:
        bad = bad_command(cmd, cwd)
    else:
        bad = any(in_wiki(args.get(k), cwd) for k in ("file_path", "notebook_path", "Path", "path"))
    if claude:
        if bad:
            print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                                     "permissionDecisionReason": REASON}}, ensure_ascii=False))
    else:
        print(json.dumps({"decision": "deny", "reason": REASON} if bad else {"decision": "allow"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
