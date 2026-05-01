import json
import os
from pathlib import Path

from .providers import generate_clip as _generate_clip
from .promo_card import generate as _generate_promo_card

OUTPUTS_DIR = Path(__file__).parent.parent / "outputs"
CLIPS_DIR = OUTPUTS_DIR / "clips"

_SHOT_LABELS: dict[str, str] = {
    "FS":     "Full shot",
    "MS":     "Medium shot",
    "MCU":    "Medium close-up",
    "CU":     "Close-up",
    "ECU":    "Extreme close-up",
    "Insert": "Detail insert shot",
    "POV":    "POV shot",
}

_CAM_LABELS: dict[str, str] = {
    "static":         "static locked shot",
    "slow_dolly_in":  "slow dolly-in",
    "slow_dolly_out": "slow dolly-out",
    "pan":            "camera pan",
    "tilt_up":        "tilt up",
    "tilt_down":      "tilt down",
    "tracking":       "tracking shot",
    "handheld":       "handheld camera",
    "orbit":          "orbital camera move",
}


def _build_char_prefix(card: dict) -> str:
    parts = [card.get("visual_identity", ""), card.get("outfit", "")]
    return ", ".join(p for p in parts if p)


def _build_cinematography_prefix(scene: dict) -> str:
    shot = _SHOT_LABELS.get(scene.get("shot_type", ""), "")
    cam  = _CAM_LABELS.get(scene.get("camera_movement", ""), "")
    parts = [p for p in [shot, cam] if p]
    return ", ".join(parts)


def build_video_prompts(
    scenes: list[dict],
    card: dict,
    image_paths: list[str],
    provider: str,
) -> list[dict]:
    char_prefix = _build_char_prefix(card)
    prompts = []
    for scene in scenes:
        scene_num = scene.get("scene_number", scene.get("shot_number", 0))
        raw = scene.get("video_prompt", scene.get("visual_prompt", ""))
        cine_prefix = _build_cinematography_prefix(scene)

        parts = [p for p in [cine_prefix, char_prefix, raw, "Vertical 9:16 format."] if p]
        final = " ".join(parts)

        image_index = scene.get("image_index", 0)
        if image_paths:
            image_index = min(image_index, len(image_paths) - 1)
            image_path = image_paths[image_index]
        else:
            image_path = None

        prompts.append({
            "scene_number": scene_num,
            "narrative_role": scene.get("narrative_role", ""),
            "provider": provider,
            "duration_sec": scene.get("duration_sec", 5),
            "shot_type": scene.get("shot_type", ""),
            "camera_movement": scene.get("camera_movement", ""),
            "emotional_intent": scene.get("emotional_intent", ""),
            "transition_type": scene.get("transition_type", "cut"),
            "raw_storyboard_prompt": raw,
            "final_provider_prompt": final,
            "caption_text": scene.get("caption_text", scene.get("on_screen_text", "")),
            "voiceover": scene.get("voiceover", ""),
            "on_screen_text": scene.get("on_screen_text", ""),
            "image_index": image_index,
            "image_path": image_path,
        })
    return prompts


