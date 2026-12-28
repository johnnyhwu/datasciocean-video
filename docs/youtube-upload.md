# 用 API 上傳到 YouTube（私人）

第一次設定帳號時照這份做。每支影片的上傳、排程與 Studio 手動步驟見 `publish-prep` 第 6 節。

**只能上傳到 DataSci Ocean**（`UCKzu0kgUsffUddIORpQFGtQ`；v009 曾誤傳到個人頻道）。`lib/upload.py` 每次授權都會核對頻道 ID，不符就刪掉 `secrets/youtube_token.json` 並中止；這時重跑，授權頁改選 DataSci Ocean 品牌帳戶。不可移除或繞過這個檢查。

## 一次性設定（約 15 分鐘，要登入你的 Google 帳號）

用**擁有 YouTube 頻道的那個 Google 帳號**登入。

### 1. 建專案

1. 開 https://console.cloud.google.com/projectcreate
2. 專案名稱填 `datasciocean-video`（隨意），按「建立」。
3. 建好後，確認頁面左上角的專案選單選的是這個專案。

### 2. 啟用 YouTube Data API v3

1. 開 https://console.cloud.google.com/apis/library/youtube.googleapis.com
2. 按「啟用」。

### 3. 設定 OAuth 同意畫面

1. 開 https://console.cloud.google.com/auth/overview ，按「開始」。
2. 應用程式名稱：`datasciocean-video`；使用者支援電子郵件：選你自己。
3. 目標對象（Audience）：選「外部」（External）。個人 Gmail 帳號只能選這個。
4. 聯絡資訊：填你的 email。同意政策，按「建立」。
5. 左邊選「目標對象」（Audience），在「測試使用者」按「新增使用者」，填你自己的 Gmail（頻道所屬的帳號），儲存。
   - 發布狀態維持「測試中」，不用送審。

### 4. 建立 OAuth 用戶端並下載

1. 左邊選「用戶端」（Clients），按「建立用戶端」。
2. 應用程式類型：**電腦版應用程式**（Desktop app）。名稱隨意。按「建立」。
3. 在跳出的視窗按「下載 JSON」。
4. 把下載的檔案搬到專案的 `secrets/` 資料夾，改名為 `youtube_client_secret.json`：

   ```bash
   mv ~/Downloads/client_secret_*.json secrets/youtube_client_secret.json
   ```

   這個資料夾不進 git。這個檔案是憑證，不要貼到對話裡。

### 5. 第一次授權

第一次執行 `uv run python lib/upload.py <id> --go` 時，瀏覽器會開啟授權頁：

1. 選 **DataSci Ocean** 品牌帳戶，不是個人頻道。
2. 會出現「Google 尚未驗證這個應用程式」：按「繼續」（這是你自己的應用程式）。
3. 勾選兩個權限（管理 YouTube 影片、查看與管理字幕），按「繼續」。
4. 看到「The authentication flow has completed」就可以關掉分頁。

## 成效追蹤（`lib/analytics.py`）

用同一個專案、同一個憑證檔，多啟用兩個 API：

- YouTube Analytics API：https://console.cloud.google.com/apis/library/youtubeanalytics.googleapis.com
- YouTube Reporting API（曝光次數與點閱率）：https://console.cloud.google.com/apis/library/youtubereporting.googleapis.com

第一次抓數據時瀏覽器會再跳一次授權頁，只要求唯讀權限。使用方式見 `retrospective`。

## 已知的限制

- **授權 7 天過期**：同意畫面在「測試中」時，授權只有 7 天。過期後程式會自動再開一次授權頁，按同意就好。
- **自訂縮圖**要頻道完成電話驗證（https://www.youtube.com/verify）。沒驗證時縮圖那一步會失敗，影片和字幕不受影響。
- 中途失敗可以重跑同一個指令，已經完成的步驟會跳過，不會重複上傳。
