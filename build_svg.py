"""Build GitHub-safe dark.svg and light.svg for profile README."""
from __future__ import annotations

from pathlib import Path
from generate_binary_portrait import load_image, to_lines

ROOT = Path(__file__).parent
H = 750
W = 1180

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


def portrait_svg(lines: list[str], dark: bool) -> str:
    """Run-length rect portrait - compact and GitHub-safe."""
    cell = 9.5
    ox, oy = 88, 112
    fill1 = "#22d3ee" if dark else "#0891b2"
    parts = ['  <g clip-path="url(#portraitClip)">']
    for y, line in enumerate(lines):
        x = 0
        while x < len(line):
            if line[x] != "1":
                x += 1
                continue
            start = x
            while x < len(line) and line[x] == "1":
                x += 1
            width = (x - start) * cell - 0.5
            px = ox + start * cell
            py = oy + y * cell
            parts.append(
                f'    <rect x="{px:.1f}" y="{py:.1f}" width="{width:.1f}" '
                f'height="{cell - 0.8:.1f}" rx="0.5" fill="{fill1}" opacity="0.9"/>'
            )
    parts.append("  </g>")
    return "\n".join(parts)


def theme(dark: bool) -> dict:
    if dark:
        return {
            "bg": "#070b14",
            "panel": "#0a1020",
            "line": "#1e293b",
            "muted": "#64748b",
            "label": "#10b981",
            "value": "#f1f5f9",
            "accent": "#22d3ee",
            "link": "#67e8f9",
            "header": "#22d3ee",
            "row": "#0f172a",
            "row_op": "0.55",
            "row_border": "#1e3a5f",
            "scan": "#22d3ee",
            "border0": "#22d3ee",
            "border1": "#7c3aed",
        }
    return {
        "bg": "#ffffff",
        "panel": "#f8fafc",
        "line": "#e2e8f0",
        "muted": "#64748b",
        "label": "#059669",
        "value": "#0f172a",
        "accent": "#0891b2",
        "link": "#0e7490",
        "header": "#0891b2",
        "row": "#f1f5f9",
        "row_op": "1",
        "row_border": "#cbd5e1",
        "scan": "#0891b2",
        "border0": "#0891b2",
        "border1": "#2563eb",
    }


def build(dark: bool) -> str:
    t = theme(dark)
    lines = to_lines(load_image())
    portrait = portrait_svg(lines, dark)

    profile_rows = []
    y = 128
    for label, value, highlight in PROFILE:
        val_fill = t["accent"] if highlight else t["value"]
        profile_rows.append(
            f'    <text x="490" y="{y}" font-size="12" fill="{t["label"]}">{label}</text>\n'
            f'    <text x="640" y="{y}" font-size="12" fill="{val_fill}">{value}</text>'
        )
        y += 24

    tech_header_y = y + 14
    tech_y = tech_header_y + 24
    tech_rows = []
    for i, (label, value) in enumerate(TECH):
        ry = tech_y + i * 22
        tech_rows.append(
            f'    <rect x="484" y="{ry - 14}" width="670" height="20" rx="4" '
            f'fill="{t["row"]}" fill-opacity="{t["row_op"]}" stroke="{t["row_border"]}" stroke-width="0.5"/>\n'
            f'    <text x="490" y="{ry}" font-size="11" fill="{t["label"]}">{label}</text>\n'
            f'    <text x="640" y="{ry}" font-size="11" fill="{t["value"]}">{value}</text>'
        )
    tech_end = tech_y + len(TECH) * 22

    stats_header_y = tech_end + 10
    stats_y = stats_header_y + 24
    stats_rows = []
    for label, value in STATS:
        sy = stats_y
        stats_rows.append(
            f'    <text x="490" y="{sy}" font-size="11" fill="{t["label"]}">{label}</text>\n'
            f'    <text x="640" y="{sy}" font-size="11" fill="{t["accent"]}">{value}</text>'
        )
        stats_y += 20
    stats_end = stats_y

    contact_header_y = stats_end + 12
    contact_y = contact_header_y + 24
    contact_rows = []
    for label, value in CONTACT:
        cy = contact_y
        contact_rows.append(
            f'    <text x="490" y="{cy}" font-size="11" fill="{t["label"]}">{label}</text>\n'
            f'    <text x="640" y="{cy}" font-size="11" fill="{t["link"]}">{value}</text>'
        )
        contact_y += 20
    footer_y = contact_y + 28

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <defs>
    <linearGradient id="borderGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t["border0"]}"/>
      <stop offset="50%" stop-color="{t["border1"]}"/>
      <stop offset="100%" stop-color="{t["border0"]}"/>
    </linearGradient>
    <clipPath id="portraitClip">
      <rect x="24" y="72" width="430" height="654" rx="8"/>
    </clipPath>
  </defs>

  <rect width="{W}" height="{H}" rx="18" fill="{t["bg"]}"/>
  <rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="16" fill="none" stroke="url(#borderGrad)" stroke-width="2"/>

  <circle cx="36" cy="36" r="6" fill="#ef4444"/>
  <circle cx="58" cy="36" r="6" fill="#f59e0b"/>
  <circle cx="80" cy="36" r="6" fill="#22c55e"/>
  <text x="104" y="40" font-family="ui-monospace,Consolas,monospace" font-size="13" fill="{t["muted"]}">macbuilds-dev / README.md</text>

  <line x1="24" y1="58" x2="1156" y2="58" stroke="{t["line"]}" stroke-width="1"/>
  <line x1="466" y1="58" x2="466" y2="{H - 24}" stroke="{t["line"]}" stroke-width="1"/>

  <rect x="24" y="72" width="430" height="654" rx="8" fill="{t["panel"]}" stroke="{t["line"]}" stroke-width="1"/>
  <text x="44" y="96" font-family="ui-monospace,Consolas,monospace" font-size="11" fill="{t["muted"]}">~/binary-avatar</text>

{portrait}

  <rect x="24" y="120" width="430" height="2" fill="{t["scan"]}" opacity="0.3" clip-path="url(#portraitClip)">
    <animate attributeName="y" values="120;680;120" dur="5s" repeatCount="indefinite"/>
  </rect>

  <g font-family="ui-monospace,Consolas,monospace">
    <text x="490" y="98" font-size="14" fill="{t["header"]}" letter-spacing="1">[ SYSTEM :: PROFILE ]</text>
{chr(10).join(profile_rows)}

    <text x="490" y="{tech_header_y}" font-size="13" fill="{t["header"]}">[ TECH STACK ]</text>
{chr(10).join(tech_rows)}

    <text x="490" y="{stats_header_y}" font-size="13" fill="{t["header"]}">[ LIVE STATS ]</text>
{chr(10).join(stats_rows)}

    <text x="490" y="{contact_header_y}" font-size="13" fill="{t["header"]}">[ CONTACT ]</text>
{chr(10).join(contact_rows)}

    <text x="490" y="{footer_y}" font-size="12" fill="{t["muted"]}">&gt; status: building... always shipping_</text>
  </g>
</svg>
'''


if __name__ == "__main__":
    dark = build(True)
    light = build(False)
    (ROOT / "dark.svg").write_text(dark, encoding="utf-8")
    (ROOT / "light.svg").write_text(light, encoding="utf-8")
    print(f"Built dark.svg ({len(dark):,} bytes) and light.svg ({len(light):,} bytes)")
