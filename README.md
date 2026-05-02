# Coach Miao AI Content Studio

An AI-powered video production pipeline for fitness education content. Takes a plain-text teaching script and produces a downloadable short-form vertical video (30 or 45 seconds) complete with voiceover, subtitles, and a branded promo card — no manual editing required.

Built for Coach Miao (苗振老師), a fitness educator specialising in biomechanics.

---

## Pipeline Overview

```
[Teaching Script]
        │
        ▼
[Storyboard Generator]  ←  Claude API (claude-sonnet-4-20250514)
        │                   Generates 5 or 7 scenes with shot types,
        │                   voiceover lines, and video prompts
        ▼
[TTS Voiceover]         ←  OpenAI TTS
        │                   Concatenates scene voiceovers into a single MP3
        ▼
[Video Clip Generator]  ←  Seedance / Kling / ComfyUI LTX
        │                   One API call per scene; clips cached on disk
        │                   Promo scene auto-generates a branded PNG card
        ▼
[Video Stitcher]        ←  ffmpeg
        │                   Burns subtitles, mixes voiceover audio,
        │                   concatenates all clips into one MP4
        ▼
[final.mp4]  (30s or 45s, 720×1280, downloadable)
```

---

## Key Features

- **30s / 45s mode** — 5-scene short format or 7-scene long format, selectable in the UI
- **Locked character persona** — 3D biomechanics skeleton (骷髏人), consistent across every clip
- **Director-level storyboard** — Claude generates shot types, camera energy hints, emotional arc, and visual metaphors; not just a list of descriptions
- **Single-clip regeneration** — re-roll any individual scene without re-running the whole pipeline
- **TTS voiceover** — auto-generated MP3 mixed into the final video
- **Subtitle customisation** — position (top / centre / bottom) and font size configurable in the UI
- **YouTube style reference** — paste a YouTube URL; the transcript is fetched and used to match hook pacing and tone
- **Project archive** — each pipeline run is archived with its script and final video; accessible from the Projects page
- **Resume on refresh** — the UI restores pipeline state from `/pipeline/status` without re-running any steps

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 14, React 18, Tailwind CSS, TypeScript |
| Backend API | FastAPI (Python 3.11+), Uvicorn |
| AI — Storyboard | Anthropic Claude (`claude-sonnet-4-20250514`) |
| AI — Voiceover | OpenAI TTS (`tts-1`, `onyx` voice by default) |
| Video — Primary | Seedance API |
| Video — Backup | Kling 3.0 via fal.ai |
| Video — Dev/Test | ComfyUI LTX local proxy |
| Promo Card | Pillow (PIL) — renders a 720×1280 PNG, encoded to MP4 via ffmpeg |
| Stitching | ffmpeg CLI |
| YouTube Transcript | `youtube-transcript-api` |

---

## Repository Structure

```
ai-video/
├── backend/
│   ├── main.py                    # FastAPI app, all endpoints
│   ├── stitch.py                  # ffmpeg stitching logic
│   ├── requirements.txt
│   ├── .env.example               # ← copy to .env and fill in keys
│   ├── assets/
│   │   └── reference_images/      # Curated reference images for scene assignment
│   ├── outputs/                   # Runtime artifacts (gitignored)
│   │   ├── input_script.txt
│   │   ├── storyboard.json
│   │   ├── character_card.json
│   │   ├── video_manifest.json
│   │   ├── audio/voiceover.mp3
│   │   ├── clips/                 # Per-scene MP4 clips
│   │   └── final.mp4
│   ├── projects/                  # Archived past runs (gitignored)
│   └── pipeline/
│       ├── storyboard.py          # Claude storyboard generation
│       ├── video.py               # Clip generation + manifest
│       ├── tts.py                 # OpenAI TTS voiceover
│       ├── promo_card.py          # Pillow promo card renderer
│       ├── references.py          # Reference image preparation
│       └── providers/
│           ├── seedance.py
│           ├── kling.py
│           └── local.py
└── frontend/
    ├── src/app/
    │   ├── page.tsx               # Main pipeline UI
    │   └── projects/page.tsx      # Project archive browser
    ├── package.json
    └── tailwind.config.ts
```

---

## Prerequisites

