"""Build dark.svg and light.svg for GitHub profile README."""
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
    ("Contributions", "1,086  (Jan 1 – Present)"),
    ("Current Streak", "6 days  (Jul 6 – Jul 11)"),
    ("Longest Streak", "6 days  (Mar 30 – Apr 4)"),
    ("Profile Views", "156"),
    ("Followers", "0"),
]

CONTACT = [
    ("Mail", "muhammadammarchaudhry1@gmail.com", "mailto:muhammadammarchaudhry1@gmail.com"),
    ("Portfolio", "macbuilds-dev.vercel.app", "https://macbuilds-dev.vercel.app/"),
    ("LinkedIn", "linkedin.com/in/ammar-chaudhry1", "https://www.linkedin.com/in/ammar-chaudhry1/"),
    ("GitHub", "github.com/macbuilds-dev", "https://github.com/macbuilds-dev"),
    ("Twitter", "@Slark-labs", "https://twitter.com/Slark-labs"),
    ("Instagram", "@itx.mac", "https://instagram.com/itx.mac"),
]


def portrait_svg(lines: list[str], dark: bool) -> str:
    fill0 = "#1e293b" if dark else "#cbd5e1"
    fill1 = "url(#binGrad)"
    cx, start_y, lh = 239, 118, 7.2
    parts = ['  <g clip-path="url(#portraitClip)">']
    for i, line in enumerate(lines):
        y = start_y + i * lh
        begin = 0.05 + i * 0.025
        spans = []
        for ch in line:
            if ch == "1":
                spans.append(f'<tspan fill="{fill1}">{ch}</tspan>')
            else:
                spans.append(f'<tspan fill="{fill0}" opacity="0.4">{ch}</tspan>')
        parts.append(
            f'    <text x="{cx}" y="{y:.1f}" font-size="6.8" '
            f'font-family="ui-monospace,Consolas,monospace" text-anchor="middle" opacity="0">'
            f'{"".join(spans)}'
            f'<animate attributeName="opacity" from="0" to="1" begin="{begin:.2f}s" '
            f'dur="0.12s" fill="freeze"/></text>'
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
            "row": "rgba(34,211,238,0.06)",
            "row_border": "rgba(34,211,238,0.12)",
            "scan": "#22d3ee",
            "border0": "#22d3ee",
            "border1": "#7c3aed",
            "bin0": "#22d3ee",
            "bin1": "#818cf8",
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
        "row": "rgba(8,145,178,0.07)",
        "row_border": "rgba(8,145,178,0.14)",
        "scan": "#0891b2",
        "border0": "#0891b2",
        "border1": "#2563eb",
        "bin0": "#0891b2",
        "bin1": "#4f46e5",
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
            f'fill="{t["row"]}" stroke="{t["row_border"]}" stroke-width="0.5"/>\n'
            f'    <text x="490" y="{ry}" font-size="11" fill="{t["label"]}">{label}</text>\n'
            f'    <text x="640" y="{ry}" font-size="11" fill="{t["value"]}">{value}</text>'
        )
    tech_end = tech_y + len(TECH) * 22

    stats_header_y = tech_end + 10
    stats_y = stats_header_y + 24
    stats_rows = []
    for i, (label, value) in enumerate(STATS):
        sy = stats_y + i * 20
        stats_rows.append(
            f'    <text x="490" y="{sy}" font-size="11" fill="{t["label"]}">{label}</text>\n'
            f'    <text x="640" y="{sy}" font-size="11" fill="{t["accent"]}">{value}</text>'
        )
    stats_end = stats_y + len(STATS) * 20

    contact_header_y = stats_end + 12
    contact_y = contact_header_y + 24
    contact_rows = []
    for i, (label, value, href) in enumerate(CONTACT):
        cy = contact_y + i * 20
        contact_rows.append(
            f'    <text x="490" y="{cy}" font-size="11" fill="{t["label"]}">{label}</text>\n'
            f'    <a href="{href}"><text x="640" y="{cy}" font-size="11" fill="{t["link"]}" '
            f'text-decoration="underline">{value}</text></a>'
        )
    footer_y = contact_y + len(CONTACT) * 20 + 28

    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <defs>
    <linearGradient id="borderGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t["border0"]}"/>
      <stop offset="50%" stop-color="{t["border1"]}"/>
      <stop offset="100%" stop-color="{t["border0"]}"/>
    </linearGradient>
    <linearGradient id="binGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["bin0"]}"/>
      <stop offset="100%" stop-color="{t["bin1"]}"/>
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

  <rect x="24" y="120" width="430" height="2" fill="{t["scan"]}" opacity="0.35" clip-path="url(#portraitClip)">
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

    <text x="490" y="{footer_y}" font-size="12" fill="{t["muted"]}">&gt; status: building... always shipping</text>
    <text x="790" y="{footer_y}" font-size="12" fill="{t["accent"]}">
      <animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/>_
    </text>
  </g>
</svg>
'''


if __name__ == "__main__":
    (ROOT / "dark.svg").write_text(build(True), encoding="utf-8")
    (ROOT / "light.svg").write_text(build(False), encoding="utf-8")
    print("Built dark.svg and light.svg")
