# 改進實驗與驗收追蹤

依成效分析改了 skill 或規則，就在這裡登記成一個實驗，讓之後跑 `retrospective` 時知道要驗收什麼、拿什麼比、什麼時候判。讀寫規則見 `retrospective` skill 第 1.5 節；成效原始數字仍記在 `state/performance.md`，這裡只寫基準線、門檻與判讀。

- **實驗編號** `E<數字>`，依序遞增、不重用；回退或結案的實驗移到「已結案」，不刪除。
- **狀態**：`進行中`（已落地、等數據）→ `判讀中`（第一次驗收過、樣本不足續觀察）→ `已固化`（有效、保留在 skill）／`已回退`（無效、skill 已改回）。
- **判讀**只能用 `有效`／`無效`／`樣本不足` 三種；**下一步**只能用 `保留固化`／`回退`／`續觀察` 三種。
- 點閱率門檻只用自己頻道的中位數當基準，不引用別的頻道（`retrospective` 第 1 節第 4 點）。不到 10 支前，單支影片的結果只能判 `樣本不足` 或方向性線索；要判 `有效`／`無效`，至少要 2 支套用影片都過驗收日。

## 進行中實驗

| 編號 | 改了什麼（來源 PR） | 改在哪 | 基準線 | 套用影片 | 成功門檻 | 觀察指標與資料來源 | 驗收日 | 狀態 |
|---|---|---|---|---|---|---|---|---|
| E1 | **鉤子公式＋0–3 秒結果先行**（PR #20）：標題用「具體工具詞＋反直覺雙數字」，長片與 Short 的 0–3 秒先丟結果 | `plan-video` 第 5 節、`publish-prep`、`make-short` | 長片點閱率中位數 **1.7%**（v001–v010，`performance.md` 2026-12-24）；Short 28 天觀看 v008 = 192、v009 = 11、v010 = 68；高標 v006 Short = 1,249 | `v011-harness-tax`（長片 2026-12-25、Short 2026-12-26 公開）、`v012-harness-design`（長片 2026-12-29、Short 2026-12-30 公開） | ①長片點閱率 **≥ 2.6%–3.0%**（2.6% 為 v006 水準，3.0% 為理想）；②Short 觀看明顯高於 v008–v010（> 192）並逼近 v006（約 1,249） | 長片：曝光、點閱率、BROWSE／SUGGESTED 佔比（`--overview` reach、`<id> d7`／`d28`）；Short：觀看、看完比例（`--overview` 的 `<id> (short)`） | v011 d7 **2027-01-01**、d28 **2027-01-22**；v012 d7 **2027-01-05**、d28 **2027-01-26**，v012 d7 後兩支合併初判 | 進行中 |
| E2 | **專有名詞在地化與發音修正**（PR #22）：社群慣用英文詞保留原文（「外殼」改講 `Harness`），首次出現白話交代；`Pi → 派` 寫入發音表 | `write-script`、`rules/pronunciation.md`、`AGENTS.md` 術語列 | 前 30 秒流失：v001 −53 個百分點、v006 −30 個百分點（僅這兩支有留存曲線）；術語相關留言：尚無紀錄（視為 0） | `v011-harness-tax`、`v012-harness-design` | ①前 30 秒流失小於 v001／v006（< 30 個百分點）；②沒有「聽不懂術語／唸錯」的留言 | d7／d28 的留存曲線前 30 秒（`<id> d7`；觀看太少時沒有曲線，記為樣本不足）；Studio 留言（請使用者轉述或 Agent 讀取） | 同 E1：v011 d7 2027-01-01、d28 2027-01-22；v012 d7 2027-01-05、d28 2027-01-26，之後合併判 | 進行中 |
| E3 | **Related Video 綁定與漏綁檢查**（PR #20 加警告、2026-12-24 起落地）：Studio 把 Short「相關影片」綁到長片，`analytics.py` 印漏綁警告 | `publish-prep` 第 6.6 節、`lib/analytics.py`、本 skill 第 1 節 | v008–v010 補綁前，長片 `SHORTS_CONTENT_LINKS` = 0；全頻道只有 v006 有 7 次（約為其 Short 觀看的 0.6%） | v008–v010（2026-12-21 補綁）、v011（12-25／12-26 排程公開後綁）、之後每一支 | 長片 `SHORTS_CONTENT_LINKS > 0`，且之後每次 `--overview` 都穩定 > 0 | `--overview` 每支長片的 Short 連結流量、漏綁警告；d7／d28 是固定區間，補綁後看下一次 `--overview` | 下一次 `--overview`（v008–v010 補綁驗證）；v011 d7 2027-01-01 | 進行中 |
| E4 | **v3 講稿去 AI 味＋路線 A 動畫升級**（使用者 2026-12-26 拍板決定 2、決定 3；PR 見本列 git 紀錄）：①長片目標 12～16 分鐘（上限 18 分／約 3,600 單位）；②兩階段寫稿（`prose.md` 工程師咖啡廳口語散文 → TTS 句段）；③核心章四拍解釋法（誤解 → 比喻 → 本質 → 驗證，禁止連續兩句報表唸數字，保留口語過渡與 Open Loops）；④Humanizer 閘門（`lib/checks/humanizer.py`）；⑤預設視覺改 v3 連續空間運鏡 × 物理隱喻 × 極簡字數（Bento 文字卡不當主舞臺、同時畫面字詞 ≤ 6、`MovingCameraScene`／`ThreeDScene`、語意色碼）；⑥選用 Blender MCP 混合管線（3D 縮圖＋每片 2～3 段約 10 秒高光鏡頭，無 Blender 降級 `ThreeDScene`） | `write-script`、`narrate`、`plan-video`、`animate`、`publish-prep`、`make-short`、`select-topic`、`rules/speech-rate.md`、`docs/quality-benchmarks.md`、`lib/checks/humanizer.py`、`lib/render.py`、`lib/timeline.py`、`AGENTS.md` | **v001–v012（v2 敘事＋Bento，對照組）**：平均看完中位數 **17.1%**（v001–v010 有數據的 9 支，`performance.md` 2026-12-24）；平均觀看秒數已知 v001 81、v002 209、v007 92、v008 16 秒（中位數約 87 秒，首次判讀時用 `performance.json` 補齊 v001–v012）；前 30 秒流失 v001 −53、v006 −30 個百分點；使用者回饋紀錄：v006「有點 AI 感」、v004「像清單／太擠」 | **首支實驗組 `v013-active-saddler`**（長片 2027-01-01、Short 2027-01-02 公開；之後每一支；v011–v012 不套用） | ①平均觀看秒數中位數 **≥ 基準 1.5 倍**（片長變長後觀眾真的多看）；②平均看完比例 **不低於 17.1%**（變長沒有稀釋留存）；③前 30 秒流失 **< 30 個百分點**；④過程指標：關卡 3 使用者沒有「AI 感」「像投影片／字太多」回饋，成片審 `ux-reviewer` 故事、畫面兩項 **≥ 4** | d7／d28 平均觀看秒數、平均看完、留存曲線前 30 秒（`<id> d7`／`d28`、`--overview`）；`review/selfreview.md` 分數；`design.md` 使用者回饋；`out/<id>/humanizer.txt` | v013 d7 **2027-01-08**、d28 **2027-01-29**；v014 d7 後兩支合併初判 | 進行中 |
| E5 | **舊片死連結修復＋新片入口**（YT-P0-1，2026-12-27，使用者同意）：16 支舊公開影片（15 支 Python 課程＋1 支 LINE Bot）說明欄的 `datasciocean.tech` 死連結改成 `datasciocean.com` 對應文章（附 UTM），首行加推薦影片 v004；只改說明欄 | 線上說明欄；`lib/fix_descriptions.py`；明細見下方「E5 改動明細」 | 改前 28 天（2026-11-27～12-24）16 支合計觀看 **1,981**（前一個 28 天 2,160）；UTM `youtube/description` 28 天 **18** 次，其中 `legacy-*` **0** 次；v004 28 天觀看 **1**、來自舊片 **0** | 16 支舊片（非新片，不列入下方對照表） | ①死連結 **0** 支（改完當天已達成）；②28 天 `legacy-*` UTM 點擊 **> 0**；③舊片導向 v004 的觀看 **≥ 20** | ② `utm-summary?days=28` 的 `by_campaign`（`legacy-*`）；③ v004 流量來源 `RELATED_VIDEO` 的來源影片明細（YouTube 把說明欄連結算在這一類）；護欄：16 支合計觀看與搜尋流量 | **2027-01-24**（UTM 即時可判；YouTube 觀看延遲約 3 天，完整 28 天 12-28～01-24 要到 2027-01-27 補齊） | 進行中 |

