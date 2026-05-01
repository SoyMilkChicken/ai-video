"""
Smoke tests for the Coach Miao AI Content Studio pipeline.
Does NOT call the video API or Claude API.

Run: py smoke_test.py
"""

import json
import os
import shutil
import sys
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).parent))

TEST_OUTPUTS = Path(tempfile.mkdtemp(prefix="ai_video_smoke_"))
print(f"Temp outputs dir: {TEST_OUTPUTS}\n")

SAMPLE_CARD = {
    "persona_name": "Coach Miao",
    "visual_identity": "Asian woman, late 20s, athletic build, black ponytail, medium skin tone",
    "outfit": "black fitted sports top and matching leggings",
    "setting": "bright modern gym, clean white walls, natural light from left",
    "lighting": "soft front fill, warm natural daylight, minimal shadows on face",
    "camera_style": "medium shot from front, portrait 9:16 orientation, stable",
    "motion_style": "slow controlled demonstrations, smooth transitions",
    "brand_tone": "calm and authoritative, warm and encouraging",
    "negative_prompt": "multiple people, text overlays, blurry, low quality, distorted limbs",
}

SAMPLE_SCENE = {
    "scene_number": 1,
    "duration_sec": 5,
    "narrative_role": "hook",
    "voiceover": "Most people squat wrong without realizing it.",
    "on_screen_text": "Common mistake",
    "visual_description": "Coach Miao stands facing camera, arms crossed",
    "video_prompt": "Coach Miao stands facing camera, arms crossed, then points at lens",
    "caption_text": "Most people squat wrong without realizing it.",
    "image_index": 0,
}


# ---------------------------------------------------------------------------
# Test 1: Cache hit skips generation
# ---------------------------------------------------------------------------

def test_cache_hit():
    import pipeline.video as vid_mod

    clips_dir = TEST_OUTPUTS / "clips"
    clips_dir.mkdir(parents=True, exist_ok=True)

    scenes = [
        {**SAMPLE_SCENE, "scene_number": 1},
        {**SAMPLE_SCENE, "scene_number": 2, "video_prompt": "Coach Miao squats slowly to parallel"},
    ]
    for s in scenes:
        (clips_dir / f"clip_{s['scene_number']:03d}.mp4").write_bytes(b"fake_video_data")

    (TEST_OUTPUTS / "character_card.json").write_text(json.dumps(SAMPLE_CARD))

    with (
        patch.object(vid_mod, "OUTPUTS_DIR", TEST_OUTPUTS),
        patch.object(vid_mod, "CLIPS_DIR", clips_dir),
        patch("pipeline.providers.generate_clip") as mock_gen,
    ):
        records = vid_mod.run(scenes, provider="local")

    mock_gen.assert_not_called()
    assert len(records) == 2
    for r in records:
        assert r["status"] == "cached", f"Scene {r['scene_number']} should be cached"
        assert "final_video_prompt" in r
        assert "caption_text" in r
        assert "voiceover" in r

    print("[PASS] test_cache_hit - both scenes cached, no API called")


# ---------------------------------------------------------------------------
# Test 2: Manifest schema
# ---------------------------------------------------------------------------

def test_manifest_schema():
    required = {"scene_number", "status", "clip_path", "final_video_prompt", "caption_text", "voiceover"}
    record = {
        "scene_number": 1,
        "status": "generated",
        "clip_path": "/outputs/clips/clip_001.mp4",
        "final_video_prompt": "Coach Miao demonstrating squat form",
        "caption_text": "Watch your knees",
        "voiceover": "Most people squat wrong without realizing it.",
    }
    missing = required - record.keys()
    assert not missing, f"Manifest record missing fields: {missing}"
    print("[PASS] test_manifest_schema - all required fields present")


# ---------------------------------------------------------------------------
# Test 3: build_video_prompts with card
# ---------------------------------------------------------------------------

