# AGENTS.md

這個 repo 是 **Presentation Layer**，把 DataSci Ocean 的**觀念卡**（`concept-wiki/`，唯讀 submodule）做成 **3Blue1Brown 風格的繁體中文 YouTube 講解影片**：橫式 16:9、3～15 分鐘、目標每週 1 支。**事實正確是底線，但讓觀眾想點進來看、覺得跟自己切身相關，才是本層的 Top Priority。**

- **Agent 負責**：選題到成片的所有製作、上傳成私人、發布後追蹤成效。
- **使用者負責**：四個人審關卡，以及說「定版」（之後由 Agent 排程在上一支影片的 5 天後 09:00 自動公開，自 v008 起）。

**頻道一句話**：用 3～15 分鐘的動畫，把一篇 AI 論文的核心機制講清楚，講給知道 LLM、但不讀論文的人（聰明的外行）。

**每支影片都要過三個問題**：

1. 這個承諾會讓目標觀眾想點進來嗎？字面為真嗎？
2. 聰明的外行跟得上嗎？哪一段最容易讓人離開？
3. 重點能用一句話說完嗎？

**使用者最在乎的**：「**動畫本身要把細節呈現出來**，讓觀眾理解整個技術到底想要表達什麼」；同時要有趣、有創意、敢誇張，讓人想看完。誇張是手段，講清楚是目的。

## 每次開始工作先做三件事

1. 和使用者一律用**繁體中文**溝通。
2. 看進度：`uv run python lib/state.py list`。有做到一半的影片就從它的狀態接續，不要從頭做。
3. 看成效有沒有到期：`uv run python lib/analytics.py --due`。標「到期」的就照 `retrospective` skill 的「成效追蹤」抓數據，並把結果講給使用者聽。這件事由 Agent 主動做，不等使用者提醒。

要做影片，從 `.agents/skills/make-video/SKILL.md` 進去，它會告訴你現在該載入哪個步驟的 skill。

## 品質基準：v006（預設新標竿）與歷史範例

**目前最新預設標竿 `videos/v006-bash-vs-typed-tools/`（v2 Dark Terminal Editorial × Bento，2026-12-01 合併進 main）**：破框重做後，使用者肯定動畫與視覺表現明顯升級。新影片**預設照 v006 v2 的架構與視覺語言做**，並同步修正使用者點出的旁白問題：

1. **Dark Terminal Editorial × Bento 獨立章節舞臺**：深炭黑細網格底（`#090D16`）＋柔和氛圍光暈＋高對比圓角 Bento 卡片（`#111827`）＋珊瑚紅／霓虹綠／電光藍／琥珀金功能色＋真實終端機視窗；每章以 `C0 = ORIGIN` 自成潔淨獨立舞臺（絕不露鄰站殘線），一進場呈現低調 Bento 骨架，講到該區塊才點亮。
2. **5～7 章聚焦、少塞概念**：砍掉次要統計與細枝末節，集中講透核心機制與實戰 takeaways（v006 v2 從 9 場壓到 6 章）。
3. **留白消化（`hold`）**：每個概念演完、關鍵數字揭曉後，給足停頓（`hold` 0.35～0.70 秒）讓觀眾消化，不要還沒看懂就被推到下一段。
4. **極簡高對比縮圖**：雙卡對撞、超大核心數字、2～6 字互補大字，手機 2 秒可讀（見 `videos/v006-bash-vs-typed-tools/thumb.py`）。
5. **使用者最新關鍵回饋（最重要，v007 起必改）**：使用者覺得 v006 v2 動畫已經很棒，但 **「有時候講話內容太簡短，反而有點 AI 感」**。因此寫腳本與旁白時，必須讓講話內容**更飽滿自然**——像真人工程師在跟朋友解釋一樣，有自然的鋪陳、口語轉折、交代「為什麼重要」與具體畫面感，**不要過度壓縮成電報體短句或條列報數**（同時守住單條字幕 ≤ 2 行 × 18 字、事實 100% 忠實、相容 `claims.py`／`fonts.py`／`timeline.py`）。

做新影片前先看 v006 v2 這幾個檔：

