# AGENTS.md

這個 repo 是 **Presentation Layer**：把 DataSci Ocean 的**觀念卡**（`concept-wiki/`，唯讀 submodule）做成繁體中文 YouTube 講解動畫（橫式 16:9）與 9:16 衍生 Short。**事實正確是底線；讓觀眾想點進來、覺得切身相關，才是 Top Priority。**

**頻道一句話**：用 12～16 分鐘的動畫，把一篇 AI 論文的核心機制講清楚，講給知道 LLM、但不讀論文的人（聰明的外行）。

**每支影片都要過三個問題**：① 這個承諾會讓目標觀眾想點進來嗎？字面為真嗎？② 聰明的外行跟得上嗎？哪一段最容易讓人離開？③ 重點能用一句話說完嗎？

**使用者最在乎的**：動畫本身要把技術細節呈現出來，同時有趣、有創意、敢誇張；誇張是手段，講清楚是目的。旁白飽滿自然，像真人工程師跟朋友解釋。

本檔只放定位、分工、紅線與索引。做法在各 skill，同一條規則只寫一處。

## 每次開始工作先做三件事

1. 和使用者一律用**繁體中文**溝通。
2. 新 worktree 先照 `docs/setup.md`「Worktree」備好環境。看進度：`uv run python lib/state.py list`。有做到一半的影片就從它的狀態接續，不要從頭做。
3. 看成效有沒有到期：`uv run python lib/analytics.py --due`。標「48 小時急診」的跑 `--triage-48h`，標「到期」的照 `retrospective` skill 抓數據、驗收 `state/experiments.md` 的實驗，再講給使用者聽。Agent 主動做，不等提醒。

要做影片，從 `.agents/skills/make-video/SKILL.md` 進去。被指派的是別的任務（改 skill、修程式）時，第 2、3 項看過就好，不要順便開工。

## 誰負責什麼

| 角色 | 負責 | 不做 |
|---|---|---|
| **Repo Agent**（在本 repo 工作的你） | 選題到成片、Short；上傳 YouTube 私人、定版後排程；寫交接檔；抓 YouTube 成效；開 PR 並推上後續更新 | **停在 PR**：不自行 merge、不刪 worktree、不改 Blog／Social 等其他 repo、不碰 IG／Threads API |
| **Root Main Agent**（根目錄主控代理） | 開 worktree 與派工；使用者同意後合併 PR，並做收尾（清中繼檔、成片歸位主 clone、移除 worktree）；`distribute`（Blog 回補、IG／Threads 發布）；`analytics`（跨平台總報） | 不代寫本 repo 的內容或程式 |
| **使用者** | 四個關卡、說「定版」、在 Studio 做 API 做不到的事（綁定 Short「相關影片」、貼 Short 置頂留言、片尾畫面、縮圖 A/B 測試）、決定 PR 合併 | — |

交接檔 `publish-receipt.json`、`short/handoff.json` 的格式以根目錄 `docs/contracts.md` 為準（「根目錄」指工作區 `/Users/johnnyhwu/Desktop/datasciocean/`，不是本 repo 的 `docs/`）。結案順序見 `make-video` 第 7 節。

## 硬性限制（不可違反；想放寬必須明確問使用者）