- **Python 3.11+**
- **Node.js 18+**
- **ffmpeg** installed and available on `PATH`
  - Windows: `winget install ffmpeg` or download from [ffmpeg.org](https://ffmpeg.org)
  - macOS: `brew install ffmpeg`
  - Linux: `apt install ffmpeg`

---

## Setup

### 1. Clone and configure environment

```bash
git clone <repo-url>
cd ai-video

# Copy the example env file and fill in your API keys
cp backend/.env.example backend/.env
```

Open `backend/.env` and set:

| Variable | Required | Description |
|---|---|---|
| `ANTHROPIC_API_KEY` | Yes | Claude API key for storyboard generation |
| `OPENAI_API_KEY` | Yes | OpenAI key for TTS voiceover |
| `VIDEO_PROVIDER` | Yes | `seedance` / `kling` / `local` |
| `SEEDANCE_API_KEY` | If using Seedance | Seedance video generation key |
| `FAL_API_KEY` | If using Kling | fal.ai key |
| `LOCAL_VIDEO_API_KEY` | If using local | ComfyUI LTX proxy key |
| `TTS_VOICE` | No | Default `onyx`; options: alloy, echo, fable, onyx, nova, shimmer |

### 2. Install backend dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 3. Install frontend dependencies

```bash
cd frontend
npm install
```

---

## Running Locally

Open two terminals:

**Terminal 1 — Backend**
```bash
cd backend
uvicorn main:app --reload
# API runs at http://localhost:8000
```

**Terminal 2 — Frontend**
```bash
cd frontend
npm run dev
# UI runs at http://localhost:3000
```

---

## Using the Pipeline

1. **Paste your teaching script** into the script textarea on the home page
2. *(Optional)* Paste a YouTube Shorts URL in the Style Reference panel — the transcript is fetched and used to benchmark pacing and hook structure
3. Select **30s** or **45s** mode
4. Click **Generate Storyboard** — Claude returns 5 or 7 scenes with shot types, voiceover lines, emotional arcs, and video prompts
5. Review the storyboard; click **Regen** on any scene to regenerate that clip individually
6. Click **Generate Voiceover** — OpenAI TTS produces `audio/voiceover.mp3`
7. Click **Generate Clips** — each scene is sent to the video provider; clips are cached so interrupted runs resume automatically
8. Adjust subtitle position and font size if needed
9. Click **Compile Video** — ffmpeg stitches clips, burns subtitles, and mixes audio into `final.mp4`
10. Click **Download** to save the finished video

---

## API Endpoints

| Method | Path | Description |
|---|---|---|
| `POST` | `/pipeline/storyboard` | Generate storyboard from script (`script`, `style_reference`, `mode` form fields) |
| `POST` | `/pipeline/storyboard/edit` | Save manual edits to `storyboard.json` |
| `POST` | `/pipeline/voiceover` | Generate TTS voiceover MP3 (`voice` form field) |
| `POST` | `/pipeline/video` | Generate all video clips from storyboard |
| `POST` | `/pipeline/video/scene/{n}` | Regenerate a single clip by scene number |
| `POST` | `/pipeline/subtitle-config` | Save subtitle position and font size |
| `POST` | `/pipeline/stitch` | Stitch clips + audio into `final.mp4` |
| `GET` | `/pipeline/download` | Download `final.mp4` |
| `GET` | `/pipeline/status` | Full artifact status (used for UI resume on refresh) |
| `POST` | `/pipeline/clear` | Archive current project and reset outputs |
| `POST` | `/tools/youtube-transcript` | Fetch transcript from a YouTube URL |
| `POST` | `/upload/reference-images` | Upload custom reference images |
| `POST` | `/upload/clips` | Upload manually generated clips for stitching |
| `GET` | `/projects` | List all archived projects |

Static files are served at `/media/...` (outputs) and `/archive/...` (archived projects).

---

## Video Provider Notes

### Seedance (recommended for demo)
- Supports clip durations of **5, 10, or 15 seconds only** — the storyboard generator enforces this
- Set `VIDEO_PROVIDER=seedance` and provide `SEEDANCE_API_KEY`

### Kling via fal.ai (backup)
- Set `VIDEO_PROVIDER=kling` and provide `FAL_API_KEY`
- Ensure your fal.ai account has the Kling model enabled

### Local / ComfyUI LTX (development)
- Set `VIDEO_PROVIDER=local`
- A 5-second clip takes approximately **5–6 minutes** to generate
- Do not leave video testing to the last day

---

## Scene Structure

### 30s Mode (5 scenes)

| Scene | Role | Duration |
|---|---|---|
| 1 | Hook | 5s |
| 2 | Mistake | 5s |
| 3 | Correction | 10s |
| 4 | Takeaway | 5s |
| 5 | Promo | 5s |

### 45s Mode (7 scenes)

| Scene | Role | Duration |
|---|---|---|
| 1 | Hook | 5s |
| 2 | Mistake | 10s |
| 3 | Consequence | 5s |
| 4 | Mechanism | 5s |
| 5 | Correction | 10s |
| 6 | Takeaway | 5s |
| 7 | Promo | 5s |

The Promo scene is auto-generated as a branded card (Pillow PNG → ffmpeg MP4) and skips the video API entirely.

---

## Environment Variable Reference

See [`backend/.env.example`](backend/.env.example) for the full annotated list.

---

## What This Project Does NOT Do

- No RAG / knowledge base integration (handled by a partner team)
- No audio sync or lip-sync
- No social media publishing — output is a downloadable MP4
- No A/B testing or analytics
- No multi-character scenes (one persona throughout)
