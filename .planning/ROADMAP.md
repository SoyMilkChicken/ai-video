# Roadmap — Coach Miao AI Content Studio

## Milestone 1: Demo-Ready — 2026-05-02

### Phase 1 — Fix video provider auth
**Goal**: At least one provider (Seedance or Kling) successfully generates a single test clip.

Tasks:
- Verify `SEEDANCE_API_URL` resolves correctly (last run: DNS failure)
- Test Seedance with a minimal curl/Python call outside the pipeline
- If Seedance fails: verify `FAL_API_KEY` is valid (last run: 401 on Kling)
- Test Kling with a minimal fal_client call
- Confirm whichever provider works, set `VIDEO_PROVIDER` accordingly in `.env`
- Generate 1 test clip end-to-end through the UI

Acceptance: Single clip saved to `outputs/clips/clip_001.mp4` with visible content.

---

### Phase 2 — Generate all demo clips
**Goal**: All 4 clips generated and cached for the squat demo script.

Structure: Hook → Mistake → Correction → Takeaway (~20s total, 4 scenes × 5s each)

Tasks:
- Run full storyboard generation for the squat script
- Inspect `storyboard.json` — verify 4 scenes, image assignments, voiceovers
- Trigger `/pipeline/video` — generate 4 clips (~20 min total)
- Verify each clip file is non-empty and playable

Acceptance: All 4 clip files exist, `video_manifest.json` shows all scenes as `generated` or `cached`.

---

### Phase 3 — Stitch and verify final video
**Goal**: Watchable 30–45s final.mp4 with subtitles, ready to download.

Tasks:
- Run `/pipeline/stitch`
- Verify subtitle timing and legibility on each scene
- Check total duration is 30–45s
- Download and play on demo machine
- Fix any subtitle encoding issues (Chinese characters in ASS file)

Acceptance: `final.mp4` plays end-to-end, subtitles readable, duration correct.

---

### Phase 4 — Demo run-through
**Goal**: Clean demo from blank UI to downloaded MP4 in < 5 min (excluding clip generation which is pre-cached).

Tasks:
- Clear `outputs/` (use `/pipeline/clear` endpoint)
- Run full flow once: paste script → Generate storyboard → Generate clips (all cached, instant) → Compile → Download
- Verify UI shows storyboard + reference images correctly
- Verify bilingual toggle works
- Brief any team members on the demo flow

Acceptance: Full demo flow works in < 5 min with no errors or confusing UI states.

---

## Milestone 2: Post-Demo (Future)

- Real reference photos of Coach Miao replace placeholder PNGs
- Audio/voiceover generation (ElevenLabs or similar)
- Multi-script batch production
- Platform publishing (direct upload to YouTube Shorts / TikTok)
- Analytics: view counts, engagement feedback loop
- Multi-coach support
