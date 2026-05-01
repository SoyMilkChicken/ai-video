# CLAUDE.md

## Project Overview

AI content generation pipeline for a fitness coach client (Demo: 5/2).
Takes a pre-written product script as direct input → generates content strategy → structured video script with per-shot prompts → generates video clips → stitches clips into a 30–60 sec video.

We are responsible for the **AI content generation pipeline only**. Do NOT touch the RAG layer — that belongs to a partner team.

---

## Tech Stack

- **Frontend**: Next.js + Tailwind
- **AI Pipeline**: Claude API (`claude-sonnet-4-20250514`)
- **Video Generation (Dev/Test)**: ComfyUI LTX 2.3 local proxy API (see below)
- **Video Generation (Demo Day)**: Kling 3.0 via fal.ai
- **Video Stitching**: ffmpeg (CLI) or MoviePy (Python)
- **Backend**: FastAPI or Next.js API routes
- **Deploy**: Vercel free plan or ngrok local tunnel

---

## Commands

```bash
# Install dependencies
npm install

# Run dev server
npm run dev

# Run backend (if FastAPI)
uvicorn main:app --reload

# Stitch video clips
ffmpeg -f concat -safe 0 -i filelist.txt -c copy output.mp4

# Test local video API (curl)
curl -X POST "http://122.117.202.81:9000/generate" \
  -H "X-API-Key: YOUR_LOCAL_VIDEO_API_KEY" \
  -F "image=@./first_frame.png" \
  -F "width=720" \
  -F "height=1280" \
  -F "duration=5" \
  -F "prompt=YOUR_PROMPT_HERE" \
  --output result.mp4
```

---

## Pipeline Architecture

```
[Product Script Input] → [Strategy Module] → [Script Module] → [Character Card]
                                                                      ↓
                                            [Video Generation]
                                            Dev/Test → ComfyUI LTX local API
                                            Demo Day → Kling 3.0 via fal.ai
                                                                      ↓
                                                  [Video Stitching (ffmpeg)]
                                                                      ↓
                                                  [Demo Interface + Download]
```

Input is a plain product script — no JSON parsing, no database connection, no RAG needed.
Each module is independent. Do not couple modules — each one saves its output before passing to the next.

---

## Local Video API (Dev & Test)

**Endpoint**: `http://122.117.202.81:9000/generate`
**Method**: POST (multipart/form-data)
**Auth**: `X-API-Key: YOUR_LOCAL_VIDEO_API_KEY`

| Field | Description |
|---|---|
| `image` | First frame image file (e.g. `first_frame.png`) |
| `prompt` | Video content description |
| `width` | Video width (e.g. `720`) |
| `height` | Video height (e.g. `1280`) |
| `duration` | Duration in seconds (default `5`) |
| Output | `.mp4` file |

**Python example**:
```python
import requests

API_URL = "http://122.117.202.81:9000/generate"
API_KEY = "YOUR_LOCAL_VIDEO_API_KEY"

with open("./first_frame.png", "rb") as image_file:
    response = requests.post(
        API_URL,
        headers={"X-API-Key": API_KEY},
        data={"prompt": YOUR_PROMPT, "width": 720, "height": 1280, "duration": 5},
        files={"image": image_file}
    )

with open("result.mp4", "wb") as f:
    f.write(response.content)
```

> A 5-sec clip takes ~5–6 min to generate. Plan test time accordingly — do not leave video testing to the last day.

---

## Module Responsibilities

| Module | Owner | Output |
|---|---|---|
| Strategy planning (Claude API call) | Developer A | Content angles, hook, CTA, structure |
| Script generation (Claude API call) | Developer A | Hook→Pain→Solution→Example→CTA per shot |
| Character card | Candidate C | Character appearance + style description |
| Video generation | Developer A | 6–8 video clips |
| Video stitching | Developer A | Single MP4 (30–60 sec) |
| Demo UI | Candidate B | Step-by-step progress + final preview |

---

## Key Constraints

- **Input is a product script** — fed directly into the pipeline, no database or JSON connection needed
- Output video: **30–60 seconds max** (6–8 clips × 5–7 sec each)
- **No lip sync or audio sync** — clips can be silent or have background music
- **One character persona throughout** — no multi-character scenes
- **No platform publishing** — downloadable MP4 is the final output
- Use **local API for all dev and testing**, switch to Kling only on demo day

