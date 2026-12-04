---
name: make-short
description: 為已 review 通過的長影片製作 9:16 衍生 Short（35–50 秒，雙片尾版本：YouTube Shorts 版＋IG Reels / Threads 版），負責提升頻道觀看率並將流量導回原始長影片。長影片定案後接續執行，完成後產出 YouTube Short 與給根目錄主控代理的跨平台 handoff.json。
---

# 製作衍生 Short（直式 9:16，35–50 秒）

**觸發時機**：原始長影片已通過使用者 review（關卡 3 或關卡 4 核准）後，**由同一個 agent 在同一個影片目錄下接續執行**；Short 也通過使用者 review 後，整支影片任務才算完全結案。

**核心定位**：Short **不是**長片的縮時摘要，而是「**單一反直覺爆點切片**」——用 35～50 秒讓陌生觀眾停下來、真正學到一個「Aha!」洞見，再透過 Open Loop 把高意願觀眾導回完整長片。

---

## 1. 產物目錄結構

所有檔案集中放在對應長片目錄下的 `short/`：

```text
videos/<id>/short/
├── plan.md             # 爆點選題、四段骨架、導流鉤子設計
├── script.json         # 逐句顯示稿、唸法稿與畫面事件（含雙片尾段 outro_yt / outro_social）
├── timeline.json       # 實測時間軸（含兩個片尾的時長）
├── scenes.py           # 1080x1920（9:16）Manim Dark Terminal Editorial × Bento 場景（複用 ../world.py）
├── upload.json         # YouTube Shorts 上傳設定（標題含 #Shorts、說明欄含長片連結）
├── upload-result.json  # lib/short_upload.py 上傳／排程後寫入
└── handoff.json        # 給根目錄主控代理（distribute skill）發佈 IG Reels / Threads 的標準交接檔

out/<id>/short/         # 不進 git
├── audio/              # Gemini TTS 逐句音檔
├── short-yt.mp4        # 1080x1920 最終成片（YouTube Shorts 專用片尾：指左下角「相關影片」）
└── short-social.mp4    # 1080x1920 最終成片（IG Reels / Threads 專用片尾：引導搜尋／留言連結）
```

---

## 2. 黃金 45 秒四段腳本公式（嚴控 35～50 秒）

**長度鐵則**：控制在 **35～50 秒**（約 150～230 個中文字）。三平台（YouTube Shorts / IG Reels / Threads）通吃且完播率最高；**嚴禁做滿 60 秒或硬塞長片全部章節**。

| 時間 | 段落 | 寫法與畫面要求 |
|---|---|---|
| **0–3 秒** | **強鉤子（零片頭）** | **不播品牌片頭、不自我介紹！** 第一幀直接砸出反直覺數字對撞或反常結論（例：「把 60 個工具砍到只剩 1 個黑框，AI 成功率反而暴增 25%？」），畫面直接亮出超大核心數字或對比卡。 |
| **3–15 秒** | **反差現場** | 複用長片最精華的 1 個視覺道具或 Bento 卡片，每 2–3 秒必須有高亮切換或動態推進，讓觀眾馬上看出問題有多反直覺。 |
| **15–35 秒** | **給一半的核心洞見（Aha!）** | 講清楚**最關鍵的那個「為什麼」**——讓觀眾就算只看這 40 秒也覺得有賺到（這是演算法給推播、觀眾按讚收藏的前提；絕不能做成空洞的純預告片）。 |
| **35–45 秒** | **Open Loop ＋ 雙版本片尾** | 拋出下一個更深的問題或致命盲點（「但這招有兩個會直接踩爆的限制，完整實測跟拆解我做成了 8 分鐘動畫…」），接著拆出最後 3–5 秒雙版本片尾： |

### 雙版本片尾規格（前段 100% 共用，只換最後 3–5 秒）

1. **`outro_yt`（輸出 `short-yt.mp4`）**：
   - 畫面：左下角出現醒目動態箭頭指向 YouTube Shorts 原生「相關影片（Related Video）」按鈕區域。
   - 口播範例：「想知道完整機制跟踩坑實錄，直接點左下角看完整動畫。」
2. **`outro_social`（輸出 `short-social.mp4`）**：
   - 畫面：中央安全區顯示 DataSci Ocean YouTube 卡片＋長片縮圖預覽＋「完整動畫連結放留言區／主頁」。
   - 口播範例：「完整動畫去 YouTube 搜 DataSci Ocean，連結我也放在留言區了。」

---

## 3. 9:16 直式 Bento 視覺與手機安全區規範

**嚴禁把 16:9 長片直接裁切縮放**——必須在 `scenes.py` 中以 `config.pixel_width = 1080; config.pixel_height = 1920; config.frame_width = 9.0; config.frame_height = 16.0` 重新構圖，直接 import 長片的 `world.py` 元件庫維持品牌一致性：

