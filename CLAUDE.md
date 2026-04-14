# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Running the Game

### 本機開發
```bash
python server.py
```
開啟 `http://localhost:3000`。不需要 build，無外部依賴。

### 雲端部署（Vercel）
```bash
vercel        # preview
vercel --prod # production
```
Production URL：**https://snake-six-indol.vercel.app**

---

## Architecture

Snake 遊戲，前端單一 HTML 檔 + Python 後端，支援本機與 Vercel 雙環境。

### 檔案結構

```
snake/
├── index.html          ← 遊戲畫面、所有前端邏輯（JS/CSS）
├── server.py           ← 本機用 Python HTTP 伺服器（port 3000）
├── requirements.txt    ← Vercel Python 依賴（firebase-admin）
├── api/                ← Vercel Serverless Functions
│   ├── _db.py          ← Firebase 初始化、HMAC token、密碼雜湊（共用）
│   ├── login.py        → POST /api/login
│   ├── register.py     → POST /api/register
│   ├── logout.py       → POST /api/logout
│   ├── me.py           → GET  /api/me
│   └── score.py        → POST /api/score
└── .vercel/            ← Vercel 自動產生，勿修改
```

### 雙環境路由

`index.html` 呼叫 `/api/*`，在不同環境由不同程式處理：

| 環境 | `/api/*` 由誰處理 | 資料庫 |
|---|---|---|
| 本機 `server.py` | `server.py` 的 `do_POST`/`do_GET` | `users.db`（SQLite）|
| Vercel | `api/*.py` 的 `handler` 類別 | Firebase Firestore |

### Game Loop

`requestAnimationFrame` + 120ms accumulator tick。  
遊戲狀態：`idle → running → paused / dead`

### Core Systems（均在 `index.html`）

- **Grid：** 25×25 格，500×500 canvas
- **Snake：** `{x, y}` 陣列，index 0 為頭
- **Food：** 一般食物 ×2（紅，+10分 +1長）、超級食物 ×1（黃圓，+30分 +2長）
- **Physics：** 四邊環繞（toroidal）；撞自己結束
- **Input：** 方向鍵、Space（暫停/繼續）、R（重來）
- **High Score：** 登入後從 Firestore 讀取並持久化

### Auth（`api/_db.py`）

- 密碼：SHA-256 雜湊
- Session：HMAC-SHA256 簽名 token，存於 HttpOnly Cookie
- 無伺服器端 session store，token 自帶身份資訊

---

## Firebase 設定記錄

### 專案資訊

| 項目 | 值 |
|---|---|
| 專案名稱 | snake |
| 專案 ID | snake-999ba |
| Firestore 地區 | asia-east1 |
| 服務帳戶 email | firebase-adminsdk-fbsvc@snake-999ba.iam.gserviceaccount.com |

### Firestore 資料結構

```
Collection: users
  └── Document: {username}        ← 以 username 作為文件 ID
        password_hash: string     ← SHA-256(password)
        high_score: number
```

### 金鑰檔案位置

```
金鑰檔案（勿放入專案）：
  C:\Users\user\Desktop\claude code\google_SQL金鑰暫存\
    snake-999ba-firebase-adminsdk-fbsvc-801b145c38.json

已設定至 Vercel 環境變數：FIREBASE_KEY（Production + Preview + Development）
```

> ⚠️ `firebase-key.json` 已加入 `.gitignore`，永遠不要 commit 金鑰檔案。

### Firebase Admin SDK 初始化邏輯（`api/_db.py`）

```python
def get_db():
    if not firebase_admin._apps:          # 避免重複初始化
        key_json = os.environ.get("FIREBASE_KEY")
        if key_json:
            cred = credentials.Certificate(json.loads(key_json))  # Vercel
        else:
            cred = credentials.Certificate("firebase-key.json")   # 本機
        firebase_admin.initialize_app(cred)
    return firestore.client()
```

### 曾遇到的錯誤

| 錯誤 | 原因 | 解法 |
|---|---|---|
| `FUNCTION_INVOCATION_FAILED` | `FIREBASE_KEY` 環境變數未設 | Vercel Dashboard 新增環境變數後重新部署 |
| `403 Cloud Firestore API disabled` | Firestore Database 尚未建立 | Firebase Console → 建構 → Firestore Database → 建立資料庫 |
| `Authentication Required`（Preview） | Vercel Preview 保護機制 | 改用 `vercel --prod` 部署到正式環境 |

### 重新設定金鑰步驟（若需要）

1. Firebase Console → 齒輪 → 專案設定 → **服務帳戶** tab
2. 點「產生新的私密金鑰」→ 下載 JSON
3. Vercel Dashboard → Settings → Environment Variables → 更新 `FIREBASE_KEY`
4. 重新部署：`vercel --prod`

---

## 環境變數（Vercel）

| 變數 | 說明 |
|---|---|
| `FIREBASE_KEY` | Firebase Admin SDK 服務帳戶 JSON（完整內容）|
| `SESSION_SECRET` | HMAC 簽名用密鑰（未設則用預設值，正式環境請設定）|

設定方式：Vercel Dashboard → Settings → Environment Variables