## 影片套用對照表

每支影片套用了哪些實驗；`—` 是基準（對照組）。新影片定版排程時補一列（`make-video` 第 7 節）。

| 影片 | 長片公開 | E1 | E2 | E3 | E4 | 備註 |
|---|---|---|---|---|---|---|
| v001-rrf-rank-fusion | 2026-11-16 | — | — | — | — | 無 Short |
| v002-cer-confidence-voting | 2026-11-22 | — | — | — | — | |
| v003-prompt-repetition | 2026-11-27 | — | — | — | — | |
| v004-claude-code-loop | 2026-11-28 | — | — | — | — | |
| v005-llm-verifier | 2026-12-01 | — | — | — | — | |
| v006-bash-vs-typed-tools | 2026-12-04 | — | — | — | — | Short 1,249 次、7 次 Short 連結（E1 Short 高標、E3 唯一正例） |
| v007-videojev-candidate-scoring | 2026-12-07 | — | — | — | — | |
| v008-context-keep-offload-compress-delete | 2026-12-10 | — | — | ✓（12-21 補綁） | — | E1 Short 基準 192 |
| v009-coding-agents-spend-your-money | 2026-12-15 | — | — | ✓（12-21 補綁） | — | E1 Short 基準 11 |
| v010-always-on-agent-sleeps | 2026-12-20 | — | — | ✓（12-21 補綁） | — | E1 Short 基準 68 |
| v011-harness-tax | 2026-12-25 | ✓ | ✓ | 待綁（Short 12-26 公開後） | — | 第一支實驗組 |
| v012-harness-design | 2026-12-29 | ✓ | ✓ | 待綁（長片 12-29 公開後） | — | E1／E2 第二支實驗組；Short 12-30 公開；d7 2027-01-05；E4 最後一支基準 |
| v013-active-saddler | 2027-01-01 | ✓ | ✓ | 待綁（長片 2027-01-01 公開後） | ✓ | **E4 首支實驗組**；Short 2027-01-02 公開；d7 2027-01-08、d28 2027-01-29；13:04、全片 Blender 3D；同時套用 E1–E3，判讀 E4 以片長、留存類指標為主，點閱率歸 E1。過程指標：成片審第 2 輪點擊 4、故事 4、畫面 3（畫面未達 ≥ 4） |

