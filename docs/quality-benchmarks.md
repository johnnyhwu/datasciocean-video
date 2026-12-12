# 品質基準與歷史範例

> 由 `AGENTS.md` 下沉而來（2026-12-12 重構）。`AGENTS.md` 只留索引；本檔是品質標竿、歷史範例與頻道識別細節的 SSOT。各步驟的操作細節仍以 `.agents/skills/` 為準。

## 1. 預設新標竿：v006 v2（Dark Terminal Editorial × Bento）

**`videos/v006-bash-vs-typed-tools/`（v2，2026-12-01 合併進 main）**：破框重做後，使用者肯定動畫與視覺表現明顯升級。新影片**預設照 v006 v2 的架構與視覺語言做**，並同步修正使用者點出的旁白問題：

1. **Dark Terminal Editorial × Bento 獨立章節舞臺**：深炭黑細網格底（`#090D16`）＋柔和氛圍光暈＋高對比圓角 Bento 卡片（`#111827`）＋珊瑚紅／霓虹綠／電光藍／琥珀金功能色＋真實終端機視窗；每章以 `C0 = ORIGIN` 自成潔淨獨立舞臺（絕不露鄰站殘線），一進場呈現低調 Bento 骨架，講到該區塊才點亮。
2. **5～7 章聚焦、少塞概念**：砍掉次要統計與細枝末節，集中講透核心機制與實戰 takeaways（v006 v2 從 9 場壓到 6 章）。
3. **留白消化（`hold`）**：每個概念演完、關鍵數字揭曉後，給足停頓（`hold` 0.35～0.70 秒）讓觀眾消化，不要還沒看懂就被推到下一段。
4. **極簡高對比縮圖**：雙卡對撞、超大核心數字、2～6 字互補大字，手機 2 秒可讀（見 `videos/v006-bash-vs-typed-tools/thumb.py`）。
5. **使用者最新關鍵回饋（最重要，v007 起必改）**：使用者覺得 v006 v2 動畫已經很棒，但 **「有時候講話內容太簡短，反而有點 AI 感」**。因此寫腳本與旁白時，必須讓講話內容**更飽滿自然**——像真人工程師在跟朋友解釋一樣，有自然的鋪陳、口語轉折、交代「為什麼重要」與具體畫面感，**不要過度壓縮成電報體短句或條列報數**（同時守住單條字幕 ≤ 2 行 × 18 字、事實 100% 忠實、相容 `claims.py`／`fonts.py`／`timeline.py`）。

### 做新影片前先看的檔案

| 檔案 | 看什麼 |
|---|---|
| `videos/v006-bash-vs-typed-tools/design.md` | 第 8 節：Dark Terminal Editorial × Bento 設計決策、6 章結構與踩坑紀錄 |
| `videos/v006-bash-vs-typed-tools/world.py` | 預設可直接複用的 Bento 元件庫（`dark_canvas`、`bento_card`、`chapter_badge`、`hero_header`、`pill_badge`、`terminal_window`、`num_badge`、`prog_bar`） |
| `videos/v006-bash-vs-typed-tools/scenes_a.py`、`scenes_b.py` | 獨立章節舞臺的節奏、漸進點亮、留白與收尾寫法（**註**：`v006/board.py` 仍為舊版 v1 大圖分鏡，新片 Bento 分鏡請改參考 `v006/scenes_a.py` 或 `videos/v007-videojev-candidate-scoring/board.py`） |
| `videos/v006-bash-vs-typed-tools/thumb.py` | 極簡高對比三張候選縮圖（各押不同槓桿） |
| `videos/v001-rrf-rank-fusion/`（`plan.md`、`review/`、`upload.md`） | 規劃書、關卡審查包、上傳清單格式，以及舊版「一張大圖＋鏡頭平移」參考 |

## 2. 歷史範例與可選模式

- **`videos/v001-rrf-rank-fusion/`（https://youtu.be/vVW26HKH7n0）**：第一支定版影片，確立了「一張大圖＋鏡頭平移」做法。如果主題本質上是一條單一連續管線或流程，仍可選用此模式。
- **`videos/v003-prompt-repetition/`**：`world.py` 的論文首頁截圖 `paper_page()`、會被按下去的鍵帽、角色加泡泡，教訓已寫進各步驟 skill（標「v003」）。
- **`videos/v005-llm-verifier/`**：舊版一張大圖路線的最高水準，完整走過分鏡審，特色是「每一站一個實體道具，物理行為就是機制」、機制角色表情演出、數線取代 2×2 表格（`k_table()`）、先暗後亮。這些機制道具與敘事紀律在 Bento 舞臺裡一樣適用（標「v005」）。
- **反面教材 `videos/v004-claude-code-loop/`**：零件只隔半個單位、腳本寫成清單、限定語「我們認為」重複 12 次，成片後改四輪仍太擠。教訓寫進 `plan-video`、`write-script`、`animate`（標「v004」）。

## 3. 頻道識別

### 每支都一樣的

- **視覺風格（預設）**：**Dark Terminal Editorial × Bento 獨立章節舞臺**（深炭黑細網格底、高對比 Bento 卡片、清晰功能色、終端機／實體機制道具、5～7 章聚焦、演完留白消化）。若主題特別適合單一連續管線，可改選舊版「一張大圖＋鏡頭平移」，於關卡 2 說明。
- **開場先丟問題／高反差實測**，頻道介紹句放在鉤子之後。
- **收尾**：三點回顧（3 句帶走）→ 錘錘指說明欄 → 20 秒的頻道片尾動畫。
- **聲音**：使用者的複製聲音當旁白；品牌音樂只在片頭、章節轉場、片尾出現，不鋪在旁白下面；音效只放在轉折點。
  - 2026-11-27 起原本的品牌音樂停用（被 Content ID 維持認領）。使用者從 YouTube 音效庫選好新曲子之前，影片用無音樂版。見 `assets/music-library.yaml`。
- 吉祥物錘錘、高對比深色配色、強調色（琥珀金／金色）只給最重要的一個重點元素。

### 每支都要不同的

開場模式、骨架、章節舞臺構圖與機制道具、主角、視覺手法、機制角色、標題寫法。結構指紋由程式比對最近 5 支（`lib/checks/fingerprint.py`）。最大的風險是 YouTube 的「通用或重複內容」政策。