---

## API Keys

- Local video API key lives in backend/.env only — do not commit it or duplicate it elsewhere
- Use the core developer's key for Claude API calls
- Do not commit any API keys to the repo

---

## Demo Day Checklist (5/2 EOD)

- [ ] Full flow runs end-to-end: Script Input → Strategy → Shot Scripts → Video → Download
- [ ] Switch video generation to Kling 3.0 via fal.ai before demo
- [ ] Demo uses a real Coach Miao topic (e.g. "Deep squat for beginners — general audience")
- [ ] Final video is 30–60 sec, watchable, matches client brand style
- [ ] UI is clean enough for a non-technical client to understand without explanation
- [ ] Each developer submits a written summary: what was completed, blockers hit, next steps

---

## What NOT to Do

- Do not build any JSON parser or database connector — input is a plain script
- Do not connect to the partner's RAG system — that is out of scope
- Do not use Runway or Veo 3 — local API for dev, Kling 3.0 for demo only
- Do not build A/B testing or performance feedback — post-MVP
- Do not add audio sync or lip-sync logic
- Do not over-engineer — this is a 4-day demo, not a production system
- Do not leave video generation testing to the last day — the local API is slow

---

## Current Active Demo Flow

For the current Saturday demo, ignore the simulated knowledge base / topic discovery path.

Active flow:
1. User pastes a manual teaching script
2. `/pipeline/storyboard` generates `storyboard.json` and `character_card.json`
3. Agent prepares a curated reference image set from `backend/assets/reference_images/`
4. Frontend shows storyboard + prepared references for review
5. `/pipeline/video` generates per-scene image-to-video clips using the assigned `image_index`
6. `/pipeline/stitch` compiles the final MP4

Primary reusable artifacts:
- `backend/outputs/input_script.txt`
- `backend/outputs/character_card.json`
- `backend/outputs/storyboard.json`
- `backend/outputs/images/`
- `backend/outputs/video_prompts.json`
- `backend/outputs/video_manifest.json`
- `backend/outputs/final.mp4`

Notes:
- Frontend no longer requires manual image upload in the intended flow.
- Prepared reference images are served from backend `/media/images/...`.
- Refresh/resume should restore storyboard, prepared references, and clip state from `/pipeline/status`.

---

## Session Log

**This is a standing rule — no reminder needed.**

At the start of every session: read the latest log entry below and resume from there.
At the end of every session: append a new entry, always, without being asked.
Format: `### YYYY-MM-DD — what was done — blockers hit — next step`

