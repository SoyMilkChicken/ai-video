# Requirements — Coach Miao AI Content Studio

## Milestone 1: Demo-Ready (2026-05-02)

### Functional requirements

**R1 — Script-to-storyboard**
- Accept a plain-text teaching script via textarea
- Single Claude call produces `storyboard.json` (**exactly 4 scenes, ~20s total**) and `character_card.json`
- Each scene: scene_number, duration_sec, narrative_role, voiceover, on_screen_text, visual_description, video_prompt, caption_text, image_index
- ✅ Done

**R2 — Agent-prepared reference images**
- On storyboard generation, automatically load 5 reference images from `backend/assets/reference_images/`
- Generate placeholder PNGs if real photos are missing
- Agent assigns each scene to the most thematically relevant image_id
- ✅ Done

**R3 — Video clip generation**
- For each scene, call the configured provider (Seedance primary, Kling backup)
- Pass assigned reference image as first frame
- Cache clips: skip if `clip_NNN.mp4` already exists
- Save `video_prompts.json` and `video_manifest.json`
- ⛔ Blocked on provider auth

**R4 — Subtitle burn-in and stitching**
- Burn `caption_text` into each clip as ASS subtitle overlay
- Stitch subtitle-burned clips into `final.mp4` via ffmpeg concat
- ✅ Done (pending real clips to verify)

**R5 — Download**
- `GET /pipeline/download` serves `final.mp4`
- Frontend shows prominent download button when complete
- ✅ Done

**R6 — State resume**
- `GET /pipeline/status` returns full artifact state
- Frontend restores storyboard, reference images, clip state on page reload
- ✅ Done

**R7 — Demo script content**
- Run the squat teaching script end-to-end
- Produce a watchable 30–45s vertical video that matches Coach Miao's style
- ⛔ Pending clip generation

### Non-functional requirements

**NF1 — Reliability**: Pipeline must run end-to-end without crashing on the demo machine
**NF2 — Speed**: Text pipeline (storyboard) < 30s. Clip generation is slow (~5-6 min each) and must be pre-run before demo
**NF3 — Appearance**: UI follows `style.md` — dark navy `#0b0e14`, green accent, editorial typography, no Tailwind zinc classes
**NF4 — Bilingual**: All UI strings in both EN and 中文 via the `T` translation object

### Out of scope (this milestone)

- Audio / voiceover generation
- Platform publishing (YouTube, TikTok)
- Multi-coach support
- RAG / knowledge base in active flow
- Authentication
- Queue or async job management
