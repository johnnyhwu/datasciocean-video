# v011-harness-tax 關卡 3 審查包

使用者 2026-12-21 授權關卡 1–3 不中斷；這份是給使用者事後看的摘要。

## 成片
- 長片：`out/v011-harness-tax/deliver/v011-harness-tax-nomusic.mp4`（12:03，1080p，無音樂）
- Short：`out/v011-harness-tax/short/short-yt.mp4`（53.0 秒）、`short-social.mp4`（54.3 秒）

## 程式檢查
- 查核 5 輪，`claims.py` problems 0；字型缺字 0、簡體 0；結構指紋最高相似度 0.09（門檻 0.6）
- 版面：8 場 layout 全 OK；接縫全 ✓；frames 跳出 0、空畫面 0，靜止 ≥ 4s 共 7 段（4.9%）
- 旁白 Whisper 比對：112 句平均 sim 0.97；需人耳確認：h2、h4、f2、f3、f4、f5、g3、g11、r1、r7（多為英文專有名詞與「逾時」被辨識成同音字，能量曲線無多餘音節，**沒有經過人耳**）
- 音效：worktree 用 fake root 取用真實錄音音效（whoosh 為合成）；C2PA 無

## 自審
- 分鏡審 2 輪、成片審 2 輪、Short 審 1 輪；分數與每條 must 的處理見 `selfreview.md`
- 長片最後一輪：click 4／story 3～4／visual 3；最可能滑走點 1:20 前後（研究規模與統計連報）
- 縮圖：A（雙蟹＋換個殼 貴 5.1 倍）、C（23 個工具 只用 5 個）；B 因「24×」有誇大觀感撤下。API 上傳 A，可在 Studio「測試與比較」再加 C

## 待使用者決定
- `selfreview.md` 最後列出的未處理 should
- 排程時間與 Short 的「相關影片」綁定
