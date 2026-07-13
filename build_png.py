"""Render GitHub profile banner as animated GIF with shaded binary portrait."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent
W, H = 1280, 860
FONT = Path(r"C:\Windows\Fonts\consola.ttf")
FONT_BOLD = Path(r"C:\Windows\Fonts\consolab.ttf")
PORTRAIT_DARK = ROOT / "binary_portrait_dark.png"
PORTRAIT_LIGHT = ROOT / "binary_portrait_light.png"

PANEL = (28, 78, 488, 832)
SCAN_Y0, SCAN_Y1 = 118, 812
GIF_FRAMES = 24
GIF_DURATION_MS = 110

# Typography — sized for readability on GitHub profile README
FS_TITLE = 18
FS_AVATAR = 15
FS_HEADER = 20
FS_PROFILE = 17
FS_BODY = 16
FS_FOOTER = 16
LH_PROFILE = 34
LH_BODY = 32
VALUE_COL = 720
RIGHT_X = 520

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
            "row_fill": (34, 211, 238, 18),
            "row_border": (34, 211, 238, 45),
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
        "row_fill": (8, 145, 178, 22),
        "row_border": (8, 145, 178, 50),
        "border": (8, 145, 178),
        "scan": (8, 145, 178),
    }


def composite_rgba(base: Image.Image, overlay: Image.Image) -> Image.Image:
    return Image.alpha_composite(base.convert("RGBA"), overlay).convert("RGB")


def draw_rounded_rect_rgba(draw, xy, radius, fill):
    draw.rounded_rectangle(xy, radius=radius, fill=fill)


def paste_portrait(base: Image.Image, dark: bool) -> None:
    portrait_path = PORTRAIT_DARK if dark else PORTRAIT_LIGHT
    if not portrait_path.exists():
        raise FileNotFoundError(f"Missing {portrait_path}")

    portrait = Image.open(portrait_path).convert("RGBA")
    bbox = portrait.getbbox()
    if bbox:
        portrait = portrait.crop(bbox)

    box = (PANEL[0] + 12, PANEL[1] + 28, PANEL[2] - 12, PANEL[3] - 12)
    bw, bh = box[2] - box[0], box[3] - box[1]
    portrait.thumbnail((bw, bh), Image.Resampling.LANCZOS)
    px = box[0] + (bw - portrait.width) // 2
    py = box[1] + (bh - portrait.height) // 2
    base.paste(portrait, (px, py), portrait)


def draw_scanline(img: Image.Image, scan_y: int, t: dict) -> None:
    x0, y0, x1, y1 = PANEL
    if scan_y < y0 + 18 or scan_y > y1 - 6:
        return
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.rectangle((x0 + 2, scan_y - 4, x1 - 2, scan_y + 6), fill=(*t["scan"], 35))
    od.rectangle((x0 + 2, scan_y, x1 - 2, scan_y + 2), fill=(*t["scan"], 230))
    od.rectangle((x0 + 2, scan_y + 1, x1 - 2, scan_y + 3), fill=(255, 255, 255, 40))
    img.paste(composite_rgba(img, overlay))


def draw_tech_row(img: Image.Image, y: int, t: dict) -> None:
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    row_h = FS_BODY + 12
    draw_rounded_rect_rgba(od, (RIGHT_X - 6, y - 3, W - 28, y + row_h - 3), 5, t["row_fill"])
    od.rounded_rectangle((RIGHT_X - 6, y - 3, W - 28, y + row_h - 3), radius=5, outline=t["row_border"], width=1)
    img.paste(composite_rgba(img, overlay))


def build_frame(dark: bool, scan_y: int | None = None) -> Image.Image:
    t = theme(dark)
    img = Image.new("RGB", (W, H), t["bg"])
    draw = ImageDraw.Draw(img)

    draw.rounded_rectangle((0, 0, W - 1, H - 1), radius=18, outline=t["border"], width=2)

    for cx, color in [(40, (239, 68, 68)), (64, (245, 158, 11)), (88, (34, 197, 94))]:
        draw.ellipse((cx - 7, 34, cx + 7, 48), fill=color)
    draw.text((112, 32), "macbuilds-dev / README.md", font=font(FS_TITLE), fill=t["muted"])

    draw.line((28, 66, W - 28, 66), fill=t["line"], width=1)
    draw.line((500, 66, 500, H - 28), fill=t["line"], width=1)

    draw.rounded_rectangle(PANEL, radius=8, fill=t["panel"], outline=t["line"], width=1)
    draw.text((48, 92), "~/binary-avatar", font=font(FS_AVATAR), fill=t["muted"])

    paste_portrait(img, dark)
    if scan_y is not None:
        draw_scanline(img, scan_y, t)

    draw.text((RIGHT_X, 92), "[ SYSTEM :: PROFILE ]", font=font(FS_HEADER), fill=t["header"])
    y = 128
    for label, value, highlight in PROFILE:
        draw.text((RIGHT_X, y), label, font=font(FS_PROFILE), fill=t["label"])
        draw.text((VALUE_COL, y), value, font=font(FS_PROFILE), fill=t["accent"] if highlight else t["value"])
        y += LH_PROFILE

    y += 16
    draw.text((RIGHT_X, y), "[ TECH STACK ]", font=font(FS_HEADER), fill=t["header"])
    y += LH_PROFILE
    for label, value in TECH:
        draw_tech_row(img, y, t)
        draw.text((RIGHT_X, y), label, font=font(FS_BODY), fill=t["label"])
        draw.text((VALUE_COL, y), value, font=font(FS_BODY), fill=t["value"])
        y += LH_BODY

    y += 16
    draw.text((RIGHT_X, y), "[ CONTACT ]", font=font(FS_HEADER), fill=t["header"])
    y += LH_PROFILE
    for label, value in CONTACT:
        draw.text((RIGHT_X, y), label, font=font(FS_BODY), fill=t["label"])
        draw.text((VALUE_COL, y), value, font=font(FS_BODY), fill=t["link"])
        y += LH_BODY

    draw.text((RIGHT_X, y + 24), "> status: building... always shipping_", font=font(FS_FOOTER), fill=t["muted"])
    return img


def scan_positions() -> list[int]:
    step = (SCAN_Y1 - SCAN_Y0) / GIF_FRAMES
    return [int(SCAN_Y0 + i * step) for i in range(GIF_FRAMES)]


def save_gif(dark: bool, path: Path) -> None:
    frames = [build_frame(dark, y) for y in scan_positions()]
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=GIF_DURATION_MS, loop=0, optimize=True)


if __name__ == "__main__":
    cutout = ROOT / "profile_cutout.png"
    if cutout.exists():
        from binary_code_portrait import build_binary_portrait

        build_binary_portrait(str(cutout), str(PORTRAIT_DARK), invert=True)
        build_binary_portrait(str(cutout), str(PORTRAIT_LIGHT), invert=False)

        from binary_code_portrait import image_to_binary_art

        (ROOT / "binary_face.txt").write_text(
            image_to_binary_art(str(cutout), invert=True),
            encoding="utf-8",
        )

    for name, dark in [("dark", True), ("light", False)]:
        png = ROOT / f"{name}.png"
        gif = ROOT / f"{name}.gif"
        mid = scan_positions()[GIF_FRAMES // 2]
        build_frame(dark, mid).save(png, "PNG", optimize=True)
        save_gif(dark, gif)
        print(f"Wrote {png} ({png.stat().st_size:,} bytes)")
        print(f"Wrote {gif} ({gif.stat().st_size:,} bytes)")