| 檔案 | 看什麼 |
|---|---|
| `videos/v006-bash-vs-typed-tools/design.md` | 第 8 節：Dark Terminal Editorial × Bento 設計決策、6 章結構與踩坑紀錄 |
| `videos/v006-bash-vs-typed-tools/world.py` | 預設可直接複用的 Bento 元件庫（`dark_canvas`、`bento_card`、`chapter_badge`、`hero_header`、`pill_badge`、`terminal_window`、`num_badge`、`prog_bar`） |
| `videos/v006-bash-vs-typed-tools/scenes_a.py`、`scenes_b.py` | 獨立章節舞臺的節奏、漸進點亮、留白與收尾寫法（**註**：`v006/board.py` 仍為舊版 v1 大圖分鏡，新片 Bento 分鏡請改參考 `v006/scenes_a.py` 或 `v007/board.py`） |
| `videos/v006-bash-vs-typed-tools/thumb.py` | 極簡高對比三張候選縮圖（各押不同槓桿） |
| `videos/v001-rrf-rank-fusion/`（`plan.md`、`review/`、`upload.md`） | 規劃書、關卡審查包、上傳清單格式，以及舊版「一張大圖＋鏡頭平移」參考 |

**歷史範例與可選模式**：

- **`videos/v001-rrf-rank-fusion/`（https://youtu.be/vVW26HKH7n0）**：第一支定版影片，確立了「一張大圖＋鏡頭平移」做法。如果主題本質上是一條單一連續管線或流程，仍可選用此模式。
- **`videos/v003-prompt-repetition/`**：`world.py` 的論文首頁截圖 `paper_page()`、會被按下去的鍵帽、角色加泡泡，教訓已寫進各步驟 skill（標「v003」）。
- **`videos/v005-llm-verifier/`**：舊版一張大圖路線的最高水準，完整走過分鏡審，特色是「每一站一個實體道具，物理行為就是機制」、機制角色表情演出、數線取代 2×2 表格（`k_table()`）、先暗後亮。這些機制道具與敘事紀律在 Bento 舞臺裡一樣適用（標「v005」）。
- **反面教材 `videos/v004-claude-code-loop/`**：零件只隔半個單位、腳本寫成清單、限定語「我們認為」重複 12 次，成片後改四輪仍太擠。教訓寫進 `plan-video`、`write-script`、`animate`（標「v004」）。

### 每支都一樣的（頻道識別）

- **視覺風格（預設）**：**Dark Terminal Editorial × Bento 獨立章節舞臺**（深炭黑細網格底、高對比 Bento 卡片、清晰功能色、終端機／實體機制道具、5～7 章聚焦、演完留白消化）。若主題特別適合單一連續管線，可改選舊版「一張大圖＋鏡頭平移」，於關卡 2 說明。
- **開場先丟問題／高反差實測**，頻道介紹句放在鉤子之後。
- **收尾**：三點回顧（3 句帶走）→ 錘錘指說明欄 → 20 秒的頻道片尾動畫。
- **聲音**：使用者的複製聲音當旁白；品牌音樂只在片頭、章節轉場、片尾出現，不鋪在旁白下面；音效只放在轉折點。
  - 2026-11-27 起原本的品牌音樂停用（被 Content ID 維持認領）。使用者從 YouTube 音效庫選好新曲子之前，影片用無音樂版。見 `assets/music-library.yaml`。
- 吉祥物錘錘、高對比深色配色、強調色（琥珀金／金色）只給最重要的一個重點元素。

### 每支都要不同的

開場模式、骨架、章節舞臺構圖與機制道具、主角、視覺手法、機制角色、標題寫法。結構指紋由程式比對最近 5 支（`lib/checks/fingerprint.py`）。最大的風險是 YouTube 的「通用或重複內容」政策。

## 硬性限制（不可違反；想放寬必須明確問使用者）