## E4 範圍調整（2026-12-28，使用者定調）

第 ⑥ 項「每片 2～3 段 3D 高光鏡頭」取消，改成**預設 2D、按需 3D**，整部沒有 3D 也可以；第 ⑤ 項其餘不變。原因是使用者的製作判斷（抽象觀念用 2D 更直覺、渲染快、成本低），不是成效數據。判讀時注意：v013 是全片 3D，v014 起多半是 2D，**兩者的留存差異不能只歸因於 v3 講稿**；在對照表備註欄寫明每支用了 2D 還是 3D。

## E5 改動明細（2026-12-27）

- **檔案**（`state/ops/2026-12-27-yt-p0-1-dead-links/`）：`before.json` 改前完整標題／說明／標籤、28 天觀看與流量來源、UTM 原始回應；`changes.json` 每支改前改後全文與更新時間；`plan.json` 替換規則。還原：`uv run python lib/fix_descriptions.py state/ops/2026-12-27-yt-p0-1-dead-links --restore --confirm`。
- **每支共同改動**：首行加「【推薦影片】AI 怎麼自己讀程式、改程式、修 bug？動畫拆解 Claude Code：https://youtu.be/h4YlnTnbUuI」；死連結換成下表文章，前面的標示文字跟著改成符合實際內容。標題、標籤、縮圖、隱私沒動（逐支回讀比對）。
- **為什麼不連首頁**：首頁沒有點擊統計（沒有 `data-metrics-slug`），UTM 不會被記錄，會得到假的 0。
- **兩個沒有對應文章的例外**：第十課（HackerRank）連到 Python 教學第一篇；LINE Bot 的 `/line-bot-urexcellent/` 在新站不存在，改連 LINE Bot 建立教學。
- **判讀注意**：①改前 `legacy-*` 必然是 0（舊網域失效、也沒有 UTM），所以只能看「有沒有、有多少」，不能算成長倍數；②連結修復與首行入口同時上線，② 歸連結、③ 歸入口，觀看總數的變化分不出是哪一個造成；③改前兩個 28 天已從 2,160 降到 1,981（−8%），改後小幅下降不能直接算成負面影響；④`by_campaign` 只回傳前 50 名，超過時要直接查 D1。