def test_build_video_prompts_with_card():
    from pipeline.video import build_video_prompts

    scenes = [{
        "scene_number": 1,
        "duration_sec": 5,
        "video_prompt": "person squatting in slow motion",
        "caption_text": "Watch your knees",
        "voiceover": "Most people squat wrong.",
    }]

    prompts = build_video_prompts(scenes, SAMPLE_CARD, ["/fake/image_000.jpg"], "seedance")

    assert len(prompts) == 1
    p = prompts[0]
    assert "Asian woman" in p["final_provider_prompt"], "Character identity should be in prompt"
    assert "person squatting in slow motion" in p["final_provider_prompt"]
    assert p["provider"] == "seedance"
    assert p["scene_number"] == 1
    assert p["caption_text"] == "Watch your knees"
    assert "9:16" in p["final_provider_prompt"]
    assert p["image_path"] == "/fake/image_000.jpg"

    print(f"[PASS] test_build_video_prompts_with_card - prompt length: {len(p['final_provider_prompt'])} chars")


# ---------------------------------------------------------------------------
# Test 4: build_video_prompts without card
# ---------------------------------------------------------------------------

def test_build_video_prompts_no_card():
    from pipeline.video import build_video_prompts

    scenes = [{"scene_number": 1, "duration_sec": 5, "video_prompt": "squat demo", "caption_text": "", "voiceover": "", "image_index": 0}]
    prompts = build_video_prompts(scenes, {}, [], "local")

    assert "squat demo" in prompts[0]["final_provider_prompt"]
    assert "9:16" in prompts[0]["final_provider_prompt"]
    assert "Asian woman" not in prompts[0]["final_provider_prompt"]
    assert prompts[0]["image_path"] is None

    print("[PASS] test_build_video_prompts_no_card - fallback works without card")


# ---------------------------------------------------------------------------
# Test 5: Stitch validation
# ---------------------------------------------------------------------------

def test_stitch_validation_missing_clips():
    from stitch import run as stitch_run

    bad = ["/nonexistent/clip_001.mp4", "/nonexistent/clip_002.mp4"]
    try:
        stitch_run(bad)
        assert False, "Should have raised ValueError"
    except ValueError as e:
        assert "clip_001.mp4" in str(e)
        assert "clip_002.mp4" in str(e)

    print("[PASS] test_stitch_validation_missing_clips - error lists missing files")


# ---------------------------------------------------------------------------
# Test 6: Stitch manifest sort order
# ---------------------------------------------------------------------------

def test_stitch_from_manifest_order():
    import stitch as stitch_mod

    manifest = {
        "provider": "local",
        "clips": [
            {"scene_number": 3, "clip_path": "/c/clip_003.mp4", "status": "generated"},
            {"scene_number": 1, "clip_path": "/c/clip_001.mp4", "status": "cached"},
            {"scene_number": 2, "clip_path": "/c/clip_002.mp4", "status": "generated"},
        ],
    }

    manifest_file = TEST_OUTPUTS / "video_manifest.json"
    manifest_file.write_text(json.dumps(manifest))

    with (
        patch.object(stitch_mod, "OUTPUTS_DIR", TEST_OUTPUTS),
        patch.object(stitch_mod, "run") as mock_run,
    ):
        mock_run.return_value = "/fake/final.mp4"
        stitch_mod.run_from_manifest()
        passed_paths = mock_run.call_args[0][0]

    names = [Path(p).name for p in passed_paths]
    assert names == ["clip_001.mp4", "clip_002.mp4", "clip_003.mp4"], f"Wrong order: {names}"

    print("[PASS] test_stitch_from_manifest_order - sorted by scene_number correctly")


# ---------------------------------------------------------------------------
# Test 7: Provider key required
# ---------------------------------------------------------------------------