| 類別 | 限制 |
|---|---|
| 資料來源 | 只有 concept-wiki，而且唯讀（hook 擋寫入）。**不讀 blog、不讀原論文。**（說明欄要放原論文、官方技術部落格的連結：只查網址與標題，不讀內容，見 publish-prep） 只用 `status: normal` 與 `author_confirmed` 的主張；`pending_author_confirmation` 一律不用 |
| 知識範圍 | **卡是事實錨點，而非表達牢籠**：所有實驗數字、論文歸因、技術因果與核心限定必須來自觀念卡（教科書級前置知識佔比 ≤ 1/3）。**呈現層框景（`framing`）明確放寬**：為了吸引點擊與建立共鳴，允許加入業界普遍背景、讀者日常痛點、熱門工具情境對比、生活類比與口語渲染，只要不捏造數據、不把背景寫成論文實驗結論即可 |
| 忠實 | 不加卡上沒有的實驗事實、數字、比較、因果；不說得比卡更強；**限定條件分級呈現（2026-12-06）**：影響觀眾判斷該不該相信數字的「結論性限定」（如自建合成環境、理論公式非實測、自編舉例、重要反例）旁白必口語說一次（避免連續堆疊唸成論文腳註）；「細節規格型限定」（如模型版本、context 上限、附帶操作說明／用量讀數等實驗參數）放畫面小字＋說明欄即可。新數字只有一種來源：**把卡上的數字代進卡上的公式**算出來，畫面標「代入公式計算」，查核紀錄寫出算式並由程式驗算 |
| 標題與縮圖 | **去論文縮寫化、痛點／話題視角優先**（論文與實驗只當背後的證據）：可以用反差、業界痛點或日常怪現象破題，只要不捏造數據、每個事實承諾都是影片裡真的講到的事；縮圖只用影片裡出現的元素 |
| 翻譯 | 英文、簡體的標題、說明、字幕只翻譯，不多加說法 |
| 論文圖 | 一律依主張文字重新製作，不放原圖，不逐筆描摹；只能估讀的只畫示意，並由旁白交代 |
| 論文首頁截圖 | 例外（使用者 2026-11-22）：介紹論文時**可以放 PDF 第 1 頁的截圖**，條件：①先查 arXiv 頁面的授權，只有 CC BY、CC BY-SA、CC0 可用（arXiv 預設授權、含 NC 的都不行，改回重畫）；②只下載 PDF 轉第 1 頁成圖，不讀內文、不當內容來源；③整頁清楚呈現，不用打碼（使用者 2026-11-23：論文是公開的）；④說明欄註明出處（標題、作者、arXiv 編號、授權）。做法見 `videos/v003-prompt-repetition/world.py` 的 `paper_page()` |
| 舉例 | 自己補的數字、例子，旁白要說出這是舉例（「假設」「我們來舉個例子」「比方說」）；畫面不放「示意」標籤 |
| 觀眾看得到的字 | 旁白、字幕、畫面、說明欄不出現內部用語：觀念卡、卡上、「作者說／作者認為」。我們就是作者，用「我們」 |
| 授權 | 只用允許營利的工具、字型（OFL）、音樂、音效。音樂只用 `assets/music-library.yaml` 記錄的曲子，不自己找、不用 AI 生成；音效要 CC0 或允許營利，記在 `assets/sfx-library.yaml`。不複製 3b1b/videos 的程式碼與素材 |
| 不進 git | API 金鑰、OAuth 憑證（`secrets/`）、音檔、影片、音樂檔、音效檔、使用者的聲音錄音。**不讀出、不印出 `.env` 和 `secrets/` 的內容**，連遮罩過的也不行；只用程式確認有沒有值 |
| 人審關卡 | 四個關卡都要使用者核准，用 `state.py approve` 記錄後才能往下走 |
| 發布與跨平台交接 | **本 repo 只管 YouTube（長片＋衍生 Short），不跨 repo 改部落格，也不碰 IG / Threads API。** Agent 可用 `lib/upload.py`（長片）與 `lib/short_upload.py`（Short）上傳成**私人**並填好欄位（兩者會自動依根目錄 `docs/contracts.md` 契約 6 為說明欄內的 `datasciocean.com` 網址附加標準 UTM）。**長片結案條件（使用者 2026-12-04）**：當影片 PR review 完成（使用者確認沒問題／合併 PR）之後，**務必接著完成 `upload.json`、上傳成私人（`--go`）並設定好排程發布時間（`--schedule --go`，長片：上一支後 5 天 09:00，自 v008 起；Short：主片公開後 +1 天 09:00），且將上架紀錄（`upload.json`、`upload-result.json`、`state.json`、`publish-receipt.json`）推回 repo，長片任務才算真正結束**。長片與 Short 定版後，只須在本 repo 產出標準交接檔 `videos/<id>/publish-receipt.json`（含長片 `title`、`url`、`duration`、乾淨來源 `blog_url`）與 `videos/<id>/short/handoff.json`，**部落格 front matter 回補與 IG Reels / Threads 發布統一交由根目錄主控代理（`distribute` skill）處理**。**頻道 ID 強制檢查（使用者 2026-12-12，v009 曾誤傳個人頻道）**：長片與 Short 只能上傳到 **DataSci Ocean**（`UCKzu0kgUsffUddIORpQFGtQ`）；`lib/upload.py` 的 `service()`（`short_upload.py` 共用）每次取得授權都會用 `channels.list(mine=True)` 核對 `EXPECTED_CHANNEL_ID`，不符就刪除 `secrets/youtube_token.json` 並中止，請使用者重跑並在授權頁改選 DataSci Ocean 品牌帳戶；不可移除或繞過此檢查 |
| 花錢 | **Gemini TTS 已獲使用者長期授權（2026-12-02），可直接執行合成不必停等報價確認**（一支 10 分鐘影片約 US$0.14，2027-01-01 起約加倍）；其餘未授權的付費外部 API 仍須先估金額、等使用者同意。完成交付與開 PR 時務必回報實際 TTS 費用與**本機最終 1080p 成片（`-nomusic.mp4`）的完整絕對路徑** |
| 失敗 | 同一項失敗 3 次（查核改寫 3 輪、場景渲染 3 次、同一句 TTS 3 次）就停下來回報；**不換成投影片式的備援畫面** |
| 揭露 | 每支影片的「AI use」欄位都要有明確的建議答案；上傳前檢查 C2PA |
| 人設 | 旁白不設虛構的人名、頭像或專家身分。錘錘與各集的機制角色可以有，但不冒充真人或專家 |
| 環境 | **所有套件都裝在專案內**：`pyproject.toml` 加 `uv`（`uv add`、`uv run`），不 `pip install`，不安裝任何東西到全域 |
| git | 不自己 commit 或 push，使用者同意才 commit；只加明確的路徑，不用 `git add -A` |

