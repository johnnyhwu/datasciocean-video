# 關卡 3 成片審查包：`v006-bash-vs-typed-tools`（v2 Dark Terminal Bento 破框重做版）

## 1. 成片與開啟指令

- **無音樂成片（依 2026-11-27 起停用原品牌音樂規則，交片與上傳皆採無音樂版）**：
  - `out/v006-bash-vs-typed-tools/deliver/v006-bash-vs-typed-tools-nomusic.mp4`
  - **QuickTime 開啟指令**：
    ```bash
    open -a "QuickTime Player" out/v006-bash-vs-typed-tools/deliver/v006-bash-vs-typed-tools-nomusic.mp4
    ```
  - 全長 **7 分 22 秒／441.7 秒、13,250 格、6 章**（含最後 20 秒頻道片尾動畫與繁簡雙軌軟字幕）。
- **新版極簡高對比縮圖候選（Dark Terminal Bento 風格）**：
  - `videos/v006-bash-vs-typed-tools/thumbs/A.png`（首推：`60 工具 VS 1 個黑框`，`44.9% $1.20/題` vs `69.4% $0.37/題`，手機 2 秒可讀）
  - `videos/v006-bash-vs-typed-tools/thumbs/C.png`（實測數據槓桿：`只換介面，省 72% Token`，`945k` vs `264k`）
  - `videos/v006-bash-vs-typed-tools/thumbs/B.png`（作弊插曲警示卡）

---

## 2. 這次打破了哪些舊限制（對標 `post-agy`）

1. **打破「一張 6 站大圖 + 鏡頭平移」舊模板**：改採 6 個高對比 **Dark Terminal Editorial × Bento** 獨立舞臺（`#090D16` 深炭黑格線底 + 霓虹綠／珊瑚紅／電光藍／琥珀金 + macOS 終端機視窗），開場即亮低調 Bento 骨架，講到該區塊再點亮。
2. **打破「9 場 88 句塞滿所有次要數據」**：精簡為 **6 章、61 短句**（每句 ≤ 2 行 × 18 字），砍掉 3 場次要統計雜訊，拉大 `hold` 留白（0.35～0.70 秒），讓每個概念演完、停頓、真正消化再進下一章。
3. **打破防禦性括號句與學術腔**：改為直接跟工程師對話的俐落節奏，但嚴守 100% 事實忠實（核心數字、開發期作弊插曲、3 個冷靜濾鏡與實戰選型指南完整呈現）。

---

## 3. 程式檢查總表

| 檢查項目 | 結果 |
|---|---|
| 字幕與時間軸（`timeline.py`） | 441.7s（7.4 分）、13,250 格、6 場、問題：無 ✓ |
| 字型與簡體字（`fonts.py`） | 缺字：無、疑似簡體字：無 ✓ |
| 事實查核（`claims.py`） | `problems: []`、`prerequisite_ratio: 0.0` ✓（61 句 + 56 條 screen 全 `pass`） |
| 1080p 版面檢查（`layout-sc01..sc06.txt`） | 全 6 場 `OK` ✓ |
| 1080p 接縫空檔（`seams.py -q h`） | 5 處接縫空檔 1.30～1.50s 全部 ✓（獨立章節切場故像素差為預期） |
| 1080p 逐格空畫面（`frames.py`） | 空畫面 0 ✓ |
| 響度與封裝（`deliver/checks.json`） | −14.1 LUFS ✓、−1.3 dBTP ✓、48 kHz ✓、影音差 0.03s ✓、格數 13,250 ✓、C2PA 殘留：無 ✓ |
| Gemini TTS 實際花費（`gemini.py cost`） | v2 增量 62 次 **US$0.091**；本片 v1+v2 累計 150 次 **US$0.200**（約 NT$6.4） |

---

## 4. 觀眾體驗自審結果（詳見 `review/selfreview.md`）

- 派出 2 位全新 `ux-reviewer`（Reviewer I / J）獨立審查 1080p 成片包：
  - 評分：click **3/3**、story **3/3**、visual **1/2**（`visual` 扣分主因是審查員依舊規要求改回「一張 6 站大圖 + 鏡頭平移」而非 Bento 卡片；此項為使用者刻意指定的破框風格，故保留）。
  - 審查員抓出的 **6 項具體硬傷已全數修完並重渲 1080p 與重新打包**：
    1. `sc03/m11`、`m7`、`sc06/g5` 轉場疊字 → 改用 `Succession(FadeOut, FadeIn)` 徹底消除。
    2. `sc03/m8b` 提前 20 秒暴雷 `400 token` → 延至 `m10b` 才亮出；`curl → jq → grep` 補上串接箭頭與白話小標（抓資料／拆欄位／篩關鍵字）。
    3. `sc06/g5` 旁白「十秒」與畫面「30 秒複習」矛盾 → 膠囊改為「`06・重點複習`」。
    4. `sc06/g2` 補上 PTC 中文全名「`選 PTC（程式化工具呼叫）`」。
    5. `sc03/m14` 微調 `19×` 與 `48,600` 間距。
    6. 重做縮圖 A（極簡 `60 工具 VS 1 個黑框`）與縮圖 C（改用實測 `945k → 264k` 與 `−72%`，補清雙方標籤）。

---

## 5. 需要使用者確認的項目

1. **沒有經過人耳確認的部分**：
   - `stt.py` 平均相似度 `0.965`，v2 61 句中有 7 句因中英文同音字被標記，建議看片時順耳聽一下：`e8`（「四組」）、`m2`（「shell」）、`m12`（「起始」）、`c3`（含英文 `TheAgentCompany` 語速略快）、`f6b`（「萬靈丹」）、`f8`（「稽核紀錄」）、`g2b`（「批次」「程式」）。
   - 全片共 44 個音效（`ding`/`pop`/`thud` 為 CC0 錄音檔，`chime`/`whoosh` 為合成音），未經人耳確認聽感。
2. **`claims.py` 的 `flagged_for_gate3`**：皆為章節編號（`01`～`05`）、問句引導（`m1`、`g5`）與 `source_quotes` 內的 `220 / 596`，查核員已全數核准。
3. **縮圖選擇**：首推新版 [thumbs/A.png](../thumbs/A.png)（對撞高反差）或 [thumbs/C.png](../thumbs/C.png)（實測 −72% 柱狀圖）。
