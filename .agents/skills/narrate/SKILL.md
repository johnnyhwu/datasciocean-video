---
name: narrate
description: 影片第 5 步「旁白」：用 Gemini TTS 逐句合成唸法稿、修剪、量時長、回聽檢查，建立以實際音檔為準的時間軸。
---

# 第 5 步：旁白

## 合成前

0. **Humanizer 閘門再跑一次**：`uv run python lib/checks/humanizer.py <id>` 要沒有 must（查核期間改過句子最容易把口語過渡詞改掉；見 `write-script`「Humanizer 朗讀去 AI 味閘門」）。
1. **Gemini TTS 已獲使用者長期授權（2026-12-02）**：直接合成，不必停等報價（10 分鐘影片約 US$0.14，2027-01-01 起約加倍）。交付時回報 `uv run python lib/gemini.py cost <id>` 的實際花費。
2. 確認 `config/voice.json` 的 `narrator` 是定案的聲音。
   - 定案（2026-11-10）：使用者本人的複製聲音 `voice_671rii51x0an`，盲聽勝過 Zubenelgenubi。最後一次使用後保留 1 年，過期就用 `lib/voice_create.py` 重建（錄音稿在 `docs/voice-recording.md`）。
   - 同意錄音只能念一種語言的聲明；中英都念會被拒。
3. 一律直連 Gemini，金鑰是 `.env` 的 `GEMINI_API_KEY`。走 REST，因為 `google-genai` SDK 的語音端點會回 404。模型寫在 `config/voice.json`。
   - **不要讀出或印出 `.env`，連遮罩過的也不行**（遮罩指令曾經因格式不同把金鑰印了出來）。只用程式確認變數有沒有值。也不要向使用者要金鑰。

## 合成

```bash
uv run python lib/tts_gemini.py <id>               # 逐句合成，有快取（內容沒變就不重做）
uv run python lib/tts_gemini.py <id> --only a3,b7 --force   # 只重骰某幾句
uv run python lib/timeline.py <id>                 # 以實測時長建立時間軸與字幕
```

- **語氣**寫在每句的 `style`，多數句子留空。黑名單與白名單見 `write-script`「旁白語氣」；語氣提示要短，長提示容易失敗。
- **停頓**靠標點與 `hold`，不靠 `style`：長短照 `write-script` 的 `hold` 欄位說明。
- seed 無效，重跑就是重骰。已經滿意的版本靠快取鎖定，不要隨便 `--force`。
- 碰到每日上限，程式會存檔停下，重置後跑同一個指令就會接續；長片句數常超過低階方案的每日次數，先預留兩天。回 429「monthly spending cap」是專案的月花費上限，要請使用者調高（v013）。同一句連續失敗 3 次就停下來回報。

## 回聽檢查（語音辨識）

```bash
uv run python lib/checks/stt.py <id>               # 每句轉回文字比對；--only 只重查重骰過的句子
```

- 語音辨識在本機離線跑，模型與選型原因見 `lib/checks/stt.py` 開頭（`--model whisper` 可換）。熱詞自動取稿子裡的英文專有名詞，不放整句（否則念錯也聽不出來）。
- 語速和這支影片自己的中位數比（0.6～1.6 倍）；另抓句中超過 1 秒的停頓。
- 標記：相似度 < 0.90、語速離群、句中長停頓、轉錄比稿子長 15% 以上（幽靈音）、語氣提示被念出來。
- 唸法稿漏寫是真的會出錯的：v001 f13 沒有 `say`，TTS 把「1 ÷ (k + 名次)」連括號一起念出來。畫面字有符號或數字的句子一定要寫 `say`。
- 字錯率只是篩選器。同音字（argmax 被聽成「阿瑪」、DataSci 被聽成 DataSide）不算錯，逐條看過再放行。
- 唸錯的句子：改寫唸法稿，記進 `rules/pronunciation.md`，然後重骰。

## 片長與節奏檢查

`timeline.py` 會印出總長與每句時長。除了確認總長落在 3～18 分鐘內（目標 12～16 分鐘，低於 12 分 `timeline.py` 會提醒），也要掃一眼每句時長分布：如果大量句子只有 1.5～2.5 秒且句句都配長 `hold`，聽起來容易碎裂、像 AI 電報體；趁還沒做動畫前回去把口語銜接補飽滿或調短句內 `hold`，改過的句子記得重新查核。

## 完成

`state.py set <id> 動畫`，載入 `animate`。

**之後又重新合成任何一句**（動畫已經做好）：時間軸會變，照 `animate` 的「時間軸變了就全部重來」做。

告訴使用者哪些句子沒經過人耳確認。**Agent 聽不到聲音，不要假裝確認過。**
