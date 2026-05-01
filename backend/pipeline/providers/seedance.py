import os
import time
import requests

_DEFAULT_API_BASE = "https://api.seedanceapi.org"


def _upload_image_to_tmp(file_path: str) -> str:
    """Upload a local image to a free temporary file host and return the public URL.
    Tries multiple hosts in order. No API key needed for any of them."""
    import mimetypes

    mime_type = mimetypes.guess_type(file_path)[0] or "image/png"
    filename = os.path.basename(file_path)
    errors = []

    # --- Attempt 1: tmpfiles.org (returns JSON with url) ---
    try:
        with open(file_path, "rb") as f:
            resp = requests.post(
                "https://tmpfiles.org/api/v1/upload",
                files={"file": (filename, f, mime_type)},
                timeout=60,
            )
        print(f"[seedance] tmpfiles.org response: {resp.status_code} {resp.text[:200]}")
        if resp.status_code == 200:
            data = resp.json()
            url = data.get("data", {}).get("url", "")
            if url:
                # tmpfiles.org returns a page URL; convert to direct download
                # e.g. https://tmpfiles.org/12345/image.png -> https://tmpfiles.org/dl/12345/image.png
                direct_url = url.replace("tmpfiles.org/", "tmpfiles.org/dl/", 1)
                print(f"[seedance] Image uploaded to tmpfiles.org: {direct_url}")
                return direct_url
    except Exception as exc:
        errors.append(f"tmpfiles.org: {exc}")
        print(f"[seedance] tmpfiles.org upload failed: {exc}")

    # --- Attempt 2: catbox.moe (returns plain-text URL) ---
    try:
        with open(file_path, "rb") as f:
            resp = requests.post(
                "https://catbox.moe/user/api.php",
                data={"reqtype": "fileupload"},
                files={"fileToUpload": (filename, f, mime_type)},
                timeout=60,
            )
        print(f"[seedance] catbox.moe response: {resp.status_code} {resp.text[:200]}")
        if resp.status_code == 200:
            url = resp.text.strip()
            if url.startswith("http"):
                print(f"[seedance] Image uploaded to catbox.moe: {url}")
                return url
    except Exception as exc:
        errors.append(f"catbox.moe: {exc}")
        print(f"[seedance] catbox.moe upload failed: {exc}")

    # --- Attempt 3: 0x0.st (returns plain-text URL) ---
    try:
        with open(file_path, "rb") as f:
            resp = requests.post(
                "https://0x0.st",
                files={"file": (filename, f, mime_type)},
                timeout=60,
            )
        print(f"[seedance] 0x0.st response: {resp.status_code} {resp.text[:200]}")
        if resp.status_code == 200:
            url = resp.text.strip()
            if url.startswith("http"):
                print(f"[seedance] Image uploaded to 0x0.st: {url}")
                return url
    except Exception as exc:
        errors.append(f"0x0.st: {exc}")
        print(f"[seedance] 0x0.st upload failed: {exc}")

    raise RuntimeError(
        f"Could not upload image to any temporary host. "
        f"Errors: {'; '.join(errors) if errors else 'All hosts returned non-200 responses'}. "
        f"Ensure you have internet access."
    )

# Cache uploaded image URLs so the same file isn't uploaded multiple times
_image_url_cache: dict[str, str] = {}

def generate(
    prompt: str,
    first_frame_path: str | None,
    output_path: str,
    duration: int,
    width: int = 720,  # Ignored by v2 API, but kept for compatibility
    height: int = 1280, # Ignored by v2 API, but kept for compatibility
) -> None:
    api_key = os.environ.get("SEEDANCE_API_KEY")
    if not api_key:
        raise RuntimeError("SEEDANCE_API_KEY is not set in the environment")

    # Clean the URL to be a base URL without trailing slash or versioned path
    api_base = os.environ.get("SEEDANCE_API_URL", _DEFAULT_API_BASE)
    api_base = api_base.rstrip("/")
    # Strip any trailing /v1 or /v2 path segment (with or without trailing slash)
    for suffix in ("/v2/generate", "/v1/generate", "/v2", "/v1"):
        if api_base.endswith(suffix):
            api_base = api_base[: -len(suffix)]
            break
    api_url = f"{api_base}/v2/generate"

    # Clamp duration to valid values (5, 10, or 15)
    valid_durations = [5, 10, 15]
    clamped_duration = min(valid_durations, key=lambda d: abs(d - duration))

    payload: dict = {
        "prompt": prompt,
        "duration": clamped_duration,
        "model": os.environ.get("SEEDANCE_MODEL", "seedance-2.0-fast")
    }

    if first_frame_path:
        # Re-use cached URL if we already uploaded this exact file
        cache_key = os.path.abspath(first_frame_path)
        if cache_key in _image_url_cache:
            image_url = _image_url_cache[cache_key]
            print(f"[seedance] Reusing cached image URL: {image_url}")
        else:
            image_url = _upload_image_to_tmp(first_frame_path)
            _image_url_cache[cache_key] = image_url
        payload["images"] = [image_url]
    else:
        # aspect_ratio is text-to-video only — do NOT include when images are present
        payload["aspect_ratio"] = "9:16"

    print(f"[seedance] POST {api_url} payload keys={list(payload.keys())} duration={clamped_duration} model={payload['model']}")

    response = requests.post(
        api_url,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        json=payload,
        timeout=600,
    )
    if not response.ok:
        print(f"[seedance] Error {response.status_code}: {response.text[:500]}")
    response.raise_for_status()

    result = response.json()
    task_id = result.get("task_id")
    if not task_id and "data" in result:
        task_id = result["data"].get("task_id")

    if not task_id:
        raise RuntimeError(f"Unexpected Seedance response format (no task_id): {result}")

    # Save task_id to disk immediately so it survives crashes
    _save_task_id(task_id, output_path, prompt)
    print(f"[seedance] Task submitted: {task_id} -> {output_path}")

    video_url = _poll_job(api_base, api_key, task_id)

    video_response = requests.get(video_url, timeout=120)
    video_response.raise_for_status()
    with open(output_path, "wb") as out:
        out.write(video_response.content)


