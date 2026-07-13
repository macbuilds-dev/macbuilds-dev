"""
Binary Code Portrait Generator
------------------------------
Maps photo pixel brightness to 0/1 density so facial contours
(eyes, nose, mouth, shadows) read through the monospace grid.

On dark backgrounds use invert=True so lighter skin renders as dense
bright digits and darker features become sparse gaps.
"""

from __future__ import annotations

import sys
from collections import deque
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

OUTPUT_WIDTH = 84
FONT_CANDIDATES = [
    Path(r"C:\Windows\Fonts\consolab.ttf"),
    Path(r"C:\Windows\Fonts\consola.ttf"),
    Path(r"C:\Windows\Fonts\lucon.ttf"),
]
FONT_SIZE = 14
ALPHA_THRESHOLD = 55
BG_TOLERANCE = 55
HEIGHT_SCALE = 0.52
CONTRAST = 1.85
GAMMA = 1.18


def resolve_font() -> ImageFont.FreeTypeFont:
    for path in FONT_CANDIDATES:
        if path.exists():
            return ImageFont.truetype(str(path), FONT_SIZE)
    return ImageFont.load_default()


def color_dist(a, b) -> float:
    return abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2])


def remove_background(img: Image.Image, tol: int = BG_TOLERANCE) -> Image.Image:
    rgba = img.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()
    seeds = [(2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3), (w // 2, 2)]
    visited = [[False] * h for _ in range(w)]
    q: deque[tuple[int, int]] = deque()
    for sx, sy in seeds:
        if visited[sx][sy]:
            continue
        seed = px[sx, sy][:3]
        q.append((sx, sy))
        visited[sx][sy] = True
        while q:
            x, y = q.popleft()
            if color_dist(px[x, y][:3], seed) > tol:
                continue
            px[x, y] = (*px[x, y][:3], 0)
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= nx < w and 0 <= ny < h and not visited[nx][ny]:
                    if color_dist(px[nx, ny][:3], seed) <= tol:
                        visited[nx][ny] = True
                        q.append((nx, ny))
    return rgba


def normalize_brightness(lum: int, lo: int, hi: int) -> float:
    span = max(1, hi - lo)
    t = max(0.0, min(1.0, (lum - lo) / span))
    return t**GAMMA


def brightness_to_char(brightness: float, invert: bool) -> tuple[str | None, float]:
    """Return (char, tier) — darker photo areas map to denser 1s."""
    if invert:
        brightness = 1.0 - brightness
    if brightness < 0.18:
        return "1", brightness
    if brightness < 0.36:
        return "1", brightness
    if brightness < 0.54:
        return "0", brightness
    if brightness < 0.70:
        return "0", brightness
    if brightness < 0.84:
        return "0", brightness
    return None, brightness


def char_fill(ch: str, tier: float, invert: bool) -> tuple[int, int, int, int]:
    if invert:
        if ch == "1":
            if tier < 0.18:
                return (245, 252, 255, 255)
            return (170, 235, 248, 255)
        if tier < 0.54:
            return (38, 72, 92, 255)
        if tier < 0.70:
            return (58, 98, 118, 255)
        return (78, 118, 138, 255)
    if ch == "1":
        if tier < 0.18:
            return (10, 18, 30, 255)
        return (24, 48, 68, 255)
    if tier < 0.54:
        return (6, 108, 132, 255)
    if tier < 0.70:
        return (10, 132, 158, 255)
    return (18, 155, 178, 255)


def prepare_source(img: Image.Image) -> tuple[Image.Image, Image.Image]:
    alpha = img.split()[3]
    opaque_ratio = sum(1 for p in alpha.get_flattened_data() if p > 200) / (img.width * img.height)
    if opaque_ratio > 0.92:
        img = remove_background(img)
        alpha = img.split()[3]

    bbox = alpha.getbbox()
    if bbox:
        img = img.crop(bbox)
        alpha = img.split()[3]

    gray = ImageOps.autocontrast(img.convert("L"), cutoff=2)
    gray = ImageEnhance.Contrast(gray).enhance(CONTRAST)
    gray = gray.filter(ImageFilter.SHARPEN)
    return gray, alpha


def build_binary_portrait(input_path: str, output_path: str, *, invert: bool = True) -> None:
    img = Image.open(input_path).convert("RGBA")
    gray, alpha = prepare_source(img)

    aspect_ratio = gray.height / gray.width
    cols = OUTPUT_WIDTH
    rows = max(1, int(cols * aspect_ratio * HEIGHT_SCALE))

    small_gray = gray.resize((cols, rows), Image.Resampling.LANCZOS)
    small_alpha = alpha.resize((cols, rows), Image.Resampling.LANCZOS)
    gray_px = small_gray.load()
    alpha_px = small_alpha.load()

    subject_lums = [
        gray_px[x, y]
        for y in range(rows)
        for x in range(cols)
        if alpha_px[x, y] >= ALPHA_THRESHOLD
    ]
    lo, hi = min(subject_lums), max(subject_lums)

    char_w = FONT_SIZE // 2 + 2
    canvas = Image.new("RGBA", (cols * char_w, rows * FONT_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    fnt = resolve_font()

    for y in range(rows):
        for x in range(cols):
            if alpha_px[x, y] < ALPHA_THRESHOLD:
                continue
            brightness = normalize_brightness(gray_px[x, y], lo, hi)
            ch, tier = brightness_to_char(brightness, invert)
            if ch is None:
                continue
            draw.text(
                (x * char_w, y * FONT_SIZE),
                ch,
                fill=char_fill(ch, tier, invert),
                font=fnt,
            )

    canvas.save(output_path)


def image_to_binary_art(image_path: str, output_width: int = OUTPUT_WIDTH, invert: bool = True) -> str:
    """ASCII preview — same density mapping as the rendered portrait."""
    img = Image.open(image_path).convert("RGBA")
    gray, alpha = prepare_source(img)

    aspect_ratio = gray.height / gray.width
    cols = output_width
    rows = max(1, int(cols * aspect_ratio * HEIGHT_SCALE))

    small_gray = gray.resize((cols, rows), Image.Resampling.LANCZOS)
    small_alpha = alpha.resize((cols, rows), Image.Resampling.LANCZOS)
    gray_px = small_gray.load()
    alpha_px = small_alpha.load()

    subject_lums = [
        gray_px[x, y]
        for y in range(rows)
        for x in range(cols)
        if alpha_px[x, y] >= ALPHA_THRESHOLD
    ]
    lo, hi = min(subject_lums), max(subject_lums)

    lines: list[str] = []
    for y in range(rows):
        row: list[str] = []
        for x in range(cols):
            if alpha_px[x, y] < ALPHA_THRESHOLD:
                row.append(" ")
                continue
            brightness = normalize_brightness(gray_px[x, y], lo, hi)
            if invert:
                brightness = 1.0 - brightness
            if brightness < 0.18:
                row.append("1")
            elif brightness < 0.36:
                row.append("1")
            elif brightness < 0.54:
                row.append("0")
            elif brightness < 0.70:
                row.append("0")
            elif brightness < 0.84:
                row.append(".")
            else:
                row.append(" ")
        lines.append("".join(row))
    return "\n".join(lines)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python binary_code_portrait.py <input.png> <output.png> [--no-invert]")
        sys.exit(1)

    invert_flag = "--no-invert" not in sys.argv
    build_binary_portrait(sys.argv[1], sys.argv[2], invert=invert_flag)
    print(f"Saved: {sys.argv[2]} (invert={invert_flag})")

    preview = image_to_binary_art(sys.argv[1], invert=invert_flag)
    preview_path = Path(sys.argv[2]).with_name("binary_face.txt")
    preview_path.write_text(preview, encoding="utf-8")
    print(f"Preview: {preview_path}")