## 工作原則

- **問題要在最便宜的那一步抓到**（v004）。同一個問題的修正成本：
  - 規劃時：改一張草圖；
  - 分鏡時：改一格靜態畫面；
  - 旁白合成後：改句子就要重新合成、重新查核；
  - 成片後：還要重渲、重檢查、重新混音。

  所以結構問題（太擠、像清單、構圖重複、故事跳躍）要在**分鏡審**解決：腳本查核過、旁白合成之前，先把每一拍的靜態畫面擺出來給審查員看（`write-script` 的「分鏡審」）。成片後的自審只該剩下細節。
- **腳本和畫面一起寫**：每一句都寫下「這時畫面上發生什麼事」（分鏡稿）。寫不出畫面事件的句子，就是觀眾會滑走的句子，要改寫或刪掉。不要寫完旁白，才去想要配什麼畫面。
- **旁白先行**：先合成旁白、量出實際時長，才有時間軸；動畫用 `A(句 id, 比例)` 錨在旁白上，不寫絕對秒數。
  - 旁白還沒合成時（例如碰到每日上限），可以先用 `timeline.py --estimate` 寫動畫；合成後一定要重渲、清掉 `starts late`。
- **能用程式檢查的，一律交給 `lib/`**：字幕、響度、版面（含「太近」、容器內距、連線交叉與動作中的碰撞）、接縫、逐格、字型、查核標記、數字。Agent 只做判斷。
- **高複雜度系統拓撲規劃（選用）**：遇多元件系統架構主題，可在關卡 1–2 借用根目錄 Main Agent 的 `archify` skill 快速拉互動原型對齊拓撲與因果鏈，但**絕不將 Archify SVG／WebM 直接匯入 Manim 成片**（見 `plan-video/SKILL.md` §4）。
- **Agent 看得到靜態圖，看不到動作，也聽不到聲音。** 縮圖、分鏡、逐秒縮圖都要自己用 `read_file` 打開看，看到的就算數。
  - 動作進行中的樣子（兩個東西擦身而過、節奏、流暢度）靠程式取樣，以及在移動的地方加密縮圖（`filmstrip.py --step 0.25 --from --to`）。
  - 聲音只能靠量測。
  - 沒有經過人眼或人耳確認的地方要明講，不要假裝確認過。
