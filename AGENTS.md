# AGENTS.md

這個 repo 是 **Presentation Layer**：把 DataSci Ocean 的**觀念卡**（`concept-wiki/`，唯讀 submodule）做成 **3Blue1Brown 風格的繁體中文 YouTube 講解影片**（橫式 16:9、目標 12～16 分鐘、硬限 3～18 分鐘、目標每週 1 支）＋ 9:16 衍生 Short。**事實正確是底線；讓觀眾想點進來、覺得切身相關，才是 Top Priority。**

- **Agent 負責**：選題到成片的所有製作、上傳成私人、排程、發布後追蹤成效。
- **使用者負責**：四個人審關卡，以及說「定版」（之後由 Agent 排程在上一支影片的 5 天後 09:00 自動公開，自 v008 起）。

**頻道一句話**：用 12～16 分鐘的動畫，把一篇 AI 論文的核心機制講清楚，講給知道 LLM、但不讀論文的人（聰明的外行）。

**每支影片都要過三個問題**：① 這個承諾會讓目標觀眾想點進來嗎？字面為真嗎？② 聰明的外行跟得上嗎？哪一段最容易讓人離開？③ 重點能用一句話說完嗎？

**使用者最在乎的**：「**動畫本身要把細節呈現出來**，讓觀眾理解整個技術到底想要表達什麼」；同時要有趣、有創意、敢誇張。誇張是手段，講清楚是目的。旁白要**飽滿自然、像真人工程師跟朋友解釋**，不要電報體短句（v006 回饋，v007 起必改）。**v3 升級（使用者 2026-12-26 拍板，v013 起，實驗 E4）**：講稿先寫工程師咖啡廳口語散文再切 TTS 句段、核心章四拍解釋法、過 Humanizer 閘門；動畫改連續空間運鏡 × 物理隱喻 × 極簡字數（Bento 文字卡不再當主舞臺）。

## 每次開始工作先做三件事

1. 和使用者一律用**繁體中文**溝通。
2. 看進度：`uv run python lib/state.py list`。有做到一半的影片就從它的狀態接續，不要從頭做。
3. 看成效有沒有到期：`uv run python lib/analytics.py --due`。標「到期」的就照 `retrospective` skill 的「成效追蹤」抓數據，並對照 `state/experiments.md` 驗收到期的實驗，再講給使用者聽——Agent 主動做，不等提醒。

要做影片，從 `.agents/skills/make-video/SKILL.md` 進去，它會告訴你現在該載入哪個步驟的 skill。

## 品質基準（細節見 `docs/quality-benchmarks.md`）

- **v3 預設（v013 起）**：
  - **講稿**：長片目標 12～16 分鐘（硬上限 18 分／約 3,600 單位）；兩階段寫稿（`prose.md` 口語散文 → `script.json` 句段）；核心章四拍（誤解 → 比喻 → 本質 → 驗證，禁止連續兩句報表唸數字，保留口語過渡與 Open Loops）；`lib/checks/humanizer.py` 閘門＋出聲自唸（`write-script`）。
  - **動畫**：連續空間運鏡（`MovingCameraScene`／`ThreeDScene`）× 物理隱喻 × 極簡字數（同時畫面字詞 ≤ 6、語意色碼），**禁止 Bento 文字卡當主舞臺**；選用 Blender MCP 混合管線（3D 縮圖＋每片 2～3 段約 10 秒高光鏡頭，`render.py` 用 FFmpeg 剪入），沒有本機 Blender 自動降級為 `ThreeDScene`（`plan-video` 第 4 節、`animate`）。使用者指定全片 3D 時走 `animate`「全片 Blender 3D」（v013）。
- **前一代標竿 `videos/v006-bash-vs-typed-tools/`（v2）**：Dark Terminal Editorial × Bento（v002–v012 預設）；v013 起只沿用它的節奏（演完留白 `hold`、漸進揭露）、聚焦章數、小元件與極簡高對比縮圖。
- **可選模式**：主題本質是單一連續管線時，可用 v001「一張大圖＋鏡頭平移」（v3 的連續空間就是它的延伸），於關卡 2 說明。v003／v005 是道具與敘事參考，v004 是反面教材。
- **頻道識別**：開場先丟問題、收尾三點回顧＋片尾動畫、複製聲音旁白、錘錘與單一強調色；**每支都要不同**的結構由 `lib/checks/fingerprint.py` 比對最近 5 支（防 YouTube「重複內容」政策）。

## 硬性限制（不可違反；想放寬必須明確問使用者）

