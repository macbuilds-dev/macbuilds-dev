"""Convert profile photo to binary 0/1 lines for SVG portrait panel."""
from PIL import Image, ImageOps, ImageEnhance
from pathlib import Path

SRC = Path(__file__).parent.parent.parent / (
    "assets/c__Users_huzan_AppData_Roaming_Cursor_User_workspaceStorage_"
    "6bd01fe415941be448b03d9a89048b6a_images_WhatsApp_Image_2026-07-13_"
    "at_4.29.14_PM-ca5bf277-8416-4485-862f-2c0e324b89e7.png"
)
# fallback: copy image to macbuilds-dev if path differs
LOCAL = Path(__file__).parent / "profile.jpg"

COLS = 52
ROWS = 58


def load_image() -> Image.Image:
    for path in [LOCAL, SRC]:
        if path.exists():
            img = Image.open(path).convert("L")
            break
    else:
        raise FileNotFoundError("Profile image not found")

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
    pixels = list(img.getdata())
    lines = []
    for y in range(ROWS):
        row = pixels[y * COLS : (y + 1) * COLS]
        line = "".join("1" if p > 118 else "0" for p in row)
        lines.append(line)
    return lines


def svg_lines(lines: list[str], dark: bool) -> str:
    fill0 = "#1e293b" if dark else "#e2e8f0"
    fill1 = "url(#binGrad)" if dark else "url(#binGrad)"
    cx, start_y, lh = 239, 118, 7.2
    parts = []
    for i, line in enumerate(lines):
        y = start_y + i * lh
        begin = 0.05 + i * 0.025
        spans = []
        for ch in line:
            if ch == "1":
                spans.append(f'<tspan fill="{fill1}">{ch}</tspan>')
            else:
                spans.append(f'<tspan fill="{fill0}" opacity="0.35">{ch}</tspan>')
        inner = "".join(spans)
        parts.append(
            f'    <text x="{cx}" y="{y:.1f}" font-size="6.8" '
            f'font-family="ui-monospace,Consolas,monospace" text-anchor="middle" opacity="0">'
            f"{inner}"
            f'<animate attributeName="opacity" from="0" to="1" begin="{begin:.2f}s" '
            f'dur="0.15s" fill="freeze"/></text>'
        )
    return "\n".join(parts)


if __name__ == "__main__":
    import shutil

    assets = Path(
        r"C:\Users\huzan\.cursor\projects\d-mac-others\assets"
        r"\c__Users_huzan_AppData_Roaming_Cursor_User_workspaceStorage_"
        r"6bd01fe415941be448b03d9a89048b6a_images_WhatsApp_Image_2026-07-13_"
        r"at_4.29.14_PM-ca5bf277-8416-4485-862f-2c0e324b89e7.png"
    )
    if assets.exists():
        shutil.copy(assets, LOCAL)

    img = load_image()
    lines = to_lines(img)
    out = Path(__file__).parent / "binary_portrait_snippet.txt"
    out.write_text(svg_lines(lines, dark=True), encoding="utf-8")
    print(f"Wrote {len(lines)} lines to {out}")
