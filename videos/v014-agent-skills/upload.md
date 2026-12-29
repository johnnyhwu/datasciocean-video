# v014 上傳清單（已上傳並排程，見 upload-result.json）

## 標題候選
1. **你的 SKILL.md 可能寫錯重點：拆開 528 組 AI 執行紀錄才發現**（建議；配縮圖 A：具體工具＋雙數字＋反直覺）
2. Agent Skill 塞到 100 個：選準率 29.6% 掉到 3.3%，成功率卻沒掉？（配縮圖 B）
3. 只拿失敗案例寫 SKILL.md，6 組全輸給什麼都不寫（配縮圖 C）
4. SKILL.md 寫「記得驗證」有用嗎？12.5% 只降到 11.7%
5. Agent Skill 真的比什麼都不給好？528 組實驗拆給你看

## 縮圖 A/B/C
`thumbs/A.png`（建議）、`thumbs/B.png`、`thumbs/C.png`；公開後可在 Studio 開 A/B 測試。

## AI use 欄位
建議答案：**否**（`contains_synthetic_media: false`）。全片是程式畫的動畫，旁白用使用者自己錄音授權的本機語音合成，沒有擬真的人物、地點或事件。

## 說明欄（繁中；英文、簡中見 upload.json）

很多人寫 SKILL.md，是想教 AI 新知識。可是把 528 組執行紀錄一組一組標出來，真正靠補知識幫上忙的只有 4.5%；佔最大宗的 65.7%，是把先做什麼、再做什麼釘住。
這集用一個攀岩機器人，講清楚 Agent Skill 到底幫了什麼忙：為什麼它治得好粗心、治不好判斷；為什麼只拿失敗案例來寫，不如不寫；為什麼 Skill 塞到 100 個，選準率從 29.6% 掉到 3.3%，任務成功率卻幾乎沒動；還有，它到底有沒有贏過「什麼都不給」。

延伸閱讀
完整文章：https://datasciocean.com/paper-intro/demystifying-agent-skills/
原始論文：Demystifying Agent Skills: Why They Work-Until They Don't（arXiv 2608.14036）https://arxiv.org/abs/2608.14036

實驗條件
・65.7%／4.5%：528 組配對（應該都來自 Codex 加 GPT-5.3-Codex），由 LLM 標註，沒有全部經過人工複核，裁判也不是盲測。
・短計畫 47.7%、Skill 79.2%：26 個 Terminal-Bench 2.0 任務，Gemini CLI。
・Skill 庫 5 個到 100 個：只在 SkillsBench 上測，每題只有 1 個正解；Codex 這裡用的是 GPT-5.4，不能和其他實驗的數字直接相比。
・只用失敗案例：2 種 Agent × 3 組考題，6 格全輸給什麼都不給；例外是把 Codex 的經驗搬到 Gemini CLI，仍有 62%，高於 56% 的基準線。
・Skill 比什麼都不給高 2.84 個百分點，95% 信賴區間跨過零；比 Workflow memory 高 6.06 個百分點，達到顯著。
・約 66% 對約 55%：我們用論文表格按題數加權算的，沒有信賴區間。
・Skill 從同一批題目練出來、再考同一批題目，沒有直接測到全新任務。

章節
0:00 SKILL.md 不是在教知識？
0:57 Skill 到底是什麼
2:33 它釘的是步驟，不是知識
5:51 治得好粗心，治不好判斷
8:21 該拿什麼來寫 Skill
10:08 塞到 100 個會怎樣
12:11 真的贏過「什麼都不給」嗎
13:56 三句帶走

## 使用者在 Studio 要做的
- 片尾畫面、縮圖 A/B 測試、Short 的「相關影片」綁到這支長片（長片排程公開後）。
