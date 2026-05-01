"""Reference image library — the AI agent picks from this curated set per scene.

The user does not upload images. The backend prepares 3-5 reference images
automatically from `backend/assets/reference_images/`, generating placeholder
PNGs if real photos are missing.
"""

import json
import shutil
from pathlib import Path

ASSETS_DIR = Path(__file__).parent.parent / "assets" / "reference_images"
MANIFEST_PATH = ASSETS_DIR / "manifest.json"
OUTPUTS_DIR = Path(__file__).parent.parent / "outputs"
PROJECT_IMAGES_DIR = OUTPUTS_DIR / "images"


def load_manifest() -> list[dict]:
    """Read the reference image manifest. Disabled for text-to-video."""
    return []


def ensure_placeholders() -> None:
    """Disabled for text-to-video pipeline."""
    return


_PALETTE = [
    (28, 32, 36),    # near-black
    (36, 40, 50),    # cool slate
    (52, 36, 36),    # warm dark (mistake -> red tint)
    (32, 50, 40),    # green tint (correction)
    (40, 38, 32),    # warm beige (takeaway)
    (36, 32, 44),    # violet
]


def _make_placeholder(path: Path, label: str, idx: int) -> None:
    from PIL import Image, ImageDraw, ImageFont

    width, height = 720, 1280
    bg = _PALETTE[idx % len(_PALETTE)]
    img = Image.new("RGB", (width, height), bg)
    draw = ImageDraw.Draw(img)

    try:
        font_big = ImageFont.truetype("arial.ttf", 220)
        font_small = ImageFont.truetype("arial.ttf", 30)
    except IOError:
        font_big = ImageFont.load_default()
        font_small = ImageFont.load_default()

    id_text = f"{idx:02d}"
    bbox = draw.textbbox((0, 0), id_text, font=font_big)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(
        ((width - tw) / 2, (height - th) / 2 - 80),
        id_text,
        fill=(190, 220, 200),
        font=font_big,
    )

    for i, line in enumerate(_wrap(label, 30)):
        bbox = draw.textbbox((0, 0), line, font=font_small)
        ltw = bbox[2] - bbox[0]
        draw.text(
            ((width - ltw) / 2, height // 2 + 160 + i * 38),
            line,
            fill=(200, 200, 205),
            font=font_small,
        )

    img.save(path, "PNG")


def _wrap(text: str, max_chars: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for w in words:
        if len(current) + len(w) + 1 > max_chars:
            if current:
                lines.append(current)
            current = w
        else:
            current = f"{current} {w}".strip()
    if current:
        lines.append(current)
    return lines[:8]


def prepare_for_project() -> list[dict]:
    """Disabled for text-to-video pipeline."""
    return []


def _find_hero_image() -> Path | None:
    return None


def list_prepared() -> list[dict]:
    """Disabled for text-to-video pipeline."""
    return []