| 類別 | 限制 |
|---|---|
| 資料來源 | 只有 concept-wiki，而且唯讀（hook 擋寫入）。**不讀 blog、不讀原論文**（說明欄的原論文／官方部落格連結只查網址與標題，見 `publish-prep`）。只用 `status: normal` 與 `author_confirmed` 的主張；`pending_author_confirmation` 一律不用 |
| 知識範圍 | **卡是事實錨點，而非表達牢籠**：實驗數字、論文歸因、技術因果與核心限定必須來自卡（教科書級前置知識 ≤ 1/3）。呈現層框景（`framing`）放寬：可加業界背景、日常痛點、工具情境對比、生活類比與口語渲染，但不捏造數據、不把背景寫成論文實驗結論 |
| 忠實 | 不加卡上沒有的實驗事實、數字、比較、因果；不說得比卡更強。**限定條件分級（2026-12-06）**：「結論性限定」（自建合成環境、理論公式非實測、自編舉例、重要反例）旁白必口語說一次；「細節規格型限定」（模型版本、context 上限、實驗參數）放畫面小字＋說明欄即可。新數字只能**把卡上數字代進卡上公式**，畫面標「代入公式計算」，查核紀錄寫算式並由程式驗算 |
| 標題與縮圖 | 去論文縮寫化、痛點／話題視角優先（論文只當證據）；優先用「具體工具＋雙數字＋反直覺減法」的鉤子公式（`plan-video` 第 5 節），不用目次式、鋪陳式；可用反差破題，但不捏造數據、每個事實承諾都要在片中講到；縮圖只用影片裡出現的元素 |
| 翻譯 | 英文、簡體的標題、說明、字幕只翻譯，不多加說法 |
| 術語 | （使用者 2026-12-23，v011）技術專有名詞先查台灣／中文工程師社群慣用說法（Google Search／Trends）；社群直接講英文的（Harness、Subagent、Prompt、Context、Agent）一律保留英文、首次出現白話交代一句，不硬翻成「外殼」等生硬中文。細則見 `write-script`；英文名稱唸法見 `rules/pronunciation.md` |
| 論文圖 | 一律依主張文字重新製作，不放原圖，不逐筆描摹；只能估讀的只畫示意，並由旁白交代 |
| 論文首頁截圖 | 例外（使用者 2026-11-22）：介紹論文時可放 PDF 第 1 頁截圖。①arXiv 授權只限 CC BY、CC BY-SA、CC0（預設授權、含 NC 都不行，改回重畫）；②只下載 PDF 轉第 1 頁，不讀內文、不當內容來源；③整頁清楚呈現、不打碼（2026-11-23）；④說明欄註明標題、作者、arXiv 編號、授權。做法見 `videos/v003-prompt-repetition/world.py` 的 `paper_page()` |
| 舉例 | 自己補的數字、例子，旁白要說出是舉例（「假設」「舉個例子」「比方說」）；畫面不放「示意」標籤 |
| 觀眾看得到的字 | 旁白、字幕、畫面、說明欄不出現內部用語：觀念卡、卡上、「作者說／作者認為」。我們就是作者，用「我們」 |
| 授權 | 只用允許營利的工具、字型（OFL）、音樂、音效。音樂只用 `assets/music-library.yaml` 記錄的曲子（不自己找、不用 AI 生成）；音效要 CC0 或允許營利，記在 `assets/sfx-library.yaml`。不複製 3b1b/videos 的程式碼與素材 |
| 不進 git | API 金鑰、OAuth 憑證（`secrets/`）、音檔、影片、音樂、音效、使用者聲音錄音。**不讀出、不印出 `.env` 與 `secrets/`**（連遮罩過的也不行），只用程式確認有沒有值 |
| 人審關卡 | 四個關卡都要使用者核准，用 `state.py approve` 記錄後才能往下走 |
| 發布範圍 | **本 repo 只管 YouTube（長片＋衍生 Short）**，不跨 repo 改部落格、不碰 IG／Threads API。用 `lib/upload.py`（長片）與 `lib/short_upload.py`（Short）上傳成**私人**（自動依根目錄 `docs/contracts.md` 契約 6 為 `datasciocean.com` 網址附 UTM）。定版後只產出 `videos/<id>/publish-receipt.json`（長片 `title`、`url`、`duration`、乾淨 `blog_url`）與 `videos/<id>/short/handoff.json`（可選第 2 支在同層 `short-2/`，`video_id` 用 `<id>-short2`）；部落格回補與 IG Reels／Threads 交給根目錄 `distribute` skill |
| 結案條件 | （使用者 2026-12-04）影片 PR review 完成／合併**還不算結束**：須接著完成 `upload.json`、上傳私人（`--go`）、排程（`--schedule --go`；長片＝上一支後 5 天 09:00，Short＝主片公開後 +1 天 09:00，可選的第 2 支 +3 天），**請使用者在 Studio 人工綁定每支 Short 的「相關影片」並確認**（API 不支援；長片是私人時選單裡找不到，須等長片排程公開／Unlisted 後才綁，checklist 見 `publish-prep` 第 6.6 節），並把 `upload.json`、`upload-result.json`、`state.json`、`publish-receipt.json` 推回 repo |
| 頻道 ID | （使用者 2026-12-12，v009 曾誤傳個人頻道）只能上傳到 **DataSci Ocean**（`UCKzu0kgUsffUddIORpQFGtQ`）。`lib/upload.py` 的 `service()`（`short_upload.py` 共用）每次授權都用 `channels.list(mine=True)` 核對 `EXPECTED_CHANNEL_ID`，不符就刪 `secrets/youtube_token.json` 並中止，請使用者重跑並改選 DataSci Ocean 品牌帳戶；**不可移除或繞過此檢查** |
| 花錢 | **Gemini TTS 已獲長期授權（2026-12-02）**，可直接合成不必停等報價（10 分鐘片約 US$0.14，2027-01-01 起約加倍）；其餘未授權付費 API 須先估金額、等同意。交付與開 PR 時回報實際 TTS 費用與本機 1080p 成片（`-nomusic.mp4`）完整絕對路徑 |
| 失敗 | 同一項失敗 3 次（查核改寫 3 輪、場景渲染 3 次、同一句 TTS 3 次）就停下來回報；**不換成投影片式的備援畫面** |
| 揭露 | 每支影片的「AI use」欄位都要有明確的建議答案；上傳前檢查 C2PA |
| 人設 | 旁白不設虛構的人名、頭像或專家身分。錘錘與各集機制角色可以有，但不冒充真人或專家 |
| 環境 | 套件都裝在專案內：`uv add`／`uv run`，不 `pip install`，不裝任何東西到全域；測試 `uv run pytest`（`lib/test_*.py`）。Blender 是選用的本機 App，repo 不依賴也不代裝，沒有就降級 `ThreeDScene` |
| git | 不自己 commit 或 push，使用者同意才 commit；只加明確路徑，不用 `git add -A` |

