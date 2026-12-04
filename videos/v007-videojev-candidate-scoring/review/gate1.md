# 關卡 1：v007 選題候選（2026-12-01）

concept-wiki commit：`c20470b`（111 張卡）。已做過：v001 RRF、v002 CER、v003 Prompt Repetition、v004 Claude Code Loop、v005 LLM Verifier、v006 Bash vs Typed Tools。

**授權**：使用者授權 Agent 自行挑選最具張力的未做過主題並直接推進，關卡 1、2 由 Agent 定案記錄於 `state.json`（不中途停等）。

---

## 候選 A（定案）：AI 看影片答一題要 145 秒？VideoJev 讓它一個字都不用寫

- **來源卡**：`videojev-candidate-scoring`（16 條）、`softmax-vs-sigmoid-bias-shift`（11 條）、`soft-iou-surrogate-interval-loss`（11 條）、`videojev-speedup-vs-thinking`（15 條）
- **類型**：機制型為主（打分頭、sigmoid／softmax、Soft IoU），收尾接事實型（速度宣稱拆解）
- **預估長度**：8～9 分鐘（聚焦 6 章＋收尾，砍掉 Joint/Cached 細節對照表、兩階段訓練、拿掉最後一層 MLP 等次要消融）
- **一句話重點**：影片裡的小決定不必逐字寫，一次讀完替每個候選打分就好。
- **為什麼最有張力**：
  1. 開場畫面天生是謎題：Thinking 模式寫了 144.9 秒的推理，最後只吐出一個字母；VideoJev 1.12 秒交卷。
  2. 機制本身就是「物理道具」：影片時間軸切成一格一格的膠卷，每格亮燈＝ sigmoid、選項互搶一塊餅＝ softmax、兩把尺量重疊＝ IoU。v005 以來「每站一個道具」的做法在這題最順。
  3. 結尾有誠實反轉：「快 100 倍以上」只對 Thinking 成立，對同樣直接答題的 Instruct 只快 1.2～1.6 倍，帶走「看速度宣稱先問跟誰比」。
  4. 和 v006（Agent 工具介面）、v005（LLM 評審）主題、開場、主角都不同。
- **暖身例子**：卡上現成的部落格舉例三組：①三選項分數 9.00／7.61／7.03 整體減 8（softmax 不動、sigmoid 大變）；②三格分數 9／5／1 減 6；③標準答案 4 格，漏抓 2 格 vs 多抓 2 格，BCE 都是 0.54、IoU 0.50 vs 0.67。
- **前置知識**：知道 LLM 一個 token 一個 token 生成；機率、cross-entropy 在片中用一句話帶過。
- **視覺舞臺初步想法**：6 章 Dark Terminal Bento 獨立舞臺；貫穿主角是一條「影片膠卷」（每章都以它為底）；機制角色是打分頭「小羅盤」（兩根指針，量方向接近程度＝ cosine）。
- **風險**：sigmoid／softmax 平移與 Soft IoU 兩段偏數學，要靠道具與留白；已在規劃把每段壓到只講一個例子。

## 候選 B（次選）：最強 AI 只答對 59.7%：Agent 的「品味」怎麼教（The Tasteful Agent）

- **來源卡**：`taste-fork-outcome-labels`、`taste-bench-frontier-results`、`taste-privileged-teacher-distillation`、`taste-advice-deployment-gap`（＋`forward-kl-truncation-teacher-topk`）
- **類型**：事實型＋機制型；預估 9～11 分鐘
- **一句話重點**：軌跡的後半段，就是前半段決策的答案卷。
- **為什麼排第二**：鉤子（14 個前沿模型最高 59.7%、隨機 25%）很強，但蒸餾（forward KL、privileged teacher）對外行前置知識成本高，視覺道具也比較抽象（岔路樹）。建議做 v008。

## 候選 C：讓 AI 用 Bash 剪自己的記憶（CLM）

- **來源卡**：`clm-context-as-editable-file`、`context-chunk-keep-offload-compress-delete`、`context-edit-cost-by-position`、`success-gated-efficiency-advantage`、`clm-results-tight-budget-not-across-the-board`
- **為什麼不選這次**：主題同樣圍繞「Agent＋Bash」，和剛排程的 v006 太近，結構指紋與觀眾感受都會重複。留到之後。

## 這次新標的 waiting／unsuitable

無（沒有新判定為不適合的卡）。

## 定案

Agent 依授權選 **候選 A（VideoJev）**，影片 ID `v007-videojev-candidate-scoring`。
