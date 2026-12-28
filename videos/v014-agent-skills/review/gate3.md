# v014 關卡 3 審查包（成片審）

## 成片路徑（無音樂版，請用 QuickTime 或手機觀看）

- 長片（14 分 47 秒，1080p，無音樂版）：
  `/Users/johnnyhwu/Desktop/datasciocean/repos/datasciocean-video/.worktrees/demystifying-agent-skills/out/v014-agent-skills/deliver/v014-agent-skills-nomusic.mp4`
- 開啟指令：
  ```bash
  open -a "QuickTime Player" /Users/johnnyhwu/Desktop/datasciocean/repos/datasciocean-video/.worktrees/demystifying-agent-skills/out/v014-agent-skills/deliver/v014-agent-skills-nomusic.mp4
  ```
- 衍生 Short（9:16）：
  - YouTube Shorts 版（55.50 秒）：`/Users/johnnyhwu/Desktop/datasciocean/repos/datasciocean-video/.worktrees/demystifying-agent-skills/out/v014-agent-skills/short/short-yt.mp4`
  - IG Reels / Threads 版（56.77 秒）：`/Users/johnnyhwu/Desktop/datasciocean/repos/datasciocean-video/.worktrees/demystifying-agent-skills/out/v014-agent-skills/short/short-social.mp4`

## 程式檢查摘要

- `timeline.py`：887.4 秒（14.8 分）、26,623 格、字幕檢查無問題。
- `claims.py`：0 問題，`prerequisite_ratio = 1.2%`（遠低於 33% 上限）；被標記需人眼留意的 framing／寫法不同數字見 `factcheck-program.json`（如「九分之一」「約三成」「10%」對應卡上精確數字，皆已由 `fact-checker` 確認忠實）。
- `humanizer.py`：長片 0 must（4 should 為畫面字詞數 8 個的近似提醒）；Short 0 must、0 should。
- `fonts.py`：缺字無；疑似簡體字僅「岩」（繁體正字，誤報）。
- `seams.py -q h`：7/7 接縫全部通過（最大區塊差 0.4–0.6、空檔 1.37–1.53 秒）。
- `frames.py`：空畫面 0、靜止 ≥ 4s 共 0 段（0.0%）。
- `package.py --nomusic`：−14.2 LUFS、峰值 −1.3 dBFS、48 kHz、26,623/26,623 格、C2PA 殘留無，全部通過。
- `fingerprint.py`：與最近 5 支影片最高結構相似度 **0.06**（門檻 0.6）。

## 觀眾體驗自審（兩輪摘要，詳見 `selfreview.md`）

- **第 1 輪**：兩位皆 `3 / 3 / 3`（點出第 16 拍小字擠到標籤、後段過長／報表感）→ 已全數修正：調整 5 場條件小字間距、移除 `g15` 並精簡 11 句、`fact-checker` 重查補回 `g16`「裁判不是盲測」限定、重渲 1080p。
- **第 2 輪**（2 位全新獨立審查員）：
  - R2-A：`click 4 / story 5 / visual 4`，**0 must**，縮圖排名 `A > B > C`，不會滑走
  - R2-B：`click 4 / story 4 / visual 4`，**0 must**，縮圖排名 `B > A > C`，不會滑走

## 留給使用者決定的項目

1. **包裝（標題＋縮圖）**：已將建議標題更新為「你的 SKILL.md 可能寫錯重點：拆開 528 組 AI 執行紀錄才發現」（避免與縮圖 A「65.7% 靠什麼？」互爆答案）；另縮圖 B 在 R2-B 排第一，公開後建議在 Studio 開 A/B 測試。
2. **sc07/g16（13:08）左半邊「同一套 Codex」山體**：兩位第 2 輪審查員皆列為 `should`（旁白刪 `g15` 後未唸到 Codex，僅底部小字有寫），若覺得突兀可於下一版移掉左山讓「LLM 標註」置中。

## 沒經過人耳確認的部分

- 全片 157 句長片旁白、9 句 Short 旁白（本機 VoxCPM2，`reference1.wav`，零費用）與 60 個音效點僅經程式量測（STT／聲紋相似度、−14.2 LUFS、峰值 −1.3 dBFS），尚未經人耳試聽。