## 核心工作原則（完整說明與例子見 `docs/working-principles.md`）

- **問題在最便宜的那一步抓**（v004）：結構問題（太擠、像清單、構圖重複、故事跳躍）在**分鏡審**解決，成片自審只剩細節。
- **先講再切、腳本和畫面一起寫**（v3）：先寫口語散文 `prose.md`，再切成句段；每句都寫下畫面事件，寫不出畫面的句子就改寫或刪掉。
- **旁白先行**：先合成量時長再做時間軸，動畫用 `A(句 id, 比例)` 錨定；用 `--estimate` 先做的，合成後必重渲並清掉 `starts late`。
- **上游一改，下游全部重跑**：`timeline.py` → 低畫質重渲 → 版面檢查全 OK → 1080p → 接縫與逐格 → 重新混音打包。
- **能用程式檢查的一律交給 `lib/`**，Agent 只做判斷。Agent 看不到動作、聽不到聲音：靜態圖自己打開看，動作靠取樣（`filmstrip.py --step 0.25 --from --to`），聲音靠量測，沒經人眼人耳確認的要明講。
- **觀眾體驗自審**（使用者 2026-11-23）：分鏡審一次＋成片審最多 2 輪，每輪派全新 `ux-reviewer`、只給素材包、不放水（做法見 `make-video` 第 4 節）。子代理角色在 `.agents/agents/`（`fact-checker`、`visual-checker`、`ux-reviewer`），Antigravity 與 Claude Code 的派法見 `docs/working-principles.md`。
- **自己多看一輪**：交片前逐秒看兩輪；使用者說「沒問題」後再看一輪。
- **回饋是感受時先找原因再改**；交東西說清楚改了什麼、差在哪、哪些沒經人眼人耳確認、要看哪個時間點；問人用白話講「是什麼、選了會怎樣、代價、建議」；缺東西早說。
- **省額度**：skill 到該步驟才載入、程式過了才看圖、只重查／重渲改過的部分、狀態寫進檔案。
- **長片與 Short 規範雙向同步**：改長片 skill 或 `make-short` 時，另一邊也用得上的規範務必一起改。
- **高複雜度拓撲（選用）**：關卡 1–2 可借根目錄 `archify` 對齊拓撲，但絕不把 Archify 輸出匯入 Manim 成片。
- 長時間工作每個階段用一兩句話回報進度。

**什麼時候停下來問**：文件沒涵蓋或規則衝突；某條規則明顯讓內容變差且想不出兩全寫法；句子不屬於任何查核標記或需要卡上沒有的精確數字；想不出能演透核心技術的視覺舞臺；未授權付費 API、要對外公開發布、或要刪除使用者可能還要的檔案。

## 要做什麼就讀什麼