_TASKS_FILE = os.path.join(os.path.dirname(__file__), "..", "outputs", "seedance_tasks.json")


def _save_task_id(task_id: str, output_path: str, prompt: str) -> None:
    """Persist a task_id to disk so it can be recovered after a crash."""
    import json
    import os
    os.makedirs(os.path.dirname(_TASKS_FILE), exist_ok=True)
    
    tasks = []
    if os.path.exists(_TASKS_FILE):
        try:
            tasks = json.loads(open(_TASKS_FILE, encoding="utf-8").read())
        except Exception:
            tasks = []
    tasks.append({"task_id": task_id, "output_path": output_path, "prompt": prompt[:100], "status": "pending"})
    with open(_TASKS_FILE, "w", encoding="utf-8") as f:
        json.dump(tasks, f, indent=2, ensure_ascii=False)


def recover_pending_tasks() -> list[dict]:
    """Check all pending task_ids and download any completed videos.
    Returns list of {task_id, status, output_path} results."""
    import json
    if not os.path.exists(_TASKS_FILE):
        return []

    api_key = os.environ.get("SEEDANCE_API_KEY", "")
    api_base = os.environ.get("SEEDANCE_API_URL", _DEFAULT_API_BASE).rstrip("/")
    for suffix in ("/v2/generate", "/v1/generate", "/v2", "/v1"):
        if api_base.endswith(suffix):
            api_base = api_base[: -len(suffix)]
            break

    tasks = json.loads(open(_TASKS_FILE, encoding="utf-8").read())
    results = []

    for task in tasks:
        if task.get("status") == "downloaded":
            results.append(task)
            continue

        task_id = task["task_id"]
        poll_url = f"{api_base}/v2/status?task_id={task_id}"
        try:
            resp = requests.get(poll_url, headers={"Authorization": f"Bearer {api_key}"}, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            status = data.get("status", "")
            if not status and "data" in data:
                status = data["data"].get("status", "")

            if status == "SUCCESS":
                resp_data = data.get("response", [])
                if not resp_data and "data" in data:
                    resp_data = data["data"].get("response", [])
                video_url = resp_data[0] if isinstance(resp_data, list) and resp_data else resp_data
                if video_url:
                    video_resp = requests.get(video_url, timeout=120)
                    video_resp.raise_for_status()
                    with open(task["output_path"], "wb") as out:
                        out.write(video_resp.content)
                    task["status"] = "downloaded"
                    print(f"[seedance] Recovered task {task_id} -> {task['output_path']}")
            else:
                task["status"] = status or "unknown"
                print(f"[seedance] Task {task_id}: {task['status']}")
        except Exception as exc:
            task["status"] = f"error: {exc}"
            print(f"[seedance] Task {task_id} recovery failed: {exc}")
        results.append(task)

    with open(_TASKS_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    return results


def _poll_job(api_base: str, api_key: str, task_id: str, max_attempts: int = 60) -> str:
    poll_url = f"{api_base}/v2/status?task_id={task_id}"
    for _ in range(max_attempts):
        resp = requests.get(
            poll_url,
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        
        status = data.get("status", "")
        if not status and "data" in data:
            status = data["data"].get("status", "")

        if status == "SUCCESS":
            resp_data = data.get("response", [])
            if not resp_data and "data" in data:
                resp_data = data["data"].get("response", [])
                
            if resp_data and isinstance(resp_data, list):
                return resp_data[0]
            elif isinstance(resp_data, str):
                return resp_data
            else:
                raise RuntimeError(f"Seedance API returned SUCCESS but no video URL found: {data}")
                
        if status in ("FAILED", "error", "failed"):
            raise RuntimeError(f"Seedance job failed: {data.get('error', data)}")
            
        time.sleep(10)
        
    raise RuntimeError(f"Seedance job {task_id} timed out after {max_attempts * 10}s")