### 2026-04-29 — CLAUDE.md created and audited — none — begin pipeline scaffolding
### 2026-04-29 — Full pipeline scaffolded: FastAPI backend (strategy.py, script.py, video.py, stitch.py, main.py) + Next.js frontend (4-step UI with progress states) — none — next: install deps, set ANTHROPIC_API_KEY in backend/.env, smoke-test strategy endpoint with a sample Coach Miao script, then test local video API with a first-frame image
### 2026-04-29 — Pipeline reliability pass: clip caching (skip-if-exists), structured clip records returned by video.run(), video_manifest.json saved after generation, stitch validates clips before ffmpeg, stitch reads manifest sorted by shot_number, /pipeline/status reports all artifact states + clip filenames, LOCAL_VIDEO_API_KEY now hard-fails if unset (no hardcoded fallback), .env.example updated — none — next: set backend/.env with real ANTHROPIC_API_KEY + LOCAL_VIDEO_API_KEY, run uvicorn, POST /pipeline/strategy with a real Coach Miao script to verify end-to-end text steps; pre-generate clips before demo day
### 2026-04-29 — Persona consistency pass: new character.py module generates character_card.json (persona_name, visual_identity, outfit, setting, lighting, camera_style, motion_style, brand_tone, negative_prompt) from strategy via Claude; script.py now calls character.run() first and injects card into shot generation prompt; video.py builds full final_video_prompt (card + action + constraints) via build_final_prompt() and sends that to API instead of raw visual_prompt; manifest now stores both visual_prompt and final_video_prompt per clip for debugging; /pipeline/script returns both shots and character_card; /pipeline/status reports character_card_json — none — next: run full text pipeline (strategy -> script) with real Coach Miao topic to verify card + shots output; inspect manifest final_video_prompts before first real video run; pre-generate all clips before demo day
### 2026-04-29 — Bug fix + frontend sync: fixed breaking change in frontend runScript() which expected flat array but backend now returns {shots, character_card}; added CharacterCard interface and state; character card now displayed in UI after Step 2; ClipSummary shows cached vs generated count; ShotData type updated with character_note; anthropic SDK bumped to >=0.40.0 for claude-sonnet-4-20250514 support; all 8 smoke tests still pass — none — next: pip install -r requirements.txt, uvicorn main:app --reload, npm run dev, run full pipeline with real Coach Miao script to smoke-test end-to-end text steps; then pre-generate all clips before demo day
### 2026-04-29 — Cleanup pass: removed real API key from CLAUDE.md (3 occurrences replaced with YOUR_LOCAL_VIDEO_API_KEY); updated API Keys note to point to backend/.env; replaced em dash in all Python print/raise/HTTPException strings with plain hyphen to fix Windows cp1252 console mojibake; replaced non-ASCII glyphs (check/spinner/cross/circle) and ellipsis/middle-dot in page.tsx with ASCII equivalents; added useEffect resume on page load that calls GET /pipeline/status and unlocks steps + restores character card + clip count without re-running any pipeline step; all 8 smoke tests pass with clean output — none — next: run full end-to-end text pipeline to validate strategy+script output, then pre-generate clips before demo day
### 2026-04-29 — Frontend direction pass: full page.tsx redesign for "AI content employee supervised by Coach Miao" framing; zinc/emerald editorial palette; header with status strip (tone changes per pipeline state); knowledge base panel (5 selectable topics each auto-filling a content brief); brief textarea (pre-filled, editable) with "Approve brief" primary action; content formats row (Shorts active, YouTube/Threads/X shown as Planned); two-column layout (supervisor context left, pipeline execution right); pipeline steps show status badge + conditional action buttons; download button is the most prominent element when ready; character card in right column; file input always mounted for stable ref; resume useEffect preserved; build passes clean (4.44 kB page) — none — next: npm run dev to verify live render, then run strategy+script to verify full pipeline with new brief-first flow
### 2026-04-30 — Manual script + images pipeline: removed KB/topic picker from active flow; storyboard.py rewritten as single Claude call (script + image_count -> {character_card, scenes} in one response, saves both JSONs); video.py updated to use per-scene image_index from storyboard (build_video_prompts now takes image_paths list); main.py /pipeline/storyboard now accepts multipart (script form field + 1-5 image files), saves input_script.txt + outputs/images/image_NNN.ext; /pipeline/video reads saved images automatically (no file upload needed); /pipeline/status reports input_script, images[], image_count; frontend redesigned: script textarea + image upload with previews/thumbnails, 3-step pipeline (storyboard -> clips -> compile), image index shown per scene in storyboard view; smoke tests all 10 passing — none — next: start uvicorn + npm run dev, paste squat script, upload 3-5 images, generate storyboard, inspect outputs/storyboard.json and outputs/character_card.json, then generate clips with VIDEO_PROVIDER=seedance
### 2026-04-30 — Product-line architecture pass: added backend/knowledge_base/ (5 markdown files: squat_biomechanics, common_mistakes, correction_cues, safety_reminders, coach_miao_tone); added pipeline/brief.py (reads KB + topic -> content_brief.json); evolved shots into storyboard via pipeline/storyboard.py (scene_number, duration_sec, narrative_role, voiceover, on_screen_text, visual_description, video_prompt, caption_text); added provider abstraction layer (pipeline/providers/__init__.py, local.py, kling.py, seedance.py) with VIDEO_PROVIDER env var; refactored video.py to use provider interface + save video_prompts.json; updated character.py to accept brief dict (lazy anthropic import); updated main.py with new endpoints (/pipeline/brief, /pipeline/storyboard replacing /strategy and /script); stitch.py handles both new {provider,clips:[]} and legacy flat-list manifest formats; updated .env.example with SEEDANCE_API_KEY + VIDEO_PROVIDER; full page.tsx redesign (topic chips -> brief -> storyboard scenes with role colors + voiceover + visual desc -> pipeline steps -> character card; dark zinc-950 / stone-100 / emerald accent); smoke tests updated to 10 tests (all passing) — none — next: set ANTHROPIC_API_KEY in backend/.env, run uvicorn + npm run dev, POST /pipeline/brief with topic "How to squat correctly" to verify knowledge-base-to-brief flow, then /pipeline/storyboard to inspect scenes and character card; pre-generate all clips before demo day using VIDEO_PROVIDER=local
### 2026-04-30 — Reference-image agent prep pass: added `backend/assets/reference_images/manifest.json` + README + `pipeline/references.py`; active storyboard flow now prepares curated skeleton references automatically instead of relying on user-uploaded images; `main.py` mounts `/media` and returns `reference_images` + `manifest_clips` in `/pipeline/status`; `page.tsx` now shows prepared references and restores clip state after refresh; frontend build passes; storyboard generation for the squat script works end-to-end — blockers hit: Seedance default endpoint failed DNS lookup, and Kling via fal.ai reached provider code but returned `401 Unauthorized` while requesting `https://rest.fal.ai/storage/auth/token?storage_type=fal-cdn-v3`, which strongly suggests an invalid/missing/unloaded `FAL_API_KEY` or wrong fal account/project credentials — next: verify `backend/.env` has a valid `FAL_API_KEY`, restart uvicorn, confirm fal auth with a minimal test, or switch to the local provider if fal credentials are unavailable
### 2026-05-01 — Major feature session: (1) Storyboard schema upgraded with shot_type/camera_movement/emotional_intent/transition_type fields; video.py auto-injects cinematography prefix into Seedance prompts; fixed "6 scenes" bug → 4 scenes enforced. (2) references.py fully stubbed out — text-to-video mode, no reference images needed; storyboard crash on empty references fixed. (3) Single-clip regeneration: regenerate_scene() in video.py + POST /pipeline/video/scene/{n} + Regen button per scene in UI. (4) Subtitle customization: position (top/center/bottom) + font size slider, stored in subtitle_config.json, read by stitch step; subtitle clear-edit bug fixed (or fallback now respects empty string). (5) YouTube transcript auto-fill: youtube-transcript-api + POST /tools/youtube-transcript + URL input in style reference panel. (6) OpenAI TTS voiceover: pipeline/tts.py generates single mp3 from all scene voiceovers; stitch auto-mixes if audio/voiceover.mp3 exists; Step 2.5 in pipeline UI; OPENAI_API_KEY added to .env. (7) 5th promo scene added (Hook→Mistake→Correction→Takeaway→Promo); narrative_role "promo" added everywhere; CTA moved from scene 4 to scene 5; memory updated. (8) VIDEO_PROVIDER fixed from kling → seedance in .env. (9) Director brain major upgrade: _SYSTEM prompt rewritten as veteran director persona with 5 principles; inter-scene emotional arc (curiosity→embarrassment→relief→confidence→motivation); Kling→Seedance references fixed. (10) Visual metaphor rule added: every abstract concept must have a concrete visual metaphor (brake disc, yin-yang, electrical current); text card rule; camera = energy hint not command; negative prompt suffix on every video_prompt. (11) 30s/45s duration mode: toggle in UI, mode param passed to storyboard, 5-scene vs 7-scene templates with Seedance-valid durations (5/10/15s only). (12) Promo card generator: pipeline/promo_card.py draws 720x1280 PNG with Pillow (gold on black, course name, bullets, CTA box), ffmpeg encodes to MP4; video.py routes promo scenes to card generator, skipping Seedance. (13) Promo subtitle bug fixed: narrative_role==promo scenes skip subtitle burning entirely in stitch. (14) Projects page: New Project button calls /pipeline/clear then redirects to /. (15) Correction scene: MS/FS not ECU, gym background not dark studio — next: smoke test full pipeline end-to-end with real squat script before demo; pip install openai youtube-transcript-api; add OPENAI_API_KEY to backend/.env
