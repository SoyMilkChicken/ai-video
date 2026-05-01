import os
import requests


def generate(
    prompt: str,
    first_frame_path: str | None,
    output_path: str,
    duration: int,
    width: int = 720,
    height: int = 1280,
) -> None:
    api_key = os.environ.get("LOCAL_VIDEO_API_KEY")
    if not api_key:
        raise RuntimeError("LOCAL_VIDEO_API_KEY is not set in the environment")

    api_url = os.environ.get("LOCAL_VIDEO_API_URL", "http://122.117.202.81:9000/generate")

    data = {
        "prompt": prompt,
        "width": str(width),
        "height": str(height),
        "duration": str(duration),
    }
    files: dict = {}
    if first_frame_path:
        files["image"] = open(first_frame_path, "rb")

    try:
        response = requests.post(
            api_url,
            headers={"X-API-Key": api_key},
            data=data,
            files=files or None,
            timeout=600,
        )
        response.raise_for_status()
    finally:
        for f in files.values():
            f.close()

    with open(output_path, "wb") as out:
        out.write(response.content)
