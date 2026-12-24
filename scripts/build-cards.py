"""Build the project cards and link icons for the profile README.

Each featured project gets a light and a dark SVG in assets/cards/, which
README.md shows through <picture> so the card follows the viewer's GitHub
theme. Cards are 400 px wide: two fit on a desktop row, one on a phone.
Titles and descriptions are set in Sora, the platform line in JetBrains Mono,
both embedded in each SVG (see brand_fonts.py).

App icons in scripts/app-icons/ come from each project's own public repo.
Interface icons in scripts/icon-monks/ are Icon Monks, bold weight (MIT).

Needs fontTools and Pillow. Run from the repository root:
  python scripts/build-cards.py
"""

import base64
import io
import re
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image

from brand_fonts import font_face, text_width

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"

# slug, title, platforms, icon file, two description lines
PROJECTS = [
    ("filexp", "FileXp", "Windows", "filexp.png",
     ["A fast file explorer with column view,", "instant search and 7-Zip built in."]),
    ("reelforge", "ReelForge", "Android", "reelforge.png",
     ["A free video editor for reels and shorts.", "No watermark, no account, no ads."]),
    ("telecast-time", "Telecast Time", "Android", "telecast-time.svg",
     ["Drop-frame timecode, live countdown and", "a rundown planner for broadcast."]),
    ("taka", "Taka", "Android + Windows", "taka.png",
     ["A private, offline money manager built", "for Bangladesh, in Bangla and English."]),
    ("flip-clock", "Flip Clock", "Android", "flip-clock.svg",
     ["A flip clock with a study timer, alarm,", "stopwatch, world clock and widgets."]),
    ("taskbell", "TaskBell", "Android", "taskbell.svg",
     ["An offline task manager that rings before", "and at the start of every task."]),
    ("zakat-calculator", "Zakat Calculator", "Android", "zakat-calculator.svg",
     ["A Bangla-first calculator for zakat, ushr", "and fitra."]),
    ("alljobs", "Alljobs, Reimagined", "Android", "alljobs.png",
     ["Government job circulars, admit cards and", "results from Bangladesh, with alerts."]),
]

# Design system tokens per theme
THEMES = {
    "light": {"surface": "#F6F8FA", "border": "#D0D7DE", "ink": "#1F2328", "muted": "#59636E", "accent": "#3A10AD"},
    "dark": {"surface": "#161B22", "border": "#30363D", "ink": "#E6EDF3", "muted": "#9198A1", "accent": "#B4ADFF"},
}
FILL_PRIMARY = "#6B4AFF"  # brand-500

W, H, PAD, ICON = 400, 156, 22, 52
TITLE = ("Sora", 600, 20)
BODY = ("Sora", 400, 15.5)
LABEL = ("JetBrains Mono", 600, 12.5)

# Round link buttons that are not brand logos: file name, label, icon
LINKS = [
    ("portfolio", "Portfolio", "globe"),
    ("blog", "Blog", "article"),
    ("cv", "CV", "file-user"),
    ("email", "Email", "envelope"),
]


def monk(name, x, y, size, color):
    svg = (HERE / "icon-monks" / f"{name}.svg").read_text(encoding="utf-8")
    box = float(re.search(r'viewBox="0 0 ([\d.]+)', svg).group(1))
    body = re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S).group(1)
    return f'<g transform="translate({x} {y}) scale({size / box:.5f})" fill="{color}">{body}</g>'


def app_icon(name):
    """The app icon as a data URI; bitmaps are cut to 2x display size."""
    path = HERE / "app-icons" / name
    if path.suffix == ".svg":
        kind, data = "svg+xml", path.read_bytes()
    else:
        image = Image.open(path).convert("RGBA").resize((ICON * 2, ICON * 2), Image.LANCZOS)
        out = io.BytesIO()
        image.save(out, "PNG", optimize=True)
        kind, data = "png", out.getvalue()
    return f"data:image/{kind};base64,{base64.b64encode(data).decode('ascii')}"


def card(project, theme):
    slug, name, platform, icon, lines = project
    t = THEMES[theme]
    for line in lines:
        if text_width(*BODY, line) > W - 2 * PAD:
            raise SystemExit(f"{slug}: line too wide: {line}")
    label = platform.upper()
    style = "".join((
        font_face(*TITLE[:2], name),
        font_face(*BODY[:2], "".join(lines)),
        font_face(*LABEL[:2], label),
    ))
    x = PAD + ICON + 14
    body = "".join(
        f'<text x="{PAD}" y="{107 + i * 23}" font-family="Sora, sans-serif" font-size="{BODY[2]}" fill="{t["muted"]}">{escape(line)}</text>'
        for i, line in enumerate(lines)
    )
    title = escape(name)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{title}">
<title>{title}</title>
<style>{style}</style>
<clipPath id="i"><rect x="{PAD}" y="20" width="{ICON}" height="{ICON}" rx="12"/></clipPath>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="11.5" fill="{t["surface"]}" stroke="{t["border"]}"/>
<image x="{PAD}" y="20" width="{ICON}" height="{ICON}" clip-path="url(#i)" href="{app_icon(icon)}"/>
<text x="{x}" y="43" font-family="Sora, sans-serif" font-size="{TITLE[2]}" font-weight="{TITLE[1]}" letter-spacing="-0.2" fill="{t["ink"]}">{title}</text>
<text x="{x}" y="64" font-family="'JetBrains Mono', monospace" font-size="{LABEL[2]}" font-weight="{LABEL[1]}" letter-spacing="0.6" fill="{t["accent"]}">{escape(label)}</text>
{monk("arrow-up-right", W - PAD - 20, 24, 20, t["accent"])}
{body}
</svg>
'''


def link(label, icon):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="40" height="47" viewBox="0 -7 40 47" role="img" aria-label="{label}">'
            f'<title>{label}</title><circle cx="20" cy="20" r="20" fill="{FILL_PRIMARY}"/>{monk(icon, 9, 9, 22, "#FFFFFF")}</svg>\n')


def main():
    out = ASSETS / "cards"
    out.mkdir(parents=True, exist_ok=True)
    for project in PROJECTS:
        for theme in THEMES:
            (out / f"{project[0]}-{theme}.svg").write_text(card(project, theme), encoding="utf-8", newline="\n")
    for name, label, icon in LINKS:
        (ASSETS / "icons" / f"{name}.svg").write_text(link(label, icon), encoding="utf-8", newline="\n")
    print(f"Wrote {len(PROJECTS) * len(THEMES)} cards and {len(LINKS)} link icons")


if __name__ == "__main__":
    main()