1. **三平台安全區（Hard Rule）**：
   - **頂部預留 12%**（狀態列／搜尋欄）。
   - **底部預留 22%**（標題、說明、音樂列與進度條）。
   - **右側預留 15%**（按讚、留言、分享按鈕柱）。
   - 所有 Bento 卡片、核心數字、動態字幕必須嚴格鎖在安全區內（`x ∈ [-4.1, 3.15]`，`y ∈ [-4.4, 6.0]`）。
2. **手機可讀的大字動態字幕**：
   - 手機端常靜音滑動，字幕必須加大加粗、高對比深底膠囊或粗描邊，放在安全區中偏下（`y ≈ -3.6`）。
   - 每行 **≤ 10–12 個中文字**、最多 2 行；關鍵數字／轉折詞用琥珀金或霓虹綠高亮。
3. **忠實度**：只用長片已經過 `fact-checker` 核准的主張與數字，不得新增長片與觀念卡中沒有的比較或誇大說法；限定條件若影響核心數字，口播或畫面角標必須交代。

---

## 4. 製作與驗收流程（輕量快速）

1. **規劃與寫稿**：寫出 `videos/<id>/short/plan.md` 與 `script.json`（含 `outro_yt` 與 `outro_social` 兩句獨立結尾）。
2. **TTS 合成**：用與長片相同的 Gemini TTS（Johnny 複製聲音，已獲長期授權），語速略微俐落有精神（不拖拍、不電報體）；合成 `out/<id>/short/audio/` 並量測實測時間軸寫入 `timeline.json`。
3. **渲染與組裝**：
   - Manim 渲染 1080×1920 動畫（共用前段＋兩個片尾段）。
   - 響度正規化（與長片一致）並混音輸出 `out/<id>/short/short-yt.mp4` 與 `out/<id>/short/short-social.mp4`。
4. **自檢**：抽關鍵格（含第 1 秒鉤子、核心機制、雙片尾）用 `read_file` 確認無遮擋、無出安全區、無疊字。
5. **交給使用者 review**：
   - 回報實際 TTS 費用（通常 < US$0.03）與兩支本機成片的**完整絕對路徑**（`short-yt.mp4`、`short-social.mp4`）。
   - 同步準備好 `videos/<id>/short/upload.json` 與 `videos/<id>/short/handoff.json`。
6. **使用者 review OK 後**：
   - YouTube 端：經使用者確認後執行 `uv run python lib/short_upload.py <id> --go` 上傳為私人，定版後執行 `--schedule --go`（預設排在主片公開後 **+1 天 09:00** 二次點火），並提醒使用者在 Studio 掛上「相關影片（Related Video）」。
   - IG Reels / Threads 端：**本 repo 不碰 IG / Threads API**，只確保 `handoff.json` 欄位完整，交由根目錄主控代理（`distribute` skill）統一分發。

---

## 5. `handoff.json` 標準交接格式（給根目錄 `distribute` skill）

Short 定版後，寫入 `videos/<id>/short/handoff.json`：

```json
{
  "schema_version": 1,
  "video_id": "v006-bash-vs-typed-tools",
  "title": "把 60 個工具砍到只剩 1 個 Bash，AI 成功率反而暴增？",
  "mp4_path": "out/v006-bash-vs-typed-tools/short/short-social.mp4",
  "duration_sec": 44.2,
  "long_video_url": "https://youtu.be/xxxxxxxxxxx",
  "yt_short_url": "https://youtube.com/shorts/yyyyyyyyyyy",
  "ig_caption": "把 60 個工具砍到只剩 1 個 Bash，AI 成功率反而從 44.9% 跳到 69.4%？\n\n原因不是工具沒用，而是工具太多反而把 context 塞爆、讓模型選到迷路。\n\n完整 8 分鐘動畫拆解（含兩個會踩爆的限制）已上架 YouTube，搜「DataSci Ocean」或看主頁連結！\n\n#AI #LLM #AIAgent #DataSciOcean #機器學習",
  "threads_text": "我們測了一個很反直覺的事：把 AI Agent 的 60 個專用工具全砍掉，只留一個 Bash，成功率反而從 44.9% 跳到 69.4%。\n\n關鍵不在工具不好，而在模型挑工具的成本太高。\n\n但這招有兩個實戰會直接踩雷的限制，完整動畫拆解我放留言區 👇",
  "threads_reply_text": "完整 8 分鐘動畫解說（含實測數據與兩個避坑條件）：\nhttps://youtu.be/xxxxxxxxxxx",
  "created_at": "2026-12-04T10:00:00+08:00"
}
```