| 類別 | 限制 |
|---|---|
| 資料來源 | 只有 concept-wiki，而且唯讀（`protect_wiki.py` hook 會擋寫入）。**不讀 blog、不讀原論文**（說明欄連結只查網址與標題）。只用 `status: normal` 與 `author_confirmed` 的主張；`pending_author_confirmation` 一律不用 |
| 知識範圍 | 實驗數字、論文歸因、技術因果與核心限定必須來自卡；教科書級前置知識 ≤ 1/3。業界背景、日常痛點、生活類比（`framing`）可以自由寫，但不捏造數據、不寫成論文結論 |
| 忠實 | 不加卡上沒有的事實、數字、比較、因果；不說得比卡更強。結論性限定旁白要口語說一次，細節規格放畫面小字或說明欄。新數字只能把卡上數字代進卡上公式，並由程式驗算（`write-script`） |
| 標題與縮圖 | 每個承諾片中都要講到；只用影片裡出現的元素；不捏造數據（`plan-video` 第 5 節）。縮圖蓋固定識別區、三模板輪替，並過九宮格 2 秒盲測（`publish-prep` 第 2 節） |
| 理解度 | 合成旁白之前要過 TeachQuiz：看後 ≥ 80%，且高於對照組 ≥ 30 pp；不為了過關換題目（`write-script`） |
| 翻譯 | 英文、簡體的標題、說明、字幕只翻譯，不多加說法 |
| 術語 | 社群直接講英文的術語（Harness、Agent、Context…）保留英文，首次出現白話交代，不硬翻（`write-script`） |
| 論文圖 | 依主張文字重新製作，不放原圖、不描摹。唯一例外是授權允許的論文首頁截圖（`plan-video` 第 4 節） |
| 舉例 | 自己補的數字、例子，旁白要說出是舉例；畫面不放「示意」標籤 |
| 觀眾看得到的字 | 不出現內部用語：觀念卡、卡上、「作者說／作者認為」。我們就是作者，用「我們」 |
| 授權 | 只用允許營利的工具、字型（OFL）、音樂、音效、3D 素材。音樂只用 `assets/music-library.yaml` 記錄的，不自己找、不用 AI 生成。不複製 3b1b/videos 的程式碼與素材 |
| 憑證 | **不讀出、不印出 `.env` 與 `secrets/`**（遮罩過的也不行），只用程式確認有沒有值 |
| 不進 git | 憑證、音檔、影片、音樂、音效、使用者聲音錄音、`out/` |
| 聲紋隱私 | 使用者原音 `assets/voice/reference1.wav` **絕不 commit、不上傳**（repo 是公開的）。正本只放主 clone，worktree 用軟連結取用，開 PR 前 `rm -f` 連結（`docs/setup.md`） |
| 人審關卡 | 四個關卡都要使用者核准，用 `state.py approve` 記錄後才能往下走 |
| 發布 | 只上傳成**私人**，上傳前先得到同意；說「定版」後才排程。只能上傳到 **DataSci Ocean** 頻道，`lib/upload.py` 的頻道 ID 核對**不可移除或繞過** |
| 花錢 | 旁白用本機 VoxCPM2，零費用、無次數上限。任何付費 API 先估金額、等同意 |
| 公開留言 | 程式只產生文案，不代發、不代置頂（`short_upload.py --comment` 沒有 `--go`） |
| 失敗 | 同一項失敗 3 次（查核改寫、TeachQuiz、縮圖盲測、場景渲染、同一句 TTS）就停下來回報；**不換成投影片式的備援畫面** |
| 硬碟 | Blender 逐幀 PNG 在該場 `.mp4` 驗證格數後**立即刪除**；完片只留成片、字幕與 metadata（`docs/setup.md`「硬碟與中繼檔」） |
| 揭露 | 每支影片的「AI use」欄位都要有明確的建議答案；上傳前檢查 C2PA |
| 人設 | 旁白不設虛構的人名、頭像或專家身分；錘錘與機制角色不冒充真人或專家 |
| 環境 | 套件都裝在專案內（`uv add`／`uv run`），不裝到全域。Blender 是選用的本機 App，不代裝 |
| git | 使用者同意才 commit 或 push（派工指示寫明要開 PR 就算同意）；只加明確路徑，不用 `git add -A` |

## 工作原則

- **問題在最便宜的那一步抓**：結構問題在分鏡審解決，不留到成片。
- **上游一改，下游全部重跑**。能用程式檢查的交給 `lib/`，Agent 只做判斷。
- **看不到動作、聽不到聲音就明講**，不假裝確認過。
- **技術解說預設 2D，真的需要空間感才用 3D**（使用者 2026-12-28）。
- **零論文前提、先口語鋪陳再給數據**：假設觀眾懂基本 AI 但沒讀過這篇論文；任何實驗結果或數字前必先口語交代背景（不可只靠畫面小字），詳見 `write-script` 與 `make-short`。
- **長片與 Short 的規範雙向同步**：改一邊時，另一邊也用得上的一起改。

說明、例子、子代理派法與「什麼時候停下來問」見 `docs/working-principles.md`。

## 要做什麼就讀什麼

