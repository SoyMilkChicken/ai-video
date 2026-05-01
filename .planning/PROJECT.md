# Coach Miao AI Content Studio

## What this is

An AI content production pipeline for fitness coach 苗老師 (Coach Miao). Given a teaching script, the system generates a structured storyboard, assigns reference images per scene, generates image-to-video clips via a pluggable provider (Seedance / Kling / local), burns in subtitles, and stitches the final vertical MP4 for download.

The product is framed as an **AI content employee supervised by the coach** — the human role is script author and reviewer, not asset operator.

## Demo deadline

**2026-05-02 EOD** — live demo to fitness coach client.

## Stack

| Layer | Tech |
|---|---|
| Frontend | Next.js 14 + CSS token design system (dark navy `#0b0e14`, green accent) |
| Backend | FastAPI (Python), uvicorn |
| AI | Claude `claude-sonnet-4-20250514` — single call for storyboard + character card |
| Video (primary) | Seedance API (`SEEDANCE_API_KEY`) |
| Video (backup) | Kling 3.0 via fal.ai (`FAL_API_KEY`) |
| Stitching | ffmpeg with ASS subtitle burn-in |
| Reference images | Curated local library at `backend/assets/reference_images/` |

## Active workflow

```
User pastes script
      ↓
POST /pipeline/storyboard  (Claude: script → storyboard.json + character_card.json)
      ↓
Agent prepares reference images from local library → outputs/images/
      ↓
User reviews storyboard + reference set
      ↓
POST /pipeline/video  (Seedance/Kling: per-scene image-to-video)
      ↓
POST /pipeline/stitch  (ffmpeg: clips + subtitle burn-in → final.mp4)
      ↓
GET /pipeline/download
```

## Key constraints

- No RAG, no database, no auth, no queue
- No audio sync or lip sync
- One character (3D biomechanics skeleton) throughout
- Output: 30–45 sec vertical 9:16 MP4, downloadable only
- Clip caching: skip generation if clip file already exists
- `VIDEO_PROVIDER` env var selects provider (seedance | kling | local)

## Artifacts

```
backend/outputs/
  input_script.txt
  character_card.json
  storyboard.json
  video_prompts.json
  video_manifest.json
  images/         ← reference images prepared by agent
  clips/          ← generated mp4 clips
  subs/           ← subtitle-burned clips
  final.mp4
```

## Team

- Developer A (this session): backend pipeline, video generation, provider integration
- Candidate B: demo UI
- Candidate C: character card (locked — 3D biomechanics skeleton)

## What works today

- Full text pipeline (script → storyboard → character card) ✓
- Provider abstraction layer (seedance / kling / local) ✓
- Clip caching and manifest ✓
- Subtitle burn-in via ASS ✓
- Reference image library with placeholder generation ✓
- 10 smoke tests passing ✓
- Bilingual UI (EN/中文) ✓

## What is blocked

- **Video generation**: Seedance DNS failure on last run. Kling returned 401 (FAL_API_KEY issue). Provider credentials need verification before clips can be generated.