- **上游一改，下游全部重跑**：改句子、重新合成旁白、改留白都會改時間軸。順序固定：`timeline.py` → 低畫質重渲 → 版面檢查清到全部 OK → 1080p → 接縫與逐格檢查 → 重新混音打包。
- **自己多看一輪**：交片前逐秒看完整片兩輪。使用者說「沒問題」之後再看一輪，v001 每次回看都還抓得到東西。
- **交給使用者之前，一定要過「觀眾體驗自審」**（使用者 2026-11-23）。做法見 `make-video` 第 4 節。
  - **做什麼**：用 `define_subagent`（讀取 `.agents/agents/ux-reviewer.md` 作為系統提示詞）＋ `invoke_subagent` 派全新的 `ux-reviewer` 子代理，看故事線順不順、動畫吸不吸引人、標題縮圖會不會讓人想點。
  - **分兩次**：
    1. **分鏡審**：旁白合成之前看分鏡，結構問題在這裡改。
    2. **成片審**：最多 2 輪，`must` 全部修掉才交。
  - **不放水**：子代理只拿素材包、不拿主代理的解釋；每一輪都換新的子代理；分數和沒修的項目照實寫給使用者。
  - **為什麼**：v003 沒做這一步，使用者看到第 40 秒就得叫 Agent「自己再重新檢查一遍」。v004 只做了成片審，結構問題到那時已經改不動。
- **派子代理的方式（雙平台對照）**：`.agents/agents/` 放了三個專用角色（`fact-checker.md`、`visual-checker.md`、`ux-reviewer.md`），兩套平台都必須「獨立開新子代理、只給素材與規格、不洩漏主代理辯解」：
  - **Antigravity**：先讀取 `.agents/agents/<角色>.md`，用 `define_subagent` 註冊（依檔案開頭權限設定 `EnableWriteTools`），再用 `invoke_subagent` 呼叫。
  - **Claude Code**：先用 `Read` 讀取 `.agents/agents/<角色>.md` 角色規格檔，再使用 `Agent` 工具派任獨立子代理（把規格檔內容與素材路徑交給子代理執行，不夾帶主代理的設計意圖）。
- **回饋是感受時，先找原因再改**：「粗糙」「吵」「沒活力」「好醜」這類回饋，先對照範例、量測、逐格看，找出具體原因，再改，並把原因告訴使用者。只調一個參數就重交，通常會再被退。
- **交東西時說清楚**：這一版改了什麼、和上一版差在哪、哪些沒有經過人眼或人耳確認、要使用者特別看哪個時間點；成片附上開啟指令。
- **問人時用白話說四件事**：這是什麼、選了會怎樣、代價是什麼、我的建議。
- **缺東西要早說**：需要使用者提供或決定的東西（聲音、字型、授權、帳號設定），在用到之前的步驟就問。
- **省額度**：skill 到該步驟才載入；程式檢查過了才看圖；查核只重查改過的句子；動畫只重渲改過的場景；狀態都寫進檔案，隨時可以開新對話接續。
- **長片與 Short 雙向同步 Skill 規範**：本 repo 的輸出同時包含**長片（video）**與**衍生短片（short）**。未來只要更新了長片相關 skill（如 `write-script`、`narrate`、`animate`、`publish-prep`、`ux-reviewer`）或 Short 相關 skill（`make-short`），**凡是另一邊也用得上的規範（口語自然度、TTS 語氣白名單、Bento 防重疊／內距檢查、關鍵影格品檢等），務必同步更新兩邊**，避免長短片品質標準脫節。
- 長時間工作每個階段用一兩句話回報進度。

### 什麼時候停下來問

- 文件沒涵蓋的情況，或規則彼此衝突；
- 某條規則明顯讓內容變差。先想想有沒有寫法能同時守住規則、又不讓內容變差，想不到再問。
  - 例子（v004）：審查員兩輪都說「我們認為」太多。這可以自己改寫解決：限定語每段只說一次，後面的句子承接。不該留到成片，再當成「規則要求」丟給使用者。
- 句子不屬於任何查核標記，或需要卡上沒有的精確數字；
- 想不出清楚的視覺舞臺或機制道具來把核心技術演透；
- 未授權的付費外部 API（**Gemini TTS 已獲長期授權，可直接執行並於交付時回報總花費**）、要對外公開發布、或要刪除使用者可能還要的檔案。

## 要做什麼就讀什麼