| 要做的事 | 讀 |
|---|---|
| 做影片（任何步驟） | `.agents/skills/make-video/SKILL.md`，它再指到各步驟的 skill |
| 做衍生 Short | `.agents/skills/make-short/SKILL.md` |
| 題目沒把握，先用 Short 探測 | `select-topic`「先用 Short 探測」、`make-short` 第 6 節、`state/short-probes.md` |
| 寫長片開場 | `write-script`「前 30 秒」 |
| 用 3D（Blender、`ThreeDScene`） | `.agents/skills/animate/references/3d.md` |
| 成效追蹤、回顧、修改規則 | `.agents/skills/retrospective/SKILL.md`、`state/experiments.md` |
| 公開 36～72 小時的包裝急診 | `retrospective` 第 1.2 節、`lib/analytics.py --triage-48h` |
| Short 置頂留言 | `make-short` 第 4 節、`lib/short_upload.py --comment` |
| 批次修已公開影片的說明欄（先得到使用者同意） | `lib/fix_descriptions.py` 開頭說明 |
| 重包裝已公開影片的標題與縮圖（先得到使用者同意） | `lib/repackage.py` 開頭說明 |
| 驗觀眾聽不聽得懂（分鏡審） | `write-script` 的「TeachQuiz 理解度閘門」、`lib/checks/teachquiz.py` |
| 做縮圖、混競品盲測 | `publish-prep` 第 2 節、`lib/checks/thumb_grid.py` |
| 查題目有沒有人搜（選題必做） | `select-topic` 的「需求四題」、`lib/demand.py` |
| 頻道識別、參考哪支舊片 | `docs/quality-benchmarks.md` |
| 卡的格式與錨點寫法 | `rules/card-format.md`、`rules/from-social-media/anchor-writing-rules.md` |
| 片長字數、固定句、發音 | `rules/speech-rate.md`、`rules/fixed-lines.md`、`rules/pronunciation.md` |
| 外部規則現況（每季重查） | `rules/external-rules.md` |
| 環境、worktree、清理中繼檔 | `docs/setup.md` |
| 聲音重建、YouTube 帳號設定 | `docs/voice-recording.md`、`docs/youtube-upload.md` |

`pre-plan/` 是存檔，不讀也不改。文件互相衝突時：本檔的硬性限制 > skill > `docs/`、`rules/`。

## 目錄

```
.agents/skills/   make-video（總流程）＋每步一份 skill、make-short、retrospective
.agents/agents/   子代理規格：fact-checker、visual-checker、ux-reviewer、quiz-maker／quiz-taker／quiz-grader（TeachQuiz）
.agents/hooks/    protect_wiki.py（擋寫入 concept-wiki；Antigravity 由 .agents/hooks.json、Claude Code 由 .claude/settings.json 掛上。
                  只擋編輯工具與常見 Shell 寫法，不是沙箱；從工作區根目錄開的 Claude Code session 不會載入，要自己守）
concept-wiki/     submodule，唯讀
config/           style.json、voice.json（TTS 模型、參考錄音與參數）、zh-cn-terms.yaml
rules/ docs/      見上表
lib/              kit.py（Manim 工具箱）、state、tts（VoxCPM2）、timeline、render、mix、package、upload、short_upload、analytics、demand（選題需求）、fix_descriptions／repackage（已公開影片）、cleanup…；
                  checks/（claims、fonts、humanizer、sheet、seams、frames、filmstrip、stt、fingerprint、uxpack、board、thumb_grid、teachquiz）；test_*.py
assets/           fonts/（OFL）、brand/、music-library.yaml、sfx-library.yaml；music/、sfx/*.wav、voice/ 不進 git
videos/<id>/      文字產物（進 git）；ID 格式 v<三位數>-<主題 slug>；探測 Short 是 p<三位數>-<slug>
out/<id>/         音檔、渲染、成片（不進 git）
state/            inventory、performance、experiments、short-probes、ops/（線上批次改動的備份）
```

## 改這個 repo 的規則

- 測試：`uv run python -m pytest`。PR 若修改 skill、腳本或交接檔，影響到本檔就同 PR 更新本檔。
- 因成效分析而改的規則，同 PR 在 `state/experiments.md` 登記實驗編號與驗收門檻。
- 新細節寫進對應的 skill 或 `docs/`，不寫進本檔。寫法見 `retrospective` 第 3 節。
