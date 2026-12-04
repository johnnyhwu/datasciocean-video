# v007 旁白回聽紀錄（stt.py，Qwen3-ASR-1.7B 本機離線）

2026-12-02 回聽已合成的 82 句（h1～i20），沒有呼叫 Gemini。75/82 句無標記，平均 sim=0.976，語速中位數 4.09 字/秒。

## 明天配額重置後要重骰（`--only ... --force`）

| 句 | sim | 聽成 | 判斷 |
|---|---|---|---|
| h1 | 0.837 | 「一支**長影片**」→「一支**唱片**」 | 開場第一句，「長影」兩個音疑似被吞掉，重骰 |
| p15 | 0.778 | 「不要**寫了**」→「不要**序列**」 | 承諾句，「寫了」疑似念糊，重骰 |
| s4 | 0.872 | 「整條**序列**」→「整條**訓練**」 | 疑似念錯字，重骰 |
| p12 | 0.898 | 「**每一題**」→「**媒體**」 | 念太快黏在一起，重骰 |
| s12 | 0.800 | 「**cosine**」→「口塞」 | cosine 已是熱詞仍聽錯，疑似 TTS 念法怪；先重骰一次，還是聽錯就把唸法稿改成「這就是 cosine，也就是餘弦相似度：…」並記進 `rules/pronunciation.md` |

指令（重置後，連同剩下 31 句一次跑）：

```bash
uv run python lib/tts_gemini.py v007-videojev-candidate-scoring                       # 接續 i21～z6（31 句）
uv run python lib/tts_gemini.py v007-videojev-candidate-scoring --only h1,p15,s4,p12,s12 --force   # 重骰 5 句
uv run python lib/checks/stt.py v007-videojev-candidate-scoring --only i21,...,z6,h1,p15,s4,p12,s12
```

合計 36 次請求，在每日 100 次內。

## 標記但放行（同音或英文專名，不重骰）

- h5「VideoJev」→「Vida Jarvis」：英文專名，其他含 VideoJev 的句子（p1 等）都通過，判斷是 ASR 對專名的拼法問題。
- p8 偏慢（2.4 字/秒、句中停頓 0.76 秒）：這句是「一個 token、一個 token，慢慢寫出來」，刻意放慢，符合語意。
- r15「搶餅」→「牆頂」（sim 0.933，未達標記門檻）：同音近音，放行，列入人耳確認。
- 其餘「它→他」「成→乘」「格→隔」等是同音字，不算錯。

## 沒有經過人耳確認

Agent 聽不到聲音。以上全部依語音辨識判斷；h5、p8、r15 和所有句子的語氣、節奏都需要使用者在成片時用耳朵確認。

## 第 3 輪：語氣白名單重骰（2026-12-04，使用者看了前 25 秒後的回饋）

使用者要求：保留腳本的飽滿度，但把黑名單語氣（放慢、模仿逐字、無奈、冷靜、誇張、得意、溫和收尾…）改成空白或白名單。

| 改法 | 句子 |
|---|---|
| 語氣稍微提亮 | h3、h6、p10、r14 |
| 自然清楚、像跟朋友聊天 | p1、s4b、s8 |
| 順著接著講 | p14、t2、t7 |
| 自然收束 | z1 |
| 拿掉 style（用 `voice.json` 預設） | p8、r18、i7、i14、t9 |

```bash
uv run python lib/tts_gemini.py v007-videojev-candidate-scoring --only h3,h6,p1,p8,p10,p14,s4b,s8,r14,r18,i7,i14,t2,t7,t9,z1 --force
uv run python lib/checks/stt.py v007-videojev-candidate-scoring --only <同上>
```

- 16 句一次合成；STT 標記 p1、r14、r18 → r18 再骰 2 次、r14 再骰 1 次。合計 **19 次請求、約 US$0.024**。
- p1：只有英文專名「VideoJev」「DataSci」被拼錯（sim 0.81～0.89），其他字一致，放行。
- r14：Qwen 0.955 通過；Whisper 只差「softmax」的英文拼法，放行。
- r18：最後一版 Qwen 通過（「格→個」同音）。
- 腳本裡已沒有任何黑名單語氣詞。重骰後時間軸 735.9 秒（原 764.4 秒）。

**沒有經過人耳確認**：這 16 句的新語氣全部只靠語音辨識；p1、r14 的英文專名唸法請特別聽。

## 第 4 輪：VideoJev 拆開唸（2026-12-04，使用者看新版成片後）

使用者回饋：TTS 把連在一起的「VideoJev」唸得怪怪的，改拆成「Video Jev」。只改唸法稿 `say`，畫面與字幕 `display` 維持「VideoJev」；規則記進 `rules/pronunciation.md`。

```bash
uv run python lib/tts_gemini.py v007-videojev-candidate-scoring --only h5,p1,p15,r3,i3,i17,t2,t5,t11 --force
uv run python lib/checks/stt.py v007-videojev-candidate-scoring --only h5,p1,p15,r3,i3,i17,t2,t5,t11
```

- 9 句一次合成。STT：h5、p1、i3、i17、t5、t11 通過；r3、t2 只有英文專名被拼錯（Qwen、Whisper 都是），放行。
- p15 兩個模型都把「寫」聽成「結／邪」→ 重骰 1 次後 Qwen 1.000（Whisper 仍是「邪」，判為 Whisper 對這個聲音的誤聽）。
- 合計 **10 次請求、約 US$0.014**；本片累計 151 次、US$0.204。重骰後時間軸 735.4 秒、22,063 格。

**沒有經過人耳確認**：「Video Jev」拆開後的實際唸法，以及這 9 句的語氣。