| 影片 ID | 影片 | 28 天觀看（11-27～12-24） | 前 28 天觀看 | 新連結（`datasciocean.com`） | `utm_campaign` |
|---|---|---|---|---|---|
| `eJCXFIoOwdw` | Python 第一課：Google Colaboratory 介紹 | 1,271 | 1,363 | `/python-tutorial/google-colaboratory/` | `legacy-python-l01` |
| `VFHxKl2G2sM` | Python 第二課：Python 中的加減乘除 | 183 | 209 | `/python-tutorial/python-expression/` | `legacy-python-l02` |
| `HTOAi-jne3s` | Python 第三課：Python 中的變數與資料類型 | 100 | 96 | `/python-tutorial/python-variable-data-type/` | `legacy-python-l03` |
| `w_CjIY2uR1Q` | Python 第四課：第一個 Python 程式 | 39 | 109 | `/python-tutorial/first-python-program/` | `legacy-python-l04` |
| `-VH4hu_pIoA` | Python 第五課：Python 中的 Boolean Operator | 40 | 66 | `/python-tutorial/python-boolean-operator/` | `legacy-python-l05` |
| `jiwEsJ0CdfA` | Python 第六課：Python 中的 IF, ELSE IF, ELSE | 36 | 41 | `/python-tutorial/python-if-elif-else/` | `legacy-python-l06` |
| `5sIwU7NlJZA` | Python 第七課：Python 中的迴圈 (Loop) 觀念-1 | 41 | 34 | `/python-tutorial/python-loop/` | `legacy-python-l07` |
| `sy7jplrAnyc` | Python 第八課：Python 中的迴圈 (Loop) 觀念-2 | 34 | 24 | `/python-tutorial/python-loop/` | `legacy-python-l08` |
| `k4y9EpZ0m5s` | Python 第九課：Python 中的函式 (Function) 觀念-1 | 24 | 32 | `/python-tutorial/python-function/` | `legacy-python-l09` |
| `9ND6-oFY7zA` | Python 第十課：Hackerrank 平台介紹 X Python 基礎觀念複習 | 48 | 56 | `/python-tutorial/google-colaboratory/` | `legacy-python-l10` |
| `pIHGZTxtpVk` | Python 第十一課：Python 中的函式 (Function) 觀念-2 | 20 | 23 | `/python-tutorial/python-function-2/` | `legacy-python-l11` |
| `mxnNAEBXT4U` | Python 第十二課：Python 中的函式 (Function) 觀念-3 | 16 | 15 | `/python-tutorial/python-function-3/` | `legacy-python-l12` |
| `Dgh1dhsUBZw` | Python 第十三課：Python 程式中的 Error 與 Exception | 15 | 9 | `/python-tutorial/python-exception/` | `legacy-python-l13` |
| `3hjVnq1qFjU` | Python 第十四課：Python Module 觀念解析 | 8 | 8 | `/python-tutorial/python-module/` | `legacy-python-l14` |
| `K5-6t1pHRwk` | Python 第十五課：Python 中 Package 觀念介紹 | 105 | 73 | `/python-tutorial/python-package-and-module/` | `legacy-python-l15` |
| `Vv3bWFj81cU` | LINE Bot Service : URExcellent | 1 | 2 | `/other/create-line-bot/` | `legacy-line-bot-urexcellent` |
| **合計** | 16 支 | **1,981** | **2,160** | | |

## 實驗判讀紀錄（Readout Log）

每次跑 `retrospective` 的成效追蹤，只要有實驗到驗收日或樣本有增加，就在最上面加一列（新的在上面）。沒有新數據就不加列。

| 日期 | 實驗 | 依據（快照／檔案） | 基準線 → 最新實測 | 判讀 | 下一步 | 狀態變化 |
|---|---|---|---|---|---|---|
| 2026-12-27 | E5 | `state/ops/2026-12-27-yt-p0-1-dead-links/before.json` | 建立基準：16 支舊片 28 天觀看 1,981；`legacy-*` UTM 0；v004 來自舊片的觀看 0。改完死連結 16 → 0 支 | 樣本不足 | 續觀察 | 登記為進行中 |
| 2026-12-26 | E4 | `state/performance.md` 2026-12-24 | 建立基準：平均看完中位數 17.1%（v001–v010 有數據 9 支）；平均觀看秒數已知 4 支中位數約 87 秒；前 30 秒流失 v001 −53、v006 −30 | 樣本不足 | 續觀察 | 登記為進行中（v013 起套用） |
| 2026-12-24 | E1, E2, E3 | `state/performance.md` 2026-12-24 | 建立基準：長片點閱率中位數 1.7%；Short v008 192、v009 11、v010 68；`SHORTS_CONTENT_LINKS` v008–v010 = 0、v006 = 7 | 樣本不足 | 續觀察 | 登記為進行中 |

## 已結案

（尚無）