| 要做的事 | 讀 |
|---|---|
| 做影片（任何步驟） | `.agents/skills/make-video/SKILL.md`，它再指到各步驟的 skill |
| 做衍生 Short（長片定案後） | `.agents/skills/make-short/SKILL.md` |
| 成效追蹤、回顧、修改規則 | `.agents/skills/retrospective/SKILL.md`；改進實驗登記與驗收 `state/experiments.md` |
| 批次修已公開影片的說明欄（先得到使用者同意） | `lib/fix_descriptions.py` 開頭說明：`--backup` → 預演 → `--confirm`，並在 `state/experiments.md` 登記 |
| 品質標竿、歷史範例、頻道識別 | `docs/quality-benchmarks.md` |
| 工作原則完整版、子代理派法 | `docs/working-principles.md` |
| 卡的格式、怎麼用卡 | `rules/card-format.md`；錨點寫法 `rules/from-social-media/anchor-writing-rules.md` |
| 片長字數、固定句、發音 | `rules/speech-rate.md`、`rules/fixed-lines.md`、`rules/pronunciation.md` |
| 外部規則現況（YouTube、Gemini，每季重查） | `rules/external-rules.md` |
| 環境、聲音重建、YouTube 帳號設定 | `docs/setup.md`、`docs/voice-recording.md`、`docs/youtube-upload.md` |

背景資料，平常不用讀：`rules/research-distilled.md`、`pre-plan/`（不動）。與 skill 衝突時以 skill 為準。

## 目錄

```
.agents/skills/   make-video（總流程）＋每步一份 skill、make-short、retrospective
.agents/agents/   子代理規格：fact-checker、visual-checker、ux-reviewer
.agents/hooks/    protect_wiki.py（擋寫入 concept-wiki；設定在 .agents/hooks.json）
concept-wiki/     submodule，唯讀
config/           style.json、voice.json、zh-cn-terms.yaml
rules/            卡格式、語速、固定句、發音、外部規則；from-social-media/、from-podcast/ 寫稿參考
lib/              kit.py（Manim 工具箱）、state.py、tts_gemini.py、timeline.py、render.py（含 Blender 片段剪入／降級）、mix.py、upload.py、
                  short_upload.py、analytics.py、fix_descriptions.py（批次修舊片說明欄）…；checks/（claims、fonts、humanizer、sheet、seams、frames、filmstrip、stt、fingerprint、uxpack、board）；test_*.py
assets/           fonts/（OFL）、brand/、music-library.yaml、sfx-library.yaml；music/、sfx/、voice/ 不進 git
secrets/          YouTube OAuth（不進 git，不讀出）
videos/<id>/      文字產物：state.json、plan.md、design.md、prose.md（v3）、script.json、factcheck.json、timeline.json、world.py、board.py、
                  scenes.py、thumb.py、review/、upload.json、publish-receipt.json、short/handoff.json（可選 short-2/）、d7.json、d28.json
out/<id>/         音檔、渲染、成片、blender/（選用 3D 片段與縮圖）、short/（不進 git）
state/            inventory.md、performance.md／.json（供根目錄 analytics）、experiments.md（改進實驗與驗收）、ops/（線上批次改動的改前備份與明細）；cards.yaml 首次 `state.py card` 時產生
docs/             quality-benchmarks、working-principles、setup、voice-recording、youtube-upload、mascot/
```

影片 ID 格式 `v<三位數>-<主題 slug>`，例如 `v001-rrf-rank-fusion`。

## Worktree 與跨 Repo 邊界

- **Worktree**：在 `.worktrees/<task-slug>` 開工須 `git submodule update --init --remote` 初始化 `concept-wiki/`，並軟連結主 clone 的 `.env`、`secrets/`、`assets/music/`、`assets/sfx/`；Manim 渲染帶 `DYLD_FALLBACK_LIBRARY_PATH="$PWD/.sysdeps/lib"`。移除前先把 `out/<id>` 歸位回主 clone 並 `rm -f` 軟連結。
- **跨 Repo 契約**：`publish-receipt.json` 與 `short/handoff.json` 以根目錄 `docs/contracts.md` 為 SSOT；本 repo 保留 `retrospective` 與 `state/performance.json` 採集（`top_videos[].ours`：長片為影片 ID、衍生 Short 為 `<影片 ID> (short)`、第 2 支為 `<影片 ID> (short-2)`、轉型前舊片為 `null`），跨平台總分析由根目錄 `analytics` skill 執行。
- **文件同步**：PR 若修改 skill、腳本或跨 repo 交接檔，須同 PR 更新本檔；因成效分析而改 skill／規則的 PR，須同 PR 在 `state/experiments.md` 登記實驗編號與驗收門檻；新增細節優先寫進對應 skill 或 `docs/`，本檔只放定位、紅線與索引。
