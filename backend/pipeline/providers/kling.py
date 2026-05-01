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
    api_key = os.environ.get("FAL_API_KEY")
    if not api_key:
        raise RuntimeError("FAL_API_KEY is not set in the environment")

    os.environ["FAL_KEY"] = api_key

    try:
        import fal_client
    except ImportError:
        raise RuntimeError("fal-client is not installed. Run: pip install fal-client")

    kwargs: dict = {
        "prompt": prompt,
        "duration": str(duration),
        "aspect_ratio": "9:16",
    }

    # User requested to use pure text-to-video to avoid the 'teleporting' issue
    # caused by forcing the same reference image on every clip.
    result = fal_client.subscribe(
        "fal-ai/kling-video/v3/standard/text-to-video",
        arguments=kwargs,
    )

    video_url = result["video"]["url"]
    response = requests.get(video_url, timeout=120)
    response.raise_for_status()
    with open(output_path, "wb") as out:
        out.write(response.content)
