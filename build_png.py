"""Render GitHub profile banner as animated GIF + PNG fallback."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent
W, H = 1180, 750
FONT = Path(r"C:\Windows\Fonts\consola.ttf")
FONT_BOLD = Path(r"C:\Windows\Fonts\consolab.ttf")
PORTRAIT_PATH = ROOT / "binary_portrait.png"

# Left panel bounds for portrait + scanline
PANEL = (24, 72, 454, 726)
SCAN_Y0, SCAN_Y1 = 100, 700
GIF_FRAMES = 20
GIF_DURATION_MS = 130

PROFILE = [
    ("Subject", "Ammar Chaudhry", False),
    ("Role", "Mobile & Full Stack Developer", False),
    ("Origin", "Gulberg III, Lahore", False),
    ("Education", "Computer Science", False),
    ("Status", "AVAILABLE FOR HIRE", True),
]

TECH = [
    ("Core Mobile", "Flutter · Dart · React Native"),
    ("Core Lang", "Dart · TypeScript · JavaScript · Kotlin"),
    ("Core Frontend", "React · Next.js · Tailwind CSS"),
    ("Core Backend", "Node.js · NestJS · REST APIs"),
    ("Core Database", "MongoDB · PostgreSQL · Firebase"),
    ("Core DevOps", "Docker · AWS · Git · Figma"),
]

CONTACT = [
    ("Mail", "muhammadammarchaudhry1@gmail.com"),
    ("Portfolio", "macbuilds-dev.vercel.app"),
    ("LinkedIn", "linkedin.com/in/ammar-chaudhry1"),
    ("GitHub", "github.com/macbuilds-dev"),
    ("Twitter", "@Slark-labs"),
    ("Instagram", "@itx.mac"),
]


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    path = FONT_BOLD if bold and FONT_BOLD.exists() else FONT
    return ImageFont.truetype(str(path), size)


def theme(dark: bool) -> dict:
    if dark:
        return {
            "bg": (7, 11, 20),
            "panel": (10, 16, 32),
            "line": (30, 41, 59),
            "muted": (100, 116, 139),
            "label": (16, 185, 129),
            "value": (241, 245, 249),
            "accent": (34, 211, 238),
            "link": (103, 232, 249),
            "header": (34, 211, 238),
            "row": (15, 23, 42),
            "row_border": (30, 58, 95),
            "portrait": (34, 211, 238),
            "border": (34, 211, 238),
            "scan": (34, 211, 238),
        }
    return {
        "bg": (255, 255, 255),
        "panel": (248, 250, 252),
        "line": (226, 232, 240),
        "muted": (100, 116, 139),
        "label": (5, 150, 105),
        "value": (15, 23, 42),
        "accent": (8, 145, 178),
        "link": (14, 116, 144),
        "header": (8, 145, 178),
        "row": (241, 245, 249),
        "row_border": (203, 213, 225),
        "portrait": (8, 145, 178),
        "border": (8, 145, 178),
        "scan": (8, 145, 178),
    }


def draw_rounded_rect(draw, xy, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def tint_portrait(src: Image.Image, color: tuple[int, int, int]) -> Image.Image:
    rgba = src.convert("RGBA")
    tinted = Image.new("RGBA", rgba.size, (*color, 255))
    tinted.putalpha(rgba.split()[3])
    return tinted


def paste_portrait(base: Image.Image, t: dict) -> tuple[int, int, int, int]:
    """Paste portrait; return bbox used inside panel."""
    if not PORTRAIT_PATH.exists():
        raise FileNotFoundError(f"Missing {PORTRAIT_PATH} — run binary_code_portrait.py first")

    portrait = tint_portrait(Image.open(PORTRAIT_PATH), t["portrait"])
    bbox = portrait.getbbox()
    if bbox:
        portrait = portrait.crop(bbox)

    # Fill most of left panel under title
    box = (PANEL[0] + 12, PANEL[1] + 28, PANEL[2] - 12, PANEL[3] - 12)
    bw, bh = box[2] - box[0], box[3] - box[1]
    portrait.thumbnail((bw, bh), Image.Resampling.LANCZOS)
    px = box[0] + (bw - portrait.width) // 2
    py = box[1] + (bh - portrait.height) // 2
    base.paste(portrait, (px, py), portrait)
    return (px, py, px + portrait.width, py + portrait.height)


def draw_scanline(img: Image.Image, scan_y: int, t: dict) -> None:
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    x0, y0, x1, y1 = PANEL
    if scan_y < y0 + 20 or scan_y > y1 - 8:
        return
    # Core line + soft glow
    od.rectangle((x0 + 4, scan_y, x1 - 4, scan_y + 2), fill=(*t["scan"], 200))
    od.rectangle((x0 + 4, scan_y - 2, x1 - 4, scan_y + 4), fill=(*t["scan"], 55))
    img.paste(Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB"))


def build_frame(dark: bool, scan_y: int | None = None) -> Image.Image:
    t = theme(dark)
    img = Image.new("RGB", (W, H), t["bg"])
    draw = ImageDraw.Draw(img, "RGBA")

    draw_rounded_rect(draw, (0, 0, W - 1, H - 1), 18, outline=t["border"], width=2)

    for cx, color in [(36, (239, 68, 68)), (58, (245, 158, 11)), (80, (34, 197, 94))]:
        draw.ellipse((cx - 6, 30, cx + 6, 42), fill=color)
    draw.text((104, 28), "macbuilds-dev / README.md", font=font(13), fill=t["muted"])

    draw.line((24, 58, 1156, 58), fill=t["line"], width=1)
    draw.line((466, 58, 466, H - 24), fill=t["line"], width=1)

    draw_rounded_rect(draw, PANEL, 8, fill=t["panel"], outline=t["line"], width=1)
    draw.text((44, 84), "~/binary-avatar", font=font(11), fill=t["muted"])

    paste_portrait(img, t)
    if scan_y is not None:
        draw_scanline(img, scan_y, t)

    draw.text((490, 84), "[ SYSTEM :: PROFILE ]", font=font(14), fill=t["header"])
    y = 114
    for label, value, highlight in PROFILE:
        draw.text((490, y), label, font=font(12), fill=t["label"])
        draw.text((640, y), value, font=font(12), fill=t["accent"] if highlight else t["value"])
        y += 24

    y += 10
    draw.text((490, y), "[ TECH STACK ]", font=font(13), fill=t["header"])
    y += 24
    for label, value in TECH:
        draw_rounded_rect(draw, (484, y - 2, 1154, y + 16), 4, fill=t["row"], outline=t["row_border"], width=1)
        draw.text((490, y), label, font=font(11), fill=t["label"])
        draw.text((640, y), value, font=font(11), fill=t["value"])
        y += 22

    y += 10
    draw.text((490, y), "[ CONTACT ]", font=font(13), fill=t["header"])
    y += 24
    for label, value in CONTACT:
        draw.text((490, y), label, font=font(11), fill=t["label"])
        draw.text((640, y), value, font=font(11), fill=t["link"])
        y += 20

    draw.text((490, y + 16), "> status: building... always shipping_", font=font(12), fill=t["muted"])
    return img


def scan_positions() -> list[int]:
    step = (SCAN_Y1 - SCAN_Y0) / GIF_FRAMES
    return [int(SCAN_Y0 + i * step) for i in range(GIF_FRAMES)]


def save_gif(dark: bool, path: Path) -> None:
    frames = [build_frame(dark, y) for y in scan_positions()]
    frames[0].save(
        path,
        save_all=True,
        append_images=frames[1:],
        duration=GIF_DURATION_MS,
        loop=0,
        optimize=True,
    )


if __name__ == "__main__":
    for name, dark in [("dark", True), ("light", False)]:
        png = ROOT / f"{name}.png"
        gif = ROOT / f"{name}.gif"
        mid = scan_positions()[GIF_FRAMES // 2]
        build_frame(dark, mid).save(png, "PNG", optimize=True)
        save_gif(dark, gif)
        print(f"Wrote {png} ({png.stat().st_size:,} bytes)")
        print(f"Wrote {gif} ({gif.stat().st_size:,} bytes)")
