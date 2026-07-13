"""
Binary Code Portrait Generator
-------------------------------
Takes a PNG with a transparent (or removed) background and redraws the
subject using only '0' and '1' characters in flat white — no shading,
no grayscale, no background fill. Output keeps a transparent background.

Usage:
    python binary_code_portrait.py input.png output.png
"""

import random
import sys
from collections import deque
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------
# Settings — tweak these to change density / character size
# ---------------------------------------------------------------
COLS = 130
FONT_CANDIDATES = [
    Path(r"C:\Windows\Fonts\consolab.ttf"),
    Path(r"C:\Windows\Fonts\consola.ttf"),
    Path(r"C:\Windows\Fonts\lucon.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"),
]
FONT_SIZE = 15
ALPHA_THRESHOLD = 60
CHAR_ASPECT = 1.9
RANDOM_SEED = 7
BG_TOLERANCE = 55


def resolve_font() -> ImageFont.FreeTypeFont:
    for path in FONT_CANDIDATES:
        if path.exists():
            return ImageFont.truetype(str(path), FONT_SIZE)
    return ImageFont.load_default()


def color_dist(a, b) -> float:
    return abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2])


def remove_background(img: Image.Image, tol: int = BG_TOLERANCE) -> Image.Image:
    """Flood-fill similar corner colors to transparent (no rembg required)."""
    rgba = img.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()
    seeds = [
        (2, 2),
        (w - 3, 2),
        (2, h - 3),
        (w - 3, h - 3),
        (w // 2, 2),
        (w - 3, h // 3),
        (2, h // 4),
    ]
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
            r, g, b, a = px[x, y]
            if color_dist((r, g, b), seed) > tol:
                continue
            px[x, y] = (r, g, b, 0)
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= nx < w and 0 <= ny < h and not visited[nx][ny]:
                    nr, ng, nb, _ = px[nx, ny]
                    if color_dist((nr, ng, nb), seed) <= tol:
                        visited[nx][ny] = True
                        q.append((nx, ny))
    return rgba


def keep_largest_blob(rgba: Image.Image) -> Image.Image:
    """Drop small leftover background fragments; keep the main subject."""
    w, h = rgba.size
    px = rgba.load()
    visited = [[False] * h for _ in range(w)]
    components: list[list[tuple[int, int]]] = []

    for y in range(h):
        for x in range(w):
            if visited[x][y] or px[x, y][3] < 40:
                continue
            q: deque[tuple[int, int]] = deque([(x, y)])
            visited[x][y] = True
            blob: list[tuple[int, int]] = []
            while q:
                cx, cy = q.popleft()
                blob.append((cx, cy))
                for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                    if 0 <= nx < w and 0 <= ny < h and not visited[nx][ny] and px[nx, ny][3] >= 40:
                        visited[nx][ny] = True
                        q.append((nx, ny))
            components.append(blob)

    if not components:
        return rgba

    keep = max(components, key=len)
    keep_set = set(keep)
    for y in range(h):
        for x in range(w):
            if (x, y) not in keep_set and px[x, y][3] > 0:
                r, g, b, _ = px[x, y]
                px[x, y] = (r, g, b, 0)
    return rgba


def build_binary_portrait(input_path: str, output_path: str) -> None:
    random.seed(RANDOM_SEED)

    img = Image.open(input_path).convert("RGBA")
    # If source has no transparency (opaque JPEG), cut background first
    alpha = img.split()[-1]
    opaque_ratio = sum(1 for p in alpha.get_flattened_data() if p > 200) / (img.width * img.height)
    if opaque_ratio > 0.92:
        img = remove_background(img)
        img = keep_largest_blob(img)
        cutout_path = Path(output_path).with_name("profile_cutout.png")
        img.save(cutout_path)
        alpha = img.split()[-1]

    cell_w = img.width / COLS
    rows = max(1, int(img.height / cell_w / CHAR_ASPECT))

    small_alpha = alpha.resize((COLS, rows), Image.Resampling.LANCZOS)
    alpha_px = small_alpha.load()

    char_w = FONT_SIZE // 2 + 2
    out_w = COLS * char_w
    out_h = rows * FONT_SIZE

    canvas = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    font = resolve_font()

    for y in range(rows):
        for x in range(COLS):
            if alpha_px[x, y] < ALPHA_THRESHOLD:
                continue
            char = random.choice(["0", "1"])
            draw.text(
                (x * char_w, y * FONT_SIZE),
                char,
                fill=(255, 255, 255, 255),
                font=font,
            )

    canvas.save(output_path)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python binary_code_portrait.py <input.png> <output.png>")
        sys.exit(1)
    build_binary_portrait(sys.argv[1], sys.argv[2])
    print(f"Saved: {sys.argv[2]}")
