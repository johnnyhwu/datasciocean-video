# 關卡 1：v006 選題候選（2026-11-27）

concept-wiki commit：`83504b2e`（共 93 張卡）。已做過：v001 RRF、v002 CER、v003 Prompt Repetition、v004 Claude Code Loop、v005 LLM Verifier。

這次目標：**更高點閱吸引力＋更高完播率＋把核心機制演到一看就懂**。從目前最新、最有話題性且視覺潛力最強的觀念卡裡挑出 4 個候選：

---

## 候選 A（首推）：只給 AI 一個 Bash，竟打贏 60 個專用工具？（Is Bash All You Need?）

- **來源卡**：`bash-vs-typed-tools-results`、`bash-add-ons-no-detectable-gain`、`ptc-batching-vs-reach`、`intermediate-results-out-of-context`、`baseline-who-built-it`
- **類型**：事實型＋機制型（附超實用實驗判讀心法）
- **預估長度**：7～9 分鐘
- **一句話重點**：只給 Bash 比 60 個專用工具分數高又省 token，關鍵在「中間結果不進大腦」，但要小心基準線陷阱。
- **為什麼會讓人想點**：現在做 AI Agent 的人都在寫一堆 MCP / Typed Tools，這篇 Microsoft + CMU 的實測直接打臉——只丟一個 Bash 反而贏 +6.2～+24.6 pp、token 省 19%～72%，連在 Bash 上再加 Typed Tools 都看不出分數好處。話題性與反直覺感最高！
- **暖身例子與大圖構想**：
  - **大圖**：「單口辦事櫃檯（Typed Tools）」vs「外場工廠輸送帶（Bash Pipe）」。
  - **物理機制**：演出「每次呼叫 Typed Tool，一大包中間資料就倒進 AI 的上下文購物車，下一輪結帳連舊東西都要再刷一次錢」；換成 Bash 後，AI 用一條管線在外面把 1,000 行過濾成 3 行，只拿結果進門。
  - **高潮反轉**：為什麼兩個 benchmark 差距差了四倍（+24.6 pp vs +6.2 pp）？拉開布幕揭露「基準線是誰寫的」——把單純的論文介紹升級成觀眾帶得走的「看懂 AI 論文防騙三問」。
- **機制角色**：一板一眼的「表單櫃檯員」（Typed Tool） vs 戴安全帽直接拉管線的「水電工」（Bash）。
- **前置知識**：知道 LLM 呼叫工具（Tool Calling）與 Context 費用會隨輪數累積即可（幾乎零門檻）。

---

## 候選 B（次推）：讓 AI 自己編輯自己的腦袋？Context 變成檔案的代價（CLM）

- **來源卡**：`clm-context-as-editable-file`、`context-chunk-keep-offload-compress-delete`、`context-edit-cost-by-position`、`success-gated-efficiency-advantage`、`clm-results-tight-budget-not-across-the-board`
- **類型**：機制型
- **預估長度**：8～10 分鐘
- **一句話重點**：把 AI 的 Context 變成可編輯的檔案讓它自己管，但改太前面會引爆快取重算，省錢獎勵還可能逼它擺爛。
- **為什麼會讓人想點**：「AI 記憶爆了，乾脆給它一把剪刀自己剪記憶？」超有畫面感，而且精準打中每個人用 AI 長對話變笨、變貴的痛點。
- **暖身例子與大圖構想**：
  - **大圖**：一條發光的「實體記憶體膠捲（Live Context）」同步映射成桌面上的純文字檔。
  - **物理機制**：
    1. 五種清理手勢（留、存檔留指標、壓摘要、原地改、直接刪）像剪接師在操作膠捲；
    2. **KV Cache 骨牌效應**：剪刀往後段剪只重算一小截；往最前面剪，整排骨牌啪啦啦倒光重算！
    3. **RL 爆笑反差（Success-Gated）**：如果直接獎勵「省錢」，AI 瞬間學會「什麼都不做、直接放棄」拿滿分省錢獎；必須先過「答對」那道門，才在答對的人裡面比誰省。
- **機制角色**：拿剪刀和貼紙的「記憶剪接師」＋一排會連鎖倒塌的「快取骨牌」。
- **前置知識**：知道 LLM 有 Context 長度限制、KV Cache（影片中用骨牌 10 秒講完）。

---

## 候選 C：別再把聊天紀錄越滾越大！砍掉歷史省 41 倍 token 的賭注（SKILL.state）

- **來源卡**：`skillstate-state-replaces-history`、`discard-history-relevance-at-the-time`、`llm-patch-validation-format-not-semantics`、`skillstate-results-cost-vs-accuracy`、`stateful-and-budget-matched-controls`
- **類型**：機制型（3B1B 數學直覺感最強）
- **預估長度**：8～10 分鐘
- **一句話重點**：把「現在狀態」和「聊天歷史」切開，token 成本直接降 41 倍，但一旦誤刪就再也沒有回頭路。
- **為什麼會讓人想點**：500 萬 token vs 12 萬 token（差 41 倍）的數字極具衝擊力，加上 $O(T^2)$ 變 $O(T)$ 的視覺幾何感非常適合 3B1B 風格。
- **暖身例子與大圖構想**：
  - **大圖**：「越疊越高的對話紀錄階梯金字塔（面積 $= T^2/2$）」對比「一面即時翻牌更新的倉儲白板（高度固定 $= O(1)$）」。
  - **物理機制**：演出 `shelf_42: null` 的 JSON patch 合併；接著進入高潮反轉——小模型 68% 的失敗是「格式完全合法，卻不小心把重要欄位覆蓋誤刪」，驗證器亮綠燈放行，因為歷史已經進碎紙機，永遠救不回來！
- **機制角色**：「碎紙機＋翻牌白板」vs「無盡帳單印表機」。
- **前置知識**：幾乎零門檻，知道 JSON 字典與 Agent 多步執行即可。

---

## 候選 D：不生成一個字、不用向量搜尋，怎麼快 34～145 倍？（DecisionRAG）

- **來源卡**：`decisionrag-tree-navigation-decision-model`、`shared-context-batched-judgments`、`tree-routing-bounded-by-node-descriptions`、`decisionrag-results-gain-source`、`decisionrag-speedup-deployment-fairness`
- **類型**：機制型（技術視覺戲法最酷）
- **預估長度**：8～10 分鐘
- **一句話重點**：把文件編成樹讓小模型一路打分剪枝、全程不生成 token，但真正藏著魔鬼的是「遮罩批次比較」與「摘要上限」。
- **為什麼會讓人想點**：RAG 是大流量題目，「不生成 token 快 145 倍」＋「同時看過所有對手卻互不干擾」的注意力魔術非常吸睛。
- **暖身例子與大圖構想**：
  - **大圖**：一棵發光的巨型檔案樹，探照燈從樹根一層層往下剪枝。
  - **物理機制**：高潮演出 `shared-context-batched-judgments`——50 個候選擠進同一個房間，位置編號全部重疊在同一格、戴上只看前綴不看彼此的「眼罩（Attention Mask）」，一次前向傳播全部打完分！再揭露樹狀路由的天花板：「上層描述沒寫到，底下就永遠被剪掉」。
- **機制角色**：戴單向眼罩的「樹冠剪枝檢查員」。
- **前置知識**：RAG 基本概念、Token 位置編號與 Attention 遮罩（用房間與眼罩比喻，不用數學公式）。
