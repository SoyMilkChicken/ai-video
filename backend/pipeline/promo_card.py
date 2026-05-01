"""Generate a static promotional card MP4 for the course promo scene.
No Seedance API call needed — Pillow draws the card, ffmpeg encodes it."""

import subprocess
from pathlib import Path

OUTPUTS_DIR = Path(__file__).parent.parent / "outputs"

_BG      = (8, 8, 10)
_GOLD    = (240, 180, 41)
_WHITE   = (255, 255, 255)
_MUTED   = (180, 180, 185)

_FONT_CANDIDATES = [
    "C:/Windows/Fonts/msjhbd.ttc",   # Microsoft JhengHei Bold (Traditional)
    "C:/Windows/Fonts/msjh.ttc",     # Microsoft JhengHei
    "C:/Windows/Fonts/msyh.ttc",     # Microsoft YaHei
    "C:/Windows/Fonts/arial.ttf",
]


def _font(size: int):
    from PIL import ImageFont
    for path in _FONT_CANDIDATES:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()


def _wrap(text: str, max_chars: int) -> list[str]:
    """Simple character-based line wrap for CJK text."""
    lines, line = [], ""
    for ch in text:
        line += ch
        if len(line) >= max_chars:
            lines.append(line)
            line = ""
    if line:
        lines.append(line)
    return lines


def _draw_card(scene: dict, output_png: str) -> None:
    from PIL import Image, ImageDraw

    W, H = 720, 1280
    img  = Image.new("RGB", (W, H), _BG)
    draw = ImageDraw.Draw(img)

    course_name = (scene.get("on_screen_text") or "課程資訊").strip()
    voiceover   = (scene.get("voiceover") or "").strip()

    # ── Top label ──────────────────────────────────────────────────────────
    draw.rectangle([(60, 180), (W - 60, 183)], fill=_GOLD)
    draw.text((W // 2, 140), "苗振老師", font=_font(34), fill=_GOLD, anchor="mm")

    # ── Course name ─────────────────────────────────────────────────────────
    draw.text((W // 2, 340), course_name, font=_font(78), fill=_WHITE, anchor="mm")
    draw.rectangle([(60, 410), (W - 60, 413)], fill=_GOLD)

    # ── Bullet points from voiceover ────────────────────────────────────────
    bullets = ["▸ 系統性重建動作模式", "▸ 根治根本問題", "▸ 立即可用的矯正方法"]
    y = 490
    f_body = _font(40)
    for b in bullets:
        draw.text((100, y), b, font=f_body, fill=_MUTED, anchor="lm")
        y += 76

    # ── Voiceover excerpt (first 20 chars) ──────────────────────────────────
    if voiceover:
        excerpt = voiceover[:22] + ("…" if len(voiceover) > 22 else "")
        draw.text((W // 2, 760), f"「{excerpt}」", font=_font(30), fill=_MUTED, anchor="mm")

    # ── CTA box ─────────────────────────────────────────────────────────────
    box_y1, box_y2 = H - 240, H - 120
    draw.rounded_rectangle([(60, box_y1), (W - 60, box_y2)], radius=16, fill=_GOLD)
    draw.text((W // 2, (box_y1 + box_y2) // 2),
              "連結在資訊欄 ↓ 立即報名", font=_font(46), fill=_BG, anchor="mm")

    img.save(output_png, "PNG")
    print(f"[promo_card] PNG saved: {output_png}")


def generate(scene: dict, output_path: str, ffmpeg_cmd: str = "ffmpeg") -> None:
    """Draw the promo card PNG and encode it as a silent MP4."""
    png_path = str(Path(output_path).with_suffix(".png"))
    _draw_card(scene, png_path)

    duration = scene.get("duration_sec", 5)
    cmd = [
        ffmpeg_cmd, "-y",
        "-loop", "1",
        "-i", png_path,
        "-t", str(duration),
        "-vf", "scale=720:1280,format=yuv420p",
        "-c:v", "libx264",
        "-r", "24",
        "-pix_fmt", "yuv420p",
        output_path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg promo card encode failed:\n{result.stderr}")

    Path(png_path).unlink(missing_ok=True)
    print(f"[promo_card] MP4 saved: {output_path}")
