# Demo Guide — Coach Miao AI Content Studio
# 操作示範指南 — 苗振老師 AI 內容工作室

> English version below / 中文版本在下方

---

# English

This guide walks you through everything you need to run the app and demonstrate it to a non-technical audience. Follow each section in order.

---

## Part 1 — What You Need Before You Start

### Software

| Requirement | Check | Install if missing |
|---|---|---|
| Python 3.11 or higher | `python --version` | [python.org](https://www.python.org/downloads/) |
| Node.js 18 or higher | `node --version` | [nodejs.org](https://nodejs.org/) |
| ffmpeg | `ffmpeg -version` | `winget install ffmpeg` (Windows) or `brew install ffmpeg` (Mac) |
| Git | `git --version` | [git-scm.com](https://git-scm.com/) |

### API Keys

You need three API keys. Get them before the demo — they take a few minutes to set up.

| Key | Where to get it | Used for |
|---|---|---|
| `ANTHROPIC_API_KEY` | [console.anthropic.com](https://console.anthropic.com/) | Generating the video storyboard |
| `OPENAI_API_KEY` | [platform.openai.com/api-keys](https://platform.openai.com/api-keys) | Generating the spoken voiceover |
| `SEEDANCE_API_KEY` | Seedance dashboard | Generating the video clips |

---

## Part 2 — First-Time Setup

You only need to do this once.

### Step 1 — Get the code

```bash
git clone <repo-url>
cd ai-video
```

### Step 2 — Create your environment file

```bash
cp backend/.env.example backend/.env
```

Open `backend/.env` in any text editor and fill in your keys:

```
ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-...
VIDEO_PROVIDER=seedance
SEEDANCE_API_KEY=...
```

Save the file. **Do not commit this file to Git** — it contains real secrets.

### Step 3 — Install backend dependencies

```bash
cd backend
pip install -r requirements.txt
```

This installs FastAPI, the Anthropic SDK, the OpenAI SDK, and everything else the backend needs. It takes about a minute.

### Step 4 — Install frontend dependencies

```bash
cd frontend
npm install
```

This downloads the Next.js packages. It only needs to run once (or after a `git pull` that changes `package.json`).

---

## Part 3 — Starting the App

**Every time you want to run the app, you must start two servers.** One is the backend (the AI and video processing engine), and one is the frontend (the web interface you see in the browser). They run in separate terminal windows simultaneously.

### Terminal 1 — Start the Backend

```bash
cd backend
uvicorn main:app --reload
```

You should see output like:

```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Application startup complete.
```

Leave this terminal open. If you close it, the app stops working.

### Terminal 2 — Start the Frontend

Open a **second** terminal window (keep the first one running):

```bash
cd frontend
npm run dev
```

You should see:

```
  ▲ Next.js 14.2.5
  - Local:        http://localhost:3000
  - Ready in 1234ms
```

### Open the App

Go to **[http://localhost:3000](http://localhost:3000)** in your browser.

> If you only see a blank page or an error, check that both terminals are running without errors.

---

## Part 4 — Running the Demo

### What you're about to demonstrate

You will take a plain Chinese fitness teaching script and turn it into a 30-second vertical video with voiceover, subtitles, and a branded promo card — in about 5 minutes (mostly video generation wait time).

### Step 1 — Paste the teaching script

On the home page, paste your teaching script into the large text area. This should be a plain coaching script written as Coach Miao would explain a fitness topic.

**Example topic:** "深蹲膝蓋內夾的原因與修正" (Why knees cave in during squats)

### Step 2 — (Optional) Add a style reference

In the **Style Reference** panel, paste a YouTube Shorts URL whose hook and pacing you want to match. The system fetches the transcript and uses it to benchmark tone and structure.

This is optional. You can skip it for the demo.

### Step 3 — Choose video length

Select **30s** (5 scenes) or **45s** (7 scenes) using the toggle. For a quick demo, use **30s**.

### Step 4 — Generate the Storyboard

Click **Generate Storyboard**.

Claude returns a complete storyboard in about 10–20 seconds. Each scene shows:
- The **narrative role** (Hook / Mistake / Correction / Takeaway / Promo)
- The **shot type** and **camera energy**
- The **voiceover line** (what Coach Miao says)
- The **on-screen text** overlay
- The **video prompt** sent to the video generator

Click **Regen** on any individual scene to re-roll just that one — the other scenes are unaffected.

### Step 5 — Generate the Voiceover

Click **Generate Voiceover**.

OpenAI TTS concatenates all voiceover lines and produces a single MP3 in about 5 seconds.

### Step 6 — Generate Video Clips

Click **Generate Clips**.

Each scene's video prompt is sent to the Seedance API. Each clip takes roughly 1–3 minutes. The UI updates in real time as clips complete. If interrupted, resume from the same page — already-generated clips are cached and won't be re-sent.

The Promo scene is handled instantly: the system generates a branded card image and converts it to MP4 — no video API call needed.

### Step 7 — (Optional) Adjust Subtitles

Use the subtitle controls to set:
- **Position** — top / centre / bottom of the screen
- **Font size** — drag the slider (default 38px)

### Step 8 — Compile the Final Video

Click **Compile Video**.

ffmpeg stitches all clips together, burns subtitles onto each clip (except the Promo card), and mixes in the voiceover. This takes about 15–30 seconds.

### Step 9 — Download

Click **Download**. The file saves as `coach_miao_video.mp4` — a 720×1280 MP4 ready for YouTube Shorts, Instagram Reels, or TikTok.

---

## Part 5 — Starting a New Project

Click **New Project** in the navigation bar. This archives the current script, storyboard, and final video into a timestamped folder and resets the pipeline for a fresh run.

Browse past archived projects at [http://localhost:3000/projects](http://localhost:3000/projects).

---

## Part 6 — Troubleshooting

### The browser shows a blank page or "cannot connect"
Both servers must be running. Check that Terminal 1 (backend) and Terminal 2 (frontend) are active and show no errors.

### "Storyboard generation failed"
Check that `ANTHROPIC_API_KEY` in `backend/.env` is correct and your account has credits. Restart the backend after editing `.env`.

### "Voiceover generation failed"
Check that `OPENAI_API_KEY` in `backend/.env` is correct. The TTS model requires a funded OpenAI account.

### "Clip generation failed" or clips time out
- Verify `SEEDANCE_API_KEY` is correct and the account is active
- To test without spending credits, set `VIDEO_PROVIDER=local` in `.env` and restart the backend — local generation takes 5–6 minutes per clip

### ffmpeg errors during Compile step
Run `ffmpeg -version` in a terminal to confirm it is installed. If not found, install it and restart your terminals.

### Changes to `.env` do not take effect
Restart the backend: `CTRL+C` then `uvicorn main:app --reload`.

---

## Part 7 — Quick Reference Card

```
BEFORE THE DEMO
  [ ] backend/.env has all 3 API keys
  [ ] pip install -r requirements.txt done
  [ ] npm install done
  [ ] ffmpeg -version works in terminal

EVERY TIME YOU START THE APP
  Terminal 1:  cd backend && uvicorn main:app --reload
  Terminal 2:  cd frontend && npm run dev
  Browser:     http://localhost:3000

PIPELINE ORDER
  1. Paste script
  2. Generate Storyboard  (~15s)
  3. Generate Voiceover   (~5s)
  4. Generate Clips       (~1-3 min per clip)
  5. Compile Video        (~20s)
  6. Download

RESET FOR NEXT RUN
  Click "New Project" in the nav bar
```

---
---

# 繁體中文

本指南將帶您完成啟動應用程式和向非技術背景觀眾示範所需的一切。請依序閱讀每個部分。

---

## 第一部分 — 開始前需要準備的東西

### 軟體環境

| 需求 | 確認指令 | 若未安裝 |
|---|---|---|
| Python 3.11 或以上 | `python --version` | [python.org](https://www.python.org/downloads/) |
| Node.js 18 或以上 | `node --version` | [nodejs.org](https://nodejs.org/) |
| ffmpeg | `ffmpeg -version` | `winget install ffmpeg`（Windows）或 `brew install ffmpeg`（Mac） |
| Git | `git --version` | [git-scm.com](https://git-scm.com/) |

### API 金鑰

您需要三組 API 金鑰。請在示範前準備好 — 申請只需幾分鐘。

| 金鑰 | 申請網址 | 用途 |
|---|---|---|
| `ANTHROPIC_API_KEY` | [console.anthropic.com](https://console.anthropic.com/) | 生成影片分鏡腳本 |
| `OPENAI_API_KEY` | [platform.openai.com/api-keys](https://platform.openai.com/api-keys) | 生成語音旁白 |
| `SEEDANCE_API_KEY` | Seedance 後台 | 生成影片片段 |

---

## 第二部分 — 第一次安裝設定

以下步驟只需執行一次。

### 步驟 1 — 下載程式碼

```bash
git clone <repo-url>
cd ai-video
```

### 步驟 2 — 建立環境設定檔

```bash
cp backend/.env.example backend/.env
```

用任何文字編輯器開啟 `backend/.env`，填入您的金鑰：

```
ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-...
VIDEO_PROVIDER=seedance
SEEDANCE_API_KEY=...
```

儲存後，**請勿將此檔案上傳到 Git** — 它包含真實的機密金鑰。

### 步驟 3 — 安裝後端套件

```bash
cd backend
pip install -r requirements.txt
```

這會安裝 FastAPI、Anthropic SDK、OpenAI SDK 及其他後端所需套件，約需一分鐘。

### 步驟 4 — 安裝前端套件

```bash
cd frontend
npm install
```

這會下載 Next.js 相關套件。只需執行一次（或在 `git pull` 後 `package.json` 有變更時再執行）。

---

## 第三部分 — 啟動應用程式

**每次要使用應用程式，都必須同時啟動兩個伺服器。** 一個是後端（AI 與影片處理引擎），另一個是前端（您在瀏覽器看到的網頁介面）。兩者需要在各自獨立的終端機視窗中同時運行。

### 終端機 1 — 啟動後端伺服器

```bash
cd backend
uvicorn main:app --reload
```

看到以下輸出表示啟動成功：

```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Application startup complete.
```

**請保持這個終端機視窗開著。** 關閉它，應用程式就會停止運作。

### 終端機 2 — 啟動前端伺服器

**重新開啟一個新的終端機視窗**（第一個繼續保持運行），執行：

```bash
cd frontend
npm run dev
```

看到以下輸出表示啟動成功：

```
  ▲ Next.js 14.2.5
  - Local:        http://localhost:3000
  - Ready in 1234ms
```

### 開啟應用程式

在瀏覽器前往 **[http://localhost:3000](http://localhost:3000)**。

> 如果看到空白頁面或錯誤訊息，請確認兩個終端機都在正常運行且沒有出現錯誤。

---

## 第四部分 — 執行示範流程

### 您即將展示的內容

您將把一段純文字的中文健身教學腳本，轉化成一支 30 秒的直式影片，包含語音旁白、字幕與品牌宣傳卡 — 整個過程約需 5 分鐘（主要是等待影片生成）。

### 步驟 1 — 貼上教學腳本

在首頁左側的大型文字框中貼上您的教學腳本。這應該是一段以苗振老師口吻撰寫的純文字健身教學內容。

**範例主題：** 「深蹲膝蓋內夾的原因與修正」

### 步驟 2 — （選填）加入風格參考

在 **Style Reference（風格參考）** 面板中，貼上一個您想參考其開場鉤子與節奏的 YouTube Shorts 網址。系統會自動抓取逐字稿，用來對標語氣與結構。

這個步驟是選填的，示範時可以略過。

### 步驟 3 — 選擇影片長度

使用切換按鈕選擇 **30 秒**（5 個場景）或 **45 秒**（7 個場景）。快速示範建議選 **30 秒**。

### 步驟 4 — 生成分鏡腳本

點擊 **Generate Storyboard（生成分鏡）**。

系統呼叫 Claude，約 10–20 秒後回傳完整分鏡腳本。每個場景會顯示：
- **敘事角色**（Hook 開場鉤子 / Mistake 錯誤示範 / Correction 修正方法 / Takeaway 重點金句 / Promo 課程宣傳）
- **鏡頭類型**與**攝影能量**
- **旁白台詞**（苗振老師說的話）
- **畫面文字**疊加
- 送往影片生成器的**視覺提示詞**

若想重新生成某個場景，點擊該場景的 **Regen** 按鈕即可 — 不影響其他場景。

### 步驟 5 — 生成語音旁白

點擊 **Generate Voiceover（生成旁白）**。

OpenAI TTS 將所有場景的旁白台詞串接，約 5 秒後生成一段完整的 MP3 音訊。

### 步驟 6 — 生成影片片段

點擊 **Generate Clips（生成片段）**。

每個場景的視覺提示詞會送往 Seedance API。每個片段約需 1–3 分鐘生成。UI 會即時更新進度。若中途中斷，重新開啟同一頁面即可繼續 — 已生成的片段會被快取，不會重複送出。

宣傳場景（最後一個場景）由系統即時生成品牌設計卡片並轉為 MP4，不需呼叫影片 API，速度很快。

### 步驟 7 — （選填）調整字幕設定

使用字幕控制面板設定：
- **位置** — 畫面頂部 / 中央 / 底部
- **字體大小** — 拖動滑桿調整（預設 38px）

### 步驟 8 — 合成最終影片

點擊 **Compile Video（合成影片）**。

ffmpeg 將所有片段串接在一起，把字幕燒錄到每個片段（宣傳卡除外），並混入語音旁白。約需 15–30 秒。

### 步驟 9 — 下載影片

點擊 **Download（下載）**。檔案儲存為 `coach_miao_video.mp4` — 720×1280 直式 MP4，可直接上傳至 YouTube Shorts、Instagram Reels 或 TikTok。

---

## 第五部分 — 開始新專案

點擊導覽列中的 **New Project（新專案）**。系統會將目前的腳本、分鏡腳本和最終影片封存至帶有時間戳記的資料夾，並重置 Pipeline 以便開始全新的製作。

可在 [http://localhost:3000/projects](http://localhost:3000/projects) 瀏覽所有過去的封存專案。

---

## 第六部分 — 問題排除

### 瀏覽器顯示空白頁面或「無法連線」
兩個伺服器都必須在運行中。請確認終端機 1（後端）和終端機 2（前端）都沒有出現錯誤。

### 「Storyboard generation failed」（分鏡生成失敗）
確認 `backend/.env` 中的 `ANTHROPIC_API_KEY` 正確，且帳戶有足夠額度。修改 `.env` 後需重啟後端。

### 「Voiceover generation failed」（旁白生成失敗）
確認 `backend/.env` 中的 `OPENAI_API_KEY` 正確。TTS 模型需要有餘額的 OpenAI 帳戶。

### 「Clip generation failed」或片段生成逾時
- 確認 `SEEDANCE_API_KEY` 正確且帳戶處於啟用狀態
- 若想在不花費額度的情況下測試，可在 `.env` 中設定 `VIDEO_PROVIDER=local` 並重啟後端 — 注意本地生成每個片段需 5–6 分鐘

### 合成影片步驟出現 ffmpeg 錯誤
在終端機執行 `ffmpeg -version` 確認已安裝。若找不到，請安裝後重新開啟終端機。

### 修改 `.env` 後設定沒有生效
需重啟後端：按 `CTRL+C` 後再執行 `uvicorn main:app --reload`。

---

## 第七部分 — 快速參考卡

示範時可剪下或截圖放在旁邊備用。

```
示範前確認清單
  [ ] backend/.env 已填入全部 3 組 API 金鑰
  [ ] pip install -r requirements.txt 已完成
  [ ] npm install 已完成
  [ ] 終端機執行 ffmpeg -version 有回應

每次啟動應用程式
  終端機 1：  cd backend && uvicorn main:app --reload
  終端機 2：  cd frontend && npm run dev
  瀏覽器：    http://localhost:3000

Pipeline 執行順序
  1. 貼上教學腳本
  2. Generate Storyboard（分鏡生成）  約 15 秒
  3. Generate Voiceover（旁白生成）   約 5 秒
  4. Generate Clips（片段生成）       每段約 1-3 分鐘
  5. Compile Video（合成影片）        約 20 秒
  6. Download（下載）

開始新一輪示範
  點擊導覽列的「New Project」
```