def run(
    scenes: list[dict],
    image_paths: list[str] | None = None,
    provider: str | None = None,
) -> list[dict]:
    if provider is None:
        provider = os.getenv("VIDEO_PROVIDER", "kling")

    if image_paths is None:
        images_dir = OUTPUTS_DIR / "images"
        if images_dir.exists():
            image_paths = sorted(str(p) for p in images_dir.glob("image_*"))
        else:
            image_paths = []

    card_path = OUTPUTS_DIR / "character_card.json"
    card = json.loads(card_path.read_text(encoding="utf-8")) if card_path.exists() else {}

    CLIPS_DIR.mkdir(parents=True, exist_ok=True)

    video_prompts = build_video_prompts(scenes, card, image_paths, provider)
    (OUTPUTS_DIR / "video_prompts.json").write_text(
        json.dumps(video_prompts, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # Limit how many clips to generate (set MAX_CLIPS=1 in .env for testing)
    max_clips = int(os.getenv("MAX_CLIPS", "0"))
    if max_clips > 0:
        video_prompts = video_prompts[:max_clips]
        print(f"[video] MAX_CLIPS={max_clips} -- only generating {len(video_prompts)} clip(s)")

    clip_records = []
    for vp in video_prompts:
        scene_num = vp["scene_number"]
        clip_path = CLIPS_DIR / f"clip_{scene_num:03d}.mp4"

        if clip_path.exists():
            clip_records.append({
                "scene_number": scene_num,
                "status": "cached",
                "clip_path": str(clip_path),
                "final_video_prompt": vp["final_provider_prompt"],
                "caption_text": vp["caption_text"],
                "voiceover": vp["voiceover"],
                "image_index": vp["image_index"],
                "image_path": vp["image_path"],
            })
            continue

        if vp["narrative_role"] == "promo":
            from stitch import FFMPEG_CMD
            _generate_promo_card(vp, str(clip_path), ffmpeg_cmd=FFMPEG_CMD)
        else:
            _generate_clip(
                provider=provider,
                prompt=vp["final_provider_prompt"],
                first_frame_path=vp["image_path"],
                output_path=str(clip_path),
                duration=vp["duration_sec"],
            )

        clip_records.append({
            "scene_number": scene_num,
            "status": "generated",
            "clip_path": str(clip_path),
            "final_video_prompt": vp["final_provider_prompt"],
            "caption_text": vp["caption_text"],
            "voiceover": vp["voiceover"],
            "image_index": vp["image_index"],
            "image_path": vp["image_path"],
        })

    manifest = {"provider": provider, "clips": clip_records}
    (OUTPUTS_DIR / "video_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    return clip_records


def regenerate_scene(
    scene_number: int,
    image_paths: list[str] | None = None,
    provider: str | None = None,
) -> dict:
    """Regenerate a single clip without touching other clips. Updates manifest in-place."""
    if provider is None:
        provider = os.getenv("VIDEO_PROVIDER", "seedance")

    if image_paths is None:
        images_dir = OUTPUTS_DIR / "images"
        image_paths = sorted(str(p) for p in images_dir.glob("image_*")) if images_dir.exists() else []

    storyboard_path = OUTPUTS_DIR / "storyboard.json"
    if not storyboard_path.exists():
        raise FileNotFoundError("storyboard.json not found")

    scenes = json.loads(storyboard_path.read_text(encoding="utf-8"))
    scene = next((s for s in scenes if s.get("scene_number") == scene_number), None)
    if scene is None:
        raise ValueError(f"Scene {scene_number} not found in storyboard")

    card_path = OUTPUTS_DIR / "character_card.json"
    card = json.loads(card_path.read_text(encoding="utf-8")) if card_path.exists() else {}

    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    clip_path = CLIPS_DIR / f"clip_{scene_number:03d}.mp4"
    if clip_path.exists():
        clip_path.unlink()

    vp = build_video_prompts([scene], card, image_paths, provider)[0]

    if scene.get("narrative_role") == "promo":
        from stitch import FFMPEG_CMD
        _generate_promo_card(vp, str(clip_path), ffmpeg_cmd=FFMPEG_CMD)
    else:
        _generate_clip(
            provider=provider,
            prompt=vp["final_provider_prompt"],
            first_frame_path=vp["image_path"],
            output_path=str(clip_path),
            duration=vp["duration_sec"],
        )

    new_record = {
        "scene_number": scene_number,
        "status": "generated",
        "clip_path": str(clip_path),
        "final_video_prompt": vp["final_provider_prompt"],
        "caption_text": vp["caption_text"],
        "voiceover": vp["voiceover"],
        "image_index": vp["image_index"],
        "image_path": vp["image_path"],
    }

    manifest_path = OUTPUTS_DIR / "video_manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        clips = manifest.get("clips", [])
        clips = [c for c in clips if c.get("scene_number") != scene_number]
        clips.append(new_record)
        clips.sort(key=lambda c: c.get("scene_number", 0))
        manifest["clips"] = clips
        manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    return new_record
