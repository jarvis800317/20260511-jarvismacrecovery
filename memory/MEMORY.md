重啟 Gateway 唯一方式：hermes gateway restart（不走 launchctl）。安裝新 skill 前必須用 skill-vetter 做安全性掃描。AGENTS.md 已新增修改設定檔規則：查證→驗證→評估風險→請求確認→備份。主人不接受 .sh 檔上傳（系統不支援），改用 URL 下載 ZIP 方式處理。
§
Minimax M2.7 API Key 有Vision能力（待設定，日後再啟用）
§
claude-code MCP：從未安裝（錯誤資訊，已移除）
§
Chrome CDP 模式已設定成功（2025/5/7）。Profile 目錄：`~/HermesChrome`，CDP port 9222。已驗證可控制 Gmail（jarvis800317@gmail.com）。注意：`agent-browser open` 會開新分頁，無法復用已登入的分頁。操作已登入頁面需用 CDP HTTP API activate 現有分頁，不能用 open。
§
gog OAuth 已完成設定（2026/05 某天）
§
Chrome CDP 已完全修復（2026-05-08）：Chrome 147 Raw WS 超時的原因不是 --no-sandbox，而是 cdpRequest 底層用了 ws.once（只接收第一個訊息）。正確做法是 ws.on + Map{id→resolve} 配對。Page-level WS（從 /json 取得）已可正常執行所有操作：Page.navigate、captureScreenshot、Runtime.evaluate、DOM 操作，全部正常。flatten/sessionId 在此環境非必須。
§
Adobe Acrobat DC（"Adobe Acrobat DC"）已啟用 AppleScript 控制，可透過 osascript 自動化操作 PDF。PyMuPDF 負責純文字/Python 處理，Acrobat 負責需要精確轉換/編輯的複雜 PDF 工作。
§
PChome 24h 自動化：品牌 URL 參數格式 `brands=1_391`（ASUS）；點擊品牌時，找文字等於「華碩」或「ASUS 華碩」的可見元素調用 `.click()`，URL 會即時更新為 `brands=...`（代碼是動態的，點了才知道）。價格過濾：填 `input[placeholder="最低價"]` 和 `input[placeholder="最高價"]` 然後點「確定」，URL 不會變。Shadow DOM 不影響 innerText 讀取商品名稱/價格。
§
Skill 命名/內容偏好：主人要求技能應為通用型，不綁定特定平台。原本把 PChome 細節寫進 CDP skill 描述，主人說「不要特別指定 PChome，應該能用 Chrome 開啟所有網頁」。日後建立技能時，先想通用場景，再列平台特定範例。
§
github-auth 已完成設定（2026/05/09）：帳號 jarvis800317，gh auth login --with-token 登入。Git 身份：Jarvis / jarvis800317@gmail.com。Token scopes：repo, read:org。
§
github-auth 已設定（2026/05/09-10）：帳號 jarvis800317，gh auth login --with-token。Token 只有 read:org、repo，沒有 delete_repo。gh auth refresh device code flow 在 CLI 逾時，browser 顯示成功但 scopes 不更新，嘗試一次失敗後直接請用戶手動處理（最快解法）。偏好 PAT 而非 --web 登入。
§
會議錄音→NotebookLM→Obsidian 命名規則（2026-05-11）：上傳 NotebookLM 的音檔與從中取回的逐字稿，兩邊檔案名稱必須一致，避免日後遺漏、無法比對。例如：會議錄音_20260510.m4a → 會議錄音_20260510.md。
§
會議錄音處理嚴格區分兩階段：Skill ① 只寫原始逐字稿（不做摘要），Skill ② 才加工六欄結構化紀錄。用戶明確說過「匯入Obsidian原始逐字稿就好，不要摘要」。
§
drawml_flowchart.py（桃林鐵路來的品質文件工具）：位置在「資料交換」資料夾，Python 模組，可在 Word .docx 內嵌入可編輯向量流程圖。已建立技能 skill:drawml-flowchart，日後製作品質計畫書流程圖時載入使用。