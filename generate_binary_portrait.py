"""Convert profile photo to binary 0/1 lines for SVG portrait panel."""
from PIL import Image, ImageOps, ImageEnhance
from pathlib import Path

LOCAL = Path(__file__).parent / "profile.jpg"
COLS = 36
ROWS = 44


def load_image() -> Image.Image:
    if not LOCAL.exists():
        raise FileNotFoundError(f"Profile image not found: {LOCAL}")
    img = Image.open(LOCAL).convert("L")
    w, h = img.size
    side = min(w, h)
    left = (w - side) // 2
    top = int((h - side) * 0.12)
    img = img.crop((left, top, left + side, top + side))
    img = ImageOps.autocontrast(img, cutoff=2)
    img = ImageEnhance.Contrast(img).enhance(1.4)
    img = img.resize((COLS, ROWS), Image.Resampling.LANCZOS)
    return img


def to_lines(img: Image.Image) -> list[str]:
    pixels = list(img.get_flattened_data())
    return [
        "".join("1" if p > 118 else "0" for p in pixels[y * COLS : (y + 1) * COLS])
        for y in range(ROWS)
    ]
