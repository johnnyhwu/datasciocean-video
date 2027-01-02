# v015 關卡 3 審查包

> 結果：使用者 2027-01-03 審片定版，長片與 Short 都沒問題，維持原標題與縮圖 A。長片 2027-01-11 09:00、Short 2027-01-12 09:00（台北）公開。以下是送審當時的內容。

## 成片（請用手機或 QuickTime 看）

- 長片（10 分 0 秒，1080p，無音樂）：`/Users/johnnyhwu/Desktop/datasciocean/repos/datasciocean-video/.worktrees/v015-bitter-lesson-tool-calling/out/v015-bitter-lesson-tool-calling/deliver/v015-bitter-lesson-tool-calling-nomusic.mp4`
- Short（YouTube，84.6 秒）：`/Users/johnnyhwu/Desktop/datasciocean/repos/datasciocean-video/.worktrees/v015-bitter-lesson-tool-calling/out/v015-bitter-lesson-tool-calling/short/short-yt.mp4`
- Short（IG／Threads，85.8 秒）：`/Users/johnnyhwu/Desktop/datasciocean/repos/datasciocean-video/.worktrees/v015-bitter-lesson-tool-calling/out/v015-bitter-lesson-tool-calling/short/short-social.mp4`
- 縮圖：`/Users/johnnyhwu/Desktop/datasciocean/repos/datasciocean-video/.worktrees/v015-bitter-lesson-tool-calling/videos/v015-bitter-lesson-tool-calling/thumbs/A.png`（核准的方案 E）、`B.png`、`C.png`

```bash
open -a "QuickTime Player" /Users/johnnyhwu/Desktop/datasciocean/repos/datasciocean-video/.worktrees/v015-bitter-lesson-tool-calling/out/v015-bitter-lesson-tool-calling/deliver/v015-bitter-lesson-tool-calling-nomusic.mp4
```

## 程式檢查

| 項目 | 結果 |
|---|---|
| 查核 | 98 句與畫面字全過，`claims.py` 0 問題，前置知識約 1% |
| STT | 98/98 無標記，平均 0.991；重錄過 h8、c15、d14、c17、e10 |
| TeachQuiz | 長片 40%→80%（第 2 份題目）；Short 17%→100%（第 2 份題目） |
| 版面 | 6 場 0 問題；Short 三場 0 違規 |
| 接縫／逐格 | 全過；跳出 0、空畫面 0、靜止 0 |
| 封裝 | −14.2 LUFS、峰值 −1.4 dBFS、18,006 格、無 C2PA；Short 兩版 −14.3 LUFS |
| 指紋 | 最高 0.03（門檻 0.6） |

## 請你決定

1. **主縮圖**：成片審 4 位有 3 位把 B（−26.9）排第一；你核准的 A 照用。建議公開後用 Studio 做 A/B 測試。
2. **片長 10 分鐘**，低於 12～16 分目標。沒有灌水補長。
3. **陷阱 3（約 6:46）** 是審查員最常說會滑走的地方。要改就得重錄並重測。

## 和規劃不同

- 腳本從交接時的 59 句變成 98 句：查核與分鏡審要求補背景、拆長句。
- 先說 6 勝 6 敗 1 平，再拆四個陷阱。

## 被標記的項目

- 舉例：查訂單→物流、12 + 7、曖昧的退款信、廚師刀套、點菜單。
- 只畫示意：十四根長條中沒標名的 11 根高低、誤差範圍的橫條、26 次兩側的卡片數。
- 斷崖圖 72～100 次之間沒有數據，用虛線。
- 26 次交叉點是哪個模型測的，來源卡沒有寫。

## 沒經過人耳或人眼確認

- 長片 98 句、Short 15 句旁白（後者只有合成時的 Whisper 回聽）與全部音效都沒有人聽過。
- 第 2 輪成片審與 Short 審之後的修改，只有程式與主代理看過。
- 縮圖盲測是暫定：沒有 YouTube 憑證，抓不到競品，對照用自家舊片。

詳見 `selfreview.md`。
