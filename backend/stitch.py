import json
import os
import subprocess
import tempfile
from pathlib import Path

import shutil

OUTPUTS_DIR = Path(__file__).parent / "outputs"

def get_ffmpeg_path():
    path = shutil.which("ffmpeg")
    if path:
        return path
    # Fallback for when winget installed it but terminal hasn't restarted
    localappdata = os.environ.get("LOCALAPPDATA", "C:\\Users\\stanf\\AppData\\Local")
    fallback = Path(localappdata) / "Microsoft" / "WinGet" / "Packages" / "Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe" / "ffmpeg-8.1-full_build" / "bin" / "ffmpeg.exe"
    return str(fallback) if fallback.exists() else "ffmpeg"

FFMPEG_CMD = get_ffmpeg_path()


def run(clip_paths: list[str]) -> str:
    if not clip_paths:
        raise ValueError("No clips to stitch")

    missing = [p for p in clip_paths if not Path(p).exists()]
    if missing:
        raise ValueError(f"Cannot stitch - missing clips: {missing}")

    final_path = str(OUTPUTS_DIR / "final.mp4")

    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as f:
        for path in clip_paths:
            abs_path = os.path.abspath(path).replace("\\", "/")
            f.write(f"file '{abs_path}'\n")
        filelist = f.name

    try:
        result = subprocess.run(
            [FFMPEG_CMD, "-y", "-f", "concat", "-safe", "0", "-i", filelist, "-c", "copy", final_path],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            raise RuntimeError(f"ffmpeg failed:\n{result.stderr}")
    finally:
        os.unlink(filelist)

    return final_path


_POSITION_ALIGNMENT = {"top": 8, "center": 5, "bottom": 2}
_POSITION_MARGIN_V  = {"top": 60,  "center": 0,  "bottom": 120}


def add_subtitles(
    input_path: str,
    caption: str,
    output_path: str,
    font_size: int = 38,
    position: str = "bottom",
) -> None:
    if not caption.strip():
        import shutil
        shutil.copy2(input_path, output_path)
        return

    alignment = _POSITION_ALIGNMENT.get(position, 2)
    margin_v   = _POSITION_MARGIN_V.get(position, 120)

    # Strip newlines and quotes; keep spaces for readability
    clean_caption = caption.replace("\r", "").replace("\n", " ").replace("'", "").replace(":", "")

    # Chunk to avoid going off-screen (~15 chars per line)
    chunk_size = 15
    lines = []
    for i in range(0, len(clean_caption), chunk_size):
        lines.append(clean_caption[i:i+chunk_size])

    ass_text = "\\N".join(lines)
    ass_content = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Microsoft YaHei,{font_size},&H00FFFFFF,&H000000FF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,3,12,0,{alignment},20,20,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:30.00,Default,,0,0,0,,{ass_text}
"""
    
    # Save ASS in the same directory as output
    ass_path = str(Path(output_path).with_suffix(".ass"))
    with open(ass_path, "w", encoding="utf-8") as f:
        f.write(ass_content)

    # Extract basename to avoid absolute path escaping hell with Windows drive colons
    ass_basename = os.path.basename(ass_path)
    ass_dir = os.path.dirname(ass_path)

    cmd = [
        FFMPEG_CMD, "-y", "-i", input_path,
        "-vf", f"ass='{ass_basename}'",
        "-c:a", "copy",
        output_path
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=ass_dir)
        if result.returncode != 0:
            print(f"Subtitle error: {result.stderr}")
            import shutil
            shutil.copy2(input_path, output_path)
    finally:
        if os.path.exists(ass_path):
            os.unlink(ass_path)


def run_from_manifest() -> str:
    manifest_path = OUTPUTS_DIR / "video_manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError("video_manifest.json not found - run the video generation step first")

    raw = json.loads(manifest_path.read_text(encoding="utf-8"))
    clips = raw.get("clips", raw) if isinstance(raw, dict) else raw

    ordered = sorted(clips, key=lambda c: c.get("scene_number", c.get("shot_number", 0)))
    
    # Load storyboard to get the live edited captions (bypassing the video cache)
    storyboard_path = OUTPUTS_DIR / "storyboard.json"
    scenes = []
    if storyboard_path.exists():
        scenes = json.loads(storyboard_path.read_text(encoding="utf-8"))
    scene_by_num = {s.get("scene_number", i+1): s for i, s in enumerate(scenes)}
    
    # Load subtitle config if present
    sub_cfg_path = OUTPUTS_DIR / "subtitle_config.json"
    sub_cfg: dict = {}
    if sub_cfg_path.exists():
        try:
            sub_cfg = json.loads(sub_cfg_path.read_text(encoding="utf-8"))
        except Exception:
            pass
    font_size = int(sub_cfg.get("font_size", 38))
    position  = sub_cfg.get("position", "bottom")

    subs_dir = OUTPUTS_DIR / "subs"
    subs_dir.mkdir(exist_ok=True)

    final_clip_paths = []
    for i, clip in enumerate(ordered):
        clip_path = clip["clip_path"]
        if not Path(clip_path).exists():
            raise FileNotFoundError(f"Missing video clip: {clip_path}")

        scene_num = clip.get("scene_number", clip.get("shot_number", i+1))
        scene = scene_by_num.get(scene_num, {})

        # Promo card already has baked-in text — never burn subtitles over it
        if scene.get("narrative_role") == "promo":
            import shutil as _s
            out_path = str(subs_dir / f"sub_{i:03d}.mp4")
            _s.copy2(clip_path, out_path)
            final_clip_paths.append(out_path)
            continue

        # Prefer storyboard caption (respects user edits); fall back to clip record
        # only when the storyboard has no entry at all (None), not when it's ""
        storyboard_caption = scene.get("caption_text")
        caption = storyboard_caption if storyboard_caption is not None else clip.get("caption_text", "")

        out_path = str(subs_dir / f"sub_{i:03d}.mp4")

        add_subtitles(clip_path, caption, out_path, font_size=font_size, position=position)
        final_clip_paths.append(out_path)
    
    final_path = run(final_clip_paths)

    # Auto-mix voiceover if it was generated
    audio_path = OUTPUTS_DIR / "audio" / "voiceover.mp3"
    if audio_path.exists():
        temp_path = str(OUTPUTS_DIR / "final_voiced.mp4")
        _mix_audio(final_path, str(audio_path), temp_path)
        import shutil as _shutil
        _shutil.move(temp_path, final_path)
        print("[stitch] Voiceover mixed into final video")

    return final_path


def _mix_audio(video_path: str, audio_path: str, output_path: str) -> None:
    cmd = [
        FFMPEG_CMD, "-y",
        "-i", video_path,
        "-i", audio_path,
        "-c:v", "copy",
        "-c:a", "aac",
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-shortest",
        output_path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"Audio mix failed:\n{result.stderr}")