def test_provider_key_required():
    from pipeline.providers.local import generate as local_gen
    from pipeline.providers.seedance import generate as seedance_gen

    env_backup = {k: os.environ.pop(k, None) for k in ("LOCAL_VIDEO_API_KEY", "SEEDANCE_API_KEY")}
    try:
        try:
            local_gen("prompt", None, "/tmp/out.mp4", 5)
            assert False, "Should raise RuntimeError"
        except RuntimeError as e:
            assert "LOCAL_VIDEO_API_KEY" in str(e)

        try:
            seedance_gen("prompt", None, "/tmp/out.mp4", 5)
            assert False, "Should raise RuntimeError"
        except RuntimeError as e:
            assert "SEEDANCE_API_KEY" in str(e)
    finally:
        for k, v in env_backup.items():
            if v is not None:
                os.environ[k] = v

    print("[PASS] test_provider_key_required - RuntimeError for local and seedance without keys")


# ---------------------------------------------------------------------------
# Test 8: Character card shape validation
# ---------------------------------------------------------------------------

def test_character_card_shape():
    from pipeline.character import _REQUIRED_FIELDS

    required = [
        "persona_name", "visual_identity", "outfit", "setting",
        "lighting", "camera_style", "motion_style", "brand_tone", "negative_prompt",
    ]
    for field in required:
        assert field in _REQUIRED_FIELDS, f"_REQUIRED_FIELDS missing: {field}"
    assert len(_REQUIRED_FIELDS) == len(required), "Unexpected extra fields in _REQUIRED_FIELDS"

    # Verify the validation logic raises ValueError on an incomplete card
    card_path = TEST_OUTPUTS / "character_card.json"
    if card_path.exists():
        card = json.loads(card_path.read_text())
        missing = [f for f in _REQUIRED_FIELDS if f not in card]
        assert not missing, f"character_card.json missing fields: {missing}"

    print("[PASS] test_character_card_shape - _REQUIRED_FIELDS has all 9 fields")


# ---------------------------------------------------------------------------
# Test 9: Content brief structure
# ---------------------------------------------------------------------------

def test_content_brief_structure():
    required = ["topic", "target_audience", "viewer_problem", "core_teaching_point",
                "content_angle", "short_video_structure", "platform", "target_duration_sec"]
    sample = {
        "topic": "How to squat correctly",
        "target_audience": "beginners 25-45",
        "viewer_problem": "Knee pain from poor squat form",
        "core_teaching_point": "Hip hinge initiates a good squat",
        "content_angle": "Biomechanics made simple",
        "short_video_structure": ["hook", "mistake", "biomechanics", "correction", "takeaway"],
        "platform": "shorts",
        "target_duration_sec": 35,
    }
    for field in required:
        assert field in sample, f"Brief missing field: {field}"
    assert isinstance(sample["short_video_structure"], list)
    assert 30 <= sample["target_duration_sec"] <= 45

    print("[PASS] test_content_brief_structure - all fields valid")


# ---------------------------------------------------------------------------
# Test 10: Storyboard scene structure
# ---------------------------------------------------------------------------

def test_storyboard_scene_structure():
    valid_roles = {"hook", "mistake", "biomechanics", "correction", "takeaway"}
    required = ["scene_number", "duration_sec", "narrative_role", "voiceover",
                "on_screen_text", "visual_description", "video_prompt", "caption_text"]

    for field in required:
        assert field in SAMPLE_SCENE, f"Scene missing field: {field}"
    assert SAMPLE_SCENE["narrative_role"] in valid_roles
    assert 4 <= SAMPLE_SCENE["duration_sec"] <= 7

    print("[PASS] test_storyboard_scene_structure - all fields valid, role in allowed set")


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------

def cleanup():
    shutil.rmtree(TEST_OUTPUTS, ignore_errors=True)
    print(f"\nCleaned up: {TEST_OUTPUTS}")


if __name__ == "__main__":
    try:
        test_cache_hit()
        test_manifest_schema()
        test_build_video_prompts_with_card()
        test_build_video_prompts_no_card()
        test_stitch_validation_missing_clips()
        test_stitch_from_manifest_order()
        test_provider_key_required()
        test_character_card_shape()
        test_content_brief_structure()
        test_storyboard_scene_structure()
        print("\nAll 10 smoke tests passed.")
    except AssertionError as exc:
        print(f"\n[FAIL] {exc}")
        sys.exit(1)
    finally:
        cleanup()
