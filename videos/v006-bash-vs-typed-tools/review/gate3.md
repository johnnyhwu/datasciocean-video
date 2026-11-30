# 關卡 3 成片審查包：`v006-bash-vs-typed-tools`

## 1. 成片與開啟指令

- **無音樂成片（依 2026-11-27 起停用原品牌音樂規則，交片與上傳皆採無音樂版）**：
  - `out/v006-bash-vs-typed-tools/deliver/v006-bash-vs-typed-tools-nomusic.mp4`
  - **QuickTime 開啟指令**：
    ```bash
    open -a "QuickTime Player" out/v006-bash-vs-typed-tools/deliver/v006-bash-vs-typed-tools-nomusic.mp4
    ```
  - 請用 **手機或 QuickTime** 看完整支影片（全長 **8 分 52 秒／531.8 秒、15,955 格**，含最後 20 秒頻道片尾動畫與繁簡雙軌軟字幕）。
- **縮圖候選（3 張專用構圖，供關卡 4／YouTube Studio A/B 測試）**：
  - `videos/v006-bash-vs-typed-tools/thumbs/A.png`（兩位成片審查員一致首推）
  - `videos/v006-bash-vs-typed-tools/thumbs/B.png`
  - `videos/v006-bash-vs-typed-tools/thumbs/C.png`

---

## 2. 程式檢查總表（全數通過）

| 檢查項目 | 結果 |
|---|---|
| 字幕與時間軸（`timeline.py`） | 531.8s（8.9 分）、15,955 格、問題：無 |
| 字型與簡體字（`fonts.py`） | 缺字：無、疑似簡體字：無 |
| 事實查核（`claims.py`） | `problems: []`、`prerequisite_ratio: 0.0` |
| 版面檢查（`layout-sc01..sc09.txt`） | 全 9 場 `OK` |
| 1080p 接縫檢查（`seams.py -q h`） | 8 處接縫像素最大差 0.2～0.6 ✓；空檔 1.00～1.10s 全部 ✓ |
| 1080p 逐格檢查（`frames.py`） | 明顯跳出 0、空畫面 0 |
| 響度與封裝（`deliver/checks.json`） | −14.1 LUFS ✓、−1.3 dBTP ✓、48 kHz ✓、影音差 0.07s ✓、格數 15,955 ✓、C2PA 殘留：無 ✓ |
| 結構指紋（`fingerprint.py`） | 與最近 5 支最高相似度 **0.08**（門檻 0.6）✓ |
| Gemini TTS 實際花費（`gemini.py cost`） | 88 次呼叫，**US$0.109**（約 NT$3.5） |

---

## 3. 觀眾體驗自審結果（詳見 `review/selfreview.md`）

- **分鏡審**：第 1 輪（story 3/4, visual 2/2）→ 全面改用物理道具與比例圖形 → 第 2 輪（story **4/4**, visual **3/3**），全數 `must` 修完。
- **成片審**：
  - 第 1 輪（Reviewer E / F）：click **3/3**、story **4/4**、visual **2/2**（抓出 `sc08` 底色蓋字、`sc04` 27 秒中央空白、`sc02` 黃框壓字、縮圖 A/C 文案等 6 項 `must`）。
  - 第 2 輪（Reviewer G / H）：click **4/4**、story **4/4**、visual **4/4**，兩位皆表示**不會中途離開**，縮圖一致排名 **A > C > B**；最後 1 項標題文字小修（「為什麼差了 4 倍？」）與 `sc07` 百分點單位統一亦已修完重渲。

---

## 4. 被程式標記與需要使用者確認的項目

### 4a. `claims.py` 的 `flagged_for_gate3`（3 項皆為無害提示，請確認放行）
1. `s1（framing）` 含「更」：「那在 Bash 上再加回 typed tools，或自造腳本，會更強嗎？」（此為問句引導，非斷言）
2. `d1（framing）` 含「60」：「看到這，想把公司的 60 個工具全刪掉換 Bash 嗎？先等等。」（呼應前文 60 工具的反轉問句）
3. 畫面 `3. 合規 PTC・隔離 Bash` 的數字「3」為回顧編號。

### 4b. 舉例與示意
- **暖身例子（sc03–sc04）**：GitLab 500 個 open issue 找 20 個含 bug 標題、每筆 200 token、起始 5,000 token 跑 9 輪（945,000 vs 48,600，19 倍）皆出自 `intermediate-results-out-of-context [c4][c5][c6]`，旁白已明講「我們來舉個例子」「假設」。
- **重畫論文圖**：無（本集全為依觀念卡主張重製之機制視覺化）。
- **前置知識比例**：`0.0%`（上限 1/3）。

### 4c. 沒有經過人眼（動態）或人耳確認的部分
Agent 看得到靜態縮圖、聽不到聲音，以下請您在看片時特別確認：
1. **旁白人耳確認**：`stt.py` 75/88 句無標記（平均 sim = 0.965），其餘 13 句被標記皆為中英文同音字（無明顯唸錯），建議特別聽一下：
   - `i4c`（01:26，語速 7.3 字／秒略快）、`i7`、`i7b`（`TheAgentCompany`、`shell`）、`w4b`（`curl / jq / grep / bug`）、`w5b`、`w6`、`b5b`、`b7`、`s4`、`p1`、`p4b`、`d4b`、`g4b`。
2. **音效**：全片共 52 個音效（`ding`/`pop`/`thud` 為 CC0 錄音檔，`chime`/`whoosh` 為合成音），RMS 音量比旁白低約 37 dB，未經人耳確認聽感。
3. **品牌音樂**：依 2026-11-27 規則停用原 Pixabay 曲子，本版為無音樂版。

### 4d. 與規劃的不同之處
- **片長**：規劃預估 8.2 分，實測旁白含 20 秒片尾為 **8.9 分（531.8 秒）**，仍在 3～15 分鐘規範內。
- **腳本微調**：依分鏡審意見將 `i2c` 移至五種介面介紹後（`i4c`），補上 `i5c` 明確交代「2 考場 × 2 模型 ＝ 4 組」，並將全片 `pp` 統一為口語「百分點」。
