# Project State

## Current milestone
Milestone 1 — Demo-Ready (2026-05-02)

## Current phase
Milestone 1 COMPLETE — pipeline fully working end-to-end

## Last known status
- Text pipeline: ✅ working
- Reference image library: ✅ working
- Video generation: ✅ FIXED — provider auth resolved, clips generating successfully
- Video editing: ✅ working
- Stitch + subtitles: ✅ working
- Frontend: ✅ fully functional, bilingual, CSS token design system

## Blockers
None.

## Decisions log
- **4 clips only** — token budget constraint. Structure: Hook → Mistake → Correction → Takeaway (~20s total). Do NOT expand to 6-7 scenes.
- Character is 3D biomechanics skeleton (locked by Candidate C)
- Kling uses text-to-video (not image-to-video) to avoid teleporting artifacts
- Seedance uploads reference image to temp host, passes URL in payload
- Subtitle format: ASS (Advanced SubStation Alpha) for pixel-level control on 720x1280
- Memory files in `~/.claude/projects/D--Important-Code-AI-Video/memory/` are stale — need update

## Next action
Phase 3: stitch + verify final.mp4, then Phase 4 demo run-through.
