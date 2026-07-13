"""Render GitHub profile banner as PNG (GitHub blocks SVG in README img tags)."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from generate_binary_portrait import load_image, to_lines

ROOT = Path(__file__).parent
W, H = 1180, 750
FONT = Path(r"C:\Windows\Fonts\consola.ttf")
FONT_BOLD = Path(r"C:\Windows\Fonts\consolab.ttf")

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

STATS = [
    ("Contributions", "1,086  (Jan 1 - Present)"),
    ("Current Streak", "6 days  (Jul 6 - Jul 11)"),
    ("Longest Streak", "6 days  (Mar 30 - Apr 4)"),
    ("Profile Views", "159"),
    ("Followers", "0"),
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
    }


def draw_rounded_rect(draw, xy, radius, fill=None, outline=None, width=1):
    x0, y0, x1, y1 = xy
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def draw_portrait(draw, lines: list[str], t: dict):
    cell = 9.5
    ox, oy = 88, 112
    for y, line in enumerate(lines):
        x = 0
        while x < len(line):
            if line[x] != "1":
                x += 1
                continue
            start = x
            while x < len(line) and line[x] == "1":
                x += 1
            px = ox + start * cell
            py = oy + y * cell
            pw = (x - start) * cell - 0.5
            draw.rounded_rectangle(
                (px, py, px + pw, py + cell - 0.8),
                radius=1,
                fill=(*t["portrait"], 230),
            )


def build_png(dark: bool) -> Image.Image:
    t = theme(dark)
    img = Image.new("RGB", (W, H), t["bg"])
    draw = ImageDraw.Draw(img, "RGBA")

    draw_rounded_rect(draw, (0, 0, W - 1, H - 1), 18, outline=t["border"], width=2)

    for cx, color in [(36, (239, 68, 68)), (58, (245, 158, 11)), (80, (34, 197, 94))]:
        draw.ellipse((cx - 6, 30, cx + 6, 42), fill=color)
    draw.text((104, 28), "macbuilds-dev / README.md", font=font(13), fill=t["muted"])

    draw.line((24, 58, 1156, 58), fill=t["line"], width=1)
    draw.line((466, 58, 466, H - 24), fill=t["line"], width=1)

    draw_rounded_rect(draw, (24, 72, 454, 726), 8, fill=t["panel"], outline=t["line"], width=1)
    draw.text((44, 84), "~/binary-avatar", font=font(11), fill=t["muted"])

    lines = to_lines(load_image())
    draw_portrait(draw, lines, t)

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

    y += 8
    draw.text((490, y), "[ LIVE STATS ]", font=font(13), fill=t["header"])
    y += 24
    for label, value in STATS:
        draw.text((490, y), label, font=font(11), fill=t["label"])
        draw.text((640, y), value, font=font(11), fill=t["accent"])
        y += 20

    y += 10
    draw.text((490, y), "[ CONTACT ]", font=font(13), fill=t["header"])
    y += 24
    for label, value in CONTACT:
        draw.text((490, y), label, font=font(11), fill=t["label"])
        draw.text((640, y), value, font=font(11), fill=t["link"])
        y += 20

    draw.text((490, y + 16), "> status: building... always shipping_", font=font(12), fill=t["muted"])
    return img


if __name__ == "__main__":
    for name, dark in [("dark", True), ("light", False)]:
        out = ROOT / f"{name}.png"
        build_png(dark).save(out, "PNG", optimize=True)
        print(f"Wrote {out} ({out.stat().st_size:,} bytes)")
