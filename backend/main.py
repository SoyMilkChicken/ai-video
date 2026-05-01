import json
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from pipeline import references as references_module
from pipeline import storyboard as storyboard_module
from pipeline import video as video_module
import stitch

app = FastAPI(title="Coach Miao AI Content Studio")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

OUTPUTS = Path(__file__).parent / "outputs"
OUTPUTS.mkdir(exist_ok=True)
app.mount("/media", StaticFiles(directory=str(OUTPUTS)), name="media")

PROJECTS_DIR = Path(__file__).parent / "projects"
PROJECTS_DIR.mkdir(exist_ok=True)
app.mount("/archive", StaticFiles(directory=str(PROJECTS_DIR)), name="archive")


@app.post("/pipeline/storyboard")
async def run_storyboard(script: str = Form(...), style_reference: str = Form(default=""), mode: str = Form(default="short")):
    if not script.strip():
        raise HTTPException(status_code=400, detail="script is required")

    # Save script
    (OUTPUTS / "input_script.txt").write_text(script.strip(), encoding="utf-8")
    if style_reference.strip():
        (OUTPUTS / "style_reference.txt").write_text(style_reference.strip(), encoding="utf-8")

    try:
        prepared_refs = references_module.prepare_for_project()
        scenes, card = storyboard_module.run(script.strip(), prepared_refs, style_reference=style_reference.strip(), mode=mode)
        return {
            "success": True,
            "scenes": scenes,
            "character_card": card,
            "scene_count": len(scenes),
            "reference_images": [
                {
                    **ref,
                    "url": f"/media/images/{ref['filename']}",
                }
                for ref in prepared_refs
            ],
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


from pydantic import BaseModel
from typing import List, Any

class EditStoryboardRequest(BaseModel):
    scenes: List[Any]

@app.post("/pipeline/storyboard/edit")
async def edit_storyboard(req: EditStoryboardRequest):
    try:
        (OUTPUTS / "storyboard.json").write_text(
            json.dumps(req.scenes, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        return {"success": True, "scene_count": len(req.scenes)}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/pipeline/video")
async def run_video():
    storyboard_path = OUTPUTS / "storyboard.json"
    if not storyboard_path.exists():
        raise HTTPException(
            status_code=400,
            detail="storyboard.json not found - run /pipeline/storyboard first",
        )

    images_dir = OUTPUTS / "images"
    image_paths = sorted(str(p) for p in images_dir.glob("image_*")) if images_dir.exists() else []

    scenes = json.loads(storyboard_path.read_text(encoding="utf-8"))
    provider = os.getenv("VIDEO_PROVIDER", "seedance")

    try:
        clips = video_module.run(scenes, image_paths=image_paths, provider=provider)
        cached = sum(1 for c in clips if c["status"] == "cached")
        generated = sum(1 for c in clips if c["status"] == "generated")
        return {"success": True, "clips": clips, "cached": cached, "generated": generated}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/pipeline/video/scene/{scene_number}")
async def regenerate_scene(scene_number: int):
    storyboard_path = OUTPUTS / "storyboard.json"
    if not storyboard_path.exists():
        raise HTTPException(status_code=400, detail="storyboard.json not found")

    images_dir = OUTPUTS / "images"
    image_paths = sorted(str(p) for p in images_dir.glob("image_*")) if images_dir.exists() else []
    provider = os.getenv("VIDEO_PROVIDER", "seedance")

    try:
        record = video_module.regenerate_scene(scene_number, image_paths=image_paths, provider=provider)
        return {"success": True, "clip": record}
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


class SubtitleConfigRequest(BaseModel):
    position: str = "bottom"
    font_size: int = 38

@app.post("/pipeline/subtitle-config")
async def save_subtitle_config(req: SubtitleConfigRequest):
    if req.position not in ("top", "center", "bottom"):
        raise HTTPException(status_code=400, detail="position must be top, center, or bottom")
    if not (10 <= req.font_size <= 80):
        raise HTTPException(status_code=400, detail="font_size must be between 10 and 80")
    cfg = {"position": req.position, "font_size": req.font_size}
    (OUTPUTS / "subtitle_config.json").write_text(
        json.dumps(cfg, indent=2), encoding="utf-8"
    )
    return {"success": True, **cfg}


@app.post("/tools/youtube-transcript")
async def fetch_youtube_transcript(url: str = Form(...)):
    import re
    patterns = [
        r"(?:v=|youtu\.be/|shorts/)([A-Za-z0-9_-]{11})",
    ]
    video_id = None
    for pat in patterns:
        m = re.search(pat, url)
        if m:
            video_id = m.group(1)
            break
    if not video_id:
        raise HTTPException(status_code=400, detail="Could not extract video ID from URL")

    try:
        from youtube_transcript_api import YouTubeTranscriptApi
        segments = YouTubeTranscriptApi.get_transcript(video_id, languages=["zh-Hant", "zh-Hans", "zh", "en"])
        transcript = " ".join(s["text"] for s in segments)
        return {"success": True, "transcript": transcript, "video_id": video_id}
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Could not fetch transcript: {exc}")


@app.post("/pipeline/voiceover")
async def run_voiceover(voice: str = Form(default="onyx")):
    storyboard_path = OUTPUTS / "storyboard.json"
    if not storyboard_path.exists():
        raise HTTPException(status_code=400, detail="storyboard.json not found - run /pipeline/storyboard first")

    scenes = json.loads(storyboard_path.read_text(encoding="utf-8"))

    try:
        from pipeline import tts as tts_module
        audio_path = tts_module.run(scenes, voice=voice)
        return {"success": True, "audio_path": audio_path}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/pipeline/stitch")
async def run_stitch():
    if not (OUTPUTS / "video_manifest.json").exists():
        raise HTTPException(
            status_code=400,
            detail="video_manifest.json not found - run /pipeline/video first",
        )
    try:
        stitch.run_from_manifest()
        return {"success": True, "output": str(OUTPUTS / "final.mp4")}
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/pipeline/download")
async def download_video():
    final_path = OUTPUTS / "final.mp4"
    if not final_path.exists():
        raise HTTPException(status_code=404, detail="final.mp4 not found - run /pipeline/stitch first")
    return FileResponse(str(final_path), media_type="video/mp4", filename="coach_miao_video.mp4")


@app.post("/upload/reference-images")
async def upload_reference_images(files: list[UploadFile] = File(...)):
    """Upload real reference images (from NanoBanana etc.) to replace placeholders."""
    images_dir = OUTPUTS / "images"
    images_dir.mkdir(parents=True, exist_ok=True)

    # Clear old images
    for old in images_dir.glob("image_*"):
        old.unlink()

    saved = []
    for i, file in enumerate(files):
        ext = Path(file.filename or "image.png").suffix or ".png"
        dst = images_dir / f"image_{i:03d}{ext}"
        content = await file.read()
        dst.write_bytes(content)
        saved.append({"id": i, "filename": dst.name, "url": f"/media/images/{dst.name}", "label": f"Reference {i+1}"})

    return {"success": True, "uploaded": len(saved), "images": saved}


@app.post("/upload/clips")
async def upload_clips(files: list[UploadFile] = File(...)):
    """Upload manually generated video clips (from Grok etc.) to the clips folder."""
    clips_dir = OUTPUTS / "clips"
    clips_dir.mkdir(parents=True, exist_ok=True)

    saved = []
    for i, file in enumerate(files):
        scene_num = i + 1
        dst = clips_dir / f"clip_{scene_num:03d}.mp4"
        content = await file.read()
        dst.write_bytes(content)
        saved.append({"scene_number": scene_num, "status": "uploaded", "clip_path": str(dst)})

    # Write a video manifest so the stitch step works
    manifest = {"provider": "manual", "clips": saved}
    (OUTPUTS / "video_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    return {"success": True, "uploaded": len(saved), "clips": saved}


@app.post("/pipeline/clear")
async def clear_pipeline():
    """Archive the current outputs into a timestamped project folder, then clear outputs."""
    import shutil
    import datetime
    
    # 1. Archive the current project if it has a script or final video
    if (OUTPUTS / "input_script.txt").exists() or (OUTPUTS / "final.mp4").exists():
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        projects_dir = Path(__file__).parent / "projects"
        projects_dir.mkdir(exist_ok=True)
        
        project_path = projects_dir / timestamp
        project_path.mkdir(exist_ok=True)
        
        # Copy important files to the archive
        for name in ["storyboard.json", "input_script.txt", "final.mp4"]:
            src = OUTPUTS / name
            if src.exists():
                shutil.copy2(src, project_path / name)
                
    # 2. Clear current outputs
    cleared = []
    for name in ["storyboard.json", "character_card.json", "input_script.txt",
                 "style_reference.txt", "video_manifest.json", "video_prompts.json",
                 "final.mp4", "seedance_tasks.json"]:
        p = OUTPUTS / name
        if p.exists():
            p.unlink()
            cleared.append(name)
            
    for folder in ["clips", "images", "subs", "audio"]:
        d = OUTPUTS / folder
        if d.exists():
            shutil.rmtree(d)
            d.mkdir(exist_ok=True)
            cleared.append(f"{folder}/")
            
    return {"success": True, "cleared": cleared}


@app.get("/projects")
async def list_projects():
    """List all archived past works."""
    projects_dir = Path(__file__).parent / "projects"
    if not projects_dir.exists():
        return {"projects": []}
        
    projects = []
    for d in sorted(projects_dir.iterdir(), reverse=True):
        if not d.is_dir():
            continue
            
        script = "No script"
        script_file = d / "input_script.txt"
        if script_file.exists():
            script = script_file.read_text(encoding="utf-8")[:100] + "..."
            
        has_video = (d / "final.mp4").exists()
        
        projects.append({
            "id": d.name,
            "timestamp": d.name,
            "preview_text": script,
            "has_video": has_video
        })
        
    return {"projects": projects}



@app.get("/pipeline/status")
async def pipeline_status():
    def exists(name: str) -> bool:
        return (OUTPUTS / name).exists()

    images_dir = OUTPUTS / "images"
    image_files = sorted(p.name for p in images_dir.glob("image_*")) if images_dir.exists() else []

    clips_dir = OUTPUTS / "clips"
    clip_count = len(list(clips_dir.glob("*.mp4"))) if clips_dir.exists() else 0

    manifest_clips: list[dict] = []
    if exists("video_manifest.json"):
        raw = json.loads((OUTPUTS / "video_manifest.json").read_text(encoding="utf-8"))
        manifest_clips = raw.get("clips", raw) if isinstance(raw, dict) else raw
    cached_count = sum(1 for c in manifest_clips if c.get("status") == "cached")

    def read_json(name: str):
        try:
            return json.loads((OUTPUTS / name).read_text(encoding="utf-8"))
        except Exception:
            return None

    def read_text(name: str):
        try:
            return (OUTPUTS / name).read_text(encoding="utf-8")
        except Exception:
            return None

    prepared_refs = [
        {
            **ref,
            "url": f"/media/images/{ref['filename']}",
        }
        for ref in references_module.list_prepared()
    ]

    voiceover_path = OUTPUTS / "audio" / "voiceover.mp3"

    return {
        "input_script": exists("input_script.txt"),
        "input_script_text": read_text("input_script.txt"),
        "images": image_files,
        "image_count": len(image_files),
        "reference_images": prepared_refs,
        "character_card": exists("character_card.json"),
        "storyboard": exists("storyboard.json"),
        "video_prompts": exists("video_prompts.json"),
        "video_manifest": exists("video_manifest.json"),
        "voiceover": voiceover_path.exists(),
        "final_video": exists("final.mp4"),
        "clip_count": clip_count,
        "clip_cached": cached_count,
        "manifest_clips": manifest_clips,
        "character_card_data": read_json("character_card.json"),
        "storyboard_data": read_json("storyboard.json"),
    }
