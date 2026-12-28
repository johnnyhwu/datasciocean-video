---
name: narrate
description: 影片第 5 步「旁白」：用本機 VoxCPM2 逐句合成唸法稿（每句抽 3 次自動挑軌）、修剪、量時長、回聽檢查，建立以實際音檔為準的時間軸。
---

# 第 5 步：旁白

## 合成前

0. **Humanizer 閘門再跑一次**：`uv run python lib/checks/humanizer.py <id>` 要沒有 must（查核期間改過句子最容易把口語過渡詞改掉；見 `write-script`「Humanizer 朗讀去 AI 味閘門」）。
1. 旁白在本機跑 `mlx-community/VoxCPM2-bf16`（Apache-2.0，免費、無次數上限），複製使用者本人的聲音。參數都在 `config/voice.json`，長片與 Short 共用。
2. 確認 `assets/voice/reference1.wav` 在（使用者的錄音，**不進 git**；worktree 從主 clone 連結，見 `docs/setup.md`）。換錄音時 `ref_text` 要一起改成逐字相同，見 `docs/voice-recording.md`。
3. **同一台機器一次只跑一個 TTS**，也不要和 podcast 的 TTS 或 Blender 渲染同時跑：一份約佔 10 GB，兩份會擠爆 24 GB 記憶體，慢上數倍。先用 `pgrep -fl tts` 看有沒有別人在跑。

## 合成

```bash
uv run python lib/tts.py <id>                      # 每句抽 3 次自動挑最好的；有快取，中斷後同一個指令接續
uv run python lib/tts.py <id> --only a3,b7 --force # 只重骰某幾句
uv run python lib/tts.py <id> --candidates 1 --steps 10   # 草稿試聽；快取和正式版分開
uv run python lib/timeline.py <id>                 # 以實測時長建立時間軸與字幕
```

- 挑軌分數＝Whisper 轉錄相似度 65%＋WavLM 聲紋相似度 35%－扣分（尾音截斷、語速離群），記在 `out/<id>/audio/report.json`。
- 聲紋分數受句長影響：6 秒左右的句子看 0.97；3 秒以下的短句連本人原音切片平均也只有 0.94（0.84～0.98），低於 0.97 不代表不像。
- 時間：M5／24 GB 實測每句約 50 秒（抽 3 次、句長 3～6 秒），120 句的長片約抓 1.5～2 小時，放背景跑。
- **語氣**只跟著參考錄音走，`style` 不會送進模型；**停頓**靠標點與 `hold`（`write-script`）。
- 沒有固定 seed，重跑就是重骰。已經滿意的版本靠快取鎖定，不要隨便 `--force`。同一句失敗 3 次就停下來回報。

### VoxCPM2 避雷清單

- `cfg` 維持 2.0，**2.5 以上禁用**：長句後半會出現底噪與金屬嗡聲（程式會擋）。
- `steps` 用 15；超過 20 幾乎聽不出差別，只會變慢。
- 參考錄音只用本人 20～25 秒的完整原音，不用剪短版，也不用任何 TTS 生成的音檔（聲紋會漂移）。
- 送進模型的文字會自動轉簡體、`著`→`着`（讀 zhù 的「顯著、著名、著作」等保留），不影響台灣口音。稿子照寫繁體，新的例外補進 `lib/tts.py` 的 `_ZHU`。
- 英文全大寫會逐字母唸，首字大寫當單字唸（`RAG`／`Rag`）。

## 回聽檢查（語音辨識）

```bash
uv run python lib/checks/stt.py <id>               # 每句轉回文字比對；--only 只重查重骰過的句子
```

- 語音辨識在本機離線跑，模型與選型原因見 `lib/checks/stt.py` 開頭（`--model whisper` 可換）。熱詞自動取稿子裡的英文專有名詞，不放整句（否則念錯也聽不出來）。
- 語速和這支影片自己的中位數比（0.6～1.6 倍）；另抓句中超過 1 秒的停頓。
- 標記：相似度 < 0.90、語速離群、句中長停頓、轉錄比稿子長 15% 以上（幽靈音）。
- 唸法稿漏寫是真的會出錯的：v001 f13 沒有 `say`，TTS 把「1 ÷ (k + 名次)」連括號一起念出來。畫面字有符號或數字的句子一定要寫 `say`。
- 字錯率只是篩選器。同音字（argmax 被聽成「阿瑪」、DataSci 被聽成 DataSide）不算錯，逐條看過再放行。
- 唸錯的句子：改寫唸法稿，記進 `rules/pronunciation.md`，然後重骰。

## 片長與節奏檢查

`timeline.py` 會印出總長與每句時長。除了確認總長落在 3～18 分鐘內（目標 12～16 分鐘，低於 12 分 `timeline.py` 會提醒），也要掃一眼每句時長分布：如果大量句子只有 1.5～2.5 秒且句句都配長 `hold`，聽起來容易碎裂、像 AI 電報體；趁還沒做動畫前回去把口語銜接補飽滿或調短句內 `hold`，改過的句子記得重新查核。

## 完成

`state.py set <id> 動畫`，載入 `animate`。

**之後又重新合成任何一句**（動畫已經做好）：時間軸會變，照 `animate` 的「時間軸變了就全部重來」做。

告訴使用者哪些句子沒經過人耳確認。**Agent 聽不到聲音，不要假裝確認過。**