| 要做的事 | 讀 |
|---|---|
| 做影片（任何步驟） | `.agents/skills/make-video/SKILL.md`，它再指到各步驟的 skill |
| 做衍生 Short（長片定案後） | `.agents/skills/make-short/SKILL.md`（9:16 Bento、雙片尾、`short_upload.py`、`handoff.json`） |
| 成效追蹤、回顧、修改規則 | `.agents/skills/retrospective/SKILL.md` |
| 卡的格式、怎麼用卡 | `rules/card-format.md`；錨點類型的寫法在 `rules/from-social-media/anchor-writing-rules.md` |
| 片長字數門檻 | `rules/speech-rate.md` |
| 固定句、發音 | `rules/fixed-lines.md`、`rules/pronunciation.md` |
| 外部規則現況（YouTube、Gemini） | `rules/external-rules.md`（每季重查） |
| 環境、聲音重建、YouTube 帳號設定 | `docs/setup.md`、`docs/voice-recording.md`、`docs/youtube-upload.md` |

背景資料，平常不用讀：`rules/research-distilled.md`（開站前的研究結論）、`pre-plan/`（原始規劃書與研究報告，不動）。它們和 skill 衝突時，以 skill 為準。

## 目錄

```
AGENTS.md                 本檔：頻道定位、硬性限制、工作原則
.agents/skills/           make-video（總流程）＋每步一份 skill（含 make-short）；retrospective（單片留存復盤與頻道快照）
.agents/agents/           子代理角色規格：fact-checker（查核員）、visual-checker（視覺檢查員）、ux-reviewer（觀眾體驗審查員）
.agents/hooks.json        Antigravity 生命週期 hook 設定
.agents/hooks/            protect_wiki.py：擋寫入 concept-wiki
concept-wiki/             submodule，唯讀
config/                   style.json（版面、配色、字幕）、voice.json（TTS 聲音）、zh-cn-terms.yaml
rules/                    卡格式、語速、固定句、發音、外部規則、研究結論；from-social-media/、from-podcast/ 是寫稿用的參考
lib/                      kit.py（Manim 工具箱、錘錘、片尾動畫）、cards.py、state.py、tts_gemini.py、timeline.py、
                          render.py、mix.py、sfx.py、package.py、upload.py、short_upload.py、analytics.py、
                          checks/（claims、fonts、sheet、seams、frames、filmstrip、stt、fingerprint、uxpack、board）
assets/                   fonts/（OFL）、brand/logo.png、music-library.yaml 與 sfx-library.yaml（授權紀錄）；
                          music/、sfx/ 的音檔和 voice/ 不進 git
secrets/                  YouTube 的 OAuth 憑證與授權（不進 git，不讀出）
videos/<影片 ID>/          一支影片的文字產物：state.json、plan.md、design.md、script.json、factcheck.json、timeline.json、
                          world.py、board.py（分鏡）、scenes.py、thumb.py、fingerprint.json、review/、upload.md、upload.json、
                          publish-receipt.json、short/（含 handoff.json）、d7.json、d28.json
out/<影片 ID>/             音檔、渲染、成片、short/（不進 git）
state/                    inventory.md（題材庫存）、cards.yaml、performance.json（跨平台快照供根目錄 analytics 讀取）
docs/                     給人看的：環境、聲音錄音、YouTube 設定、吉祥物設計
pre-plan/                 原始規劃書與研究報告（不動）
```

## Worktree 環境與治理守則

- **Worktree 並發環境**：在 `.worktrees/<task-slug>` 開工時，須初始化 `concept-wiki/` submodule（`git submodule update --init --remote`），並軟連結主 clone 的 `.env`、`secrets/`、`assets/music/`、`assets/sfx/`；執行 Manim 渲染時須帶 `DYLD_FALLBACK_LIBRARY_PATH="$PWD/.sysdeps/lib"`。移除 worktree 前先將 `out/<id>` 歸位回主 clone 並 `rm -f` 軟連結。
- **跨 Repo 契約與成效分工**：`publish-receipt.json` 與 `short/handoff.json` 契約以根目錄 `docs/contracts.md` 為 SSOT；本 repo 保留 `retrospective`（單片留存對照場景）與 `state/performance.json` 採集，跨平台成效總分析由根目錄 `analytics` skill 執行。
- **文件同步檢查點**：若本 PR 修改 skill、腳本或跨 repo 交接檔，須於同 PR 同步更新本檔 `AGENTS.md`。

影片 ID 的格式是 `v<三位數>-<主題 slug>`，例如 `v001-rrf-rank-fusion`。
