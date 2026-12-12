#!/usr/bin/env python3
"""Build the site icons from one drawing: Ely's initials, EM, on a pine-green
tile (Ely chose it on Dec 12, 2026, replacing the San Francisco Peaks).
Concepts and brief: drafts/icons/ (git-ignored).

Writes:
    images/icon.svg              tab icon for browsers that take SVG
    favicon.ico                  16, 32 and 48 px, for everything else
    images/favicon-32.png        32 px PNG
    images/apple-touch-icon.png  180 px, square (iOS rounds the corners)
    images/icon-192.png, icon-512.png   for site.webmanifest (Android home
                                 screen; "maskable", so the letters stay inside
                                 the safe circle)
    site.webmanifest             name, colours and icons for "Add to Home Screen"
    assets/img/mark.svg          header mark, used as a CSS mask so it takes
                                 the theme's accent colour (see .brand::before)

Needs rsvg-convert (librsvg; `brew install librsvg`) and Pillow:
    python3 scripts/build_icons.py
"""
import io
import json
import subprocess
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PINE, PAPER = "#2f6b4f", "#faf8f3"         # --accent in site.css; the letters' cream
BG = "#f3eee2"                             # --bg in site.css: the manifest's splash colour
# E and M as filled outlines on the 32 x 32 grid: 2.6-unit strokes, 16 units
# tall (y 8 to 24), from x 6 to 26 so the margins match. One closed shape per
# letter, so they can also be cut out of the tile (MARK, even-odd fill).
E = "M6 8H13V10.6H8.6V14.7H12.2V17.3H8.6V21.4H13V24H6Z"
M = "M15.5 24V8H18.2L20.75 13.4L23.3 8H26V24H23.4V13.8L21.9 17.3H19.6L18.1 13.8V24Z"
EM = E + M
TILE = "M7 0H25A7 7 0 0 1 32 7V25A7 7 0 0 1 25 32H7A7 7 0 0 1 0 25V7A7 7 0 0 1 7 0Z"


def svg(body, view="0 0 32 32"):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view}">{body}</svg>\n'


ICON = svg(f'<rect width="32" height="32" rx="7" fill="{PINE}"/>'
           f'<path fill="{PAPER}" d="{EM}"/>')
# square, with the letters drawn smaller so they sit inside iOS's rounded
# corners and Android's maskable safe circle
TOUCH = svg(f'<rect width="32" height="32" fill="{PINE}"/>'
            f'<path fill="{PAPER}" transform="translate(16 16) scale(.78) translate(-16 -16)" d="{EM}"/>')
# tile with the letters cut out: opaque where the accent shows
MARK = svg(f'<path fill="#000" fill-rule="evenodd" d="{TILE}{EM}"/>')


def png(src, size):
    out = subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size)],
                         input=src.encode(), capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(out)).convert("RGBA")


def main():
    (ROOT / "images" / "icon.svg").write_text(ICON, encoding="utf-8")
    (ROOT / "assets" / "img" / "mark.svg").write_text(MARK, encoding="utf-8")
    png(ICON, 32).save(ROOT / "images" / "favicon-32.png", optimize=True)
    png(TOUCH, 180).convert("RGB").save(ROOT / "images" / "apple-touch-icon.png", optimize=True)
    # each size rendered directly, not scaled down from 48, so 16 px stays sharp
    png(ICON, 48).save(ROOT / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)],
                       append_images=[png(ICON, 16), png(ICON, 32)])
    for n in (192, 512):
        png(TOUCH, n).convert("RGB").save(ROOT / "images" / f"icon-{n}.png", optimize=True)
    manifest = {
        "name": "Ely F. Miller", "short_name": "Ely Miller",
        "start_url": "/", "scope": "/", "display": "minimal-ui",
        "theme_color": PINE, "background_color": BG,
        "icons": [{"src": f"/images/icon-{n}.png", "sizes": f"{n}x{n}", "type": "image/png",
                   "purpose": "any maskable"} for n in (192, 512)],
    }
    (ROOT / "site.webmanifest").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print("wrote images/icon.svg, favicon.ico, images/favicon-32.png, "
          "images/apple-touch-icon.png, images/icon-192.png, images/icon-512.png, "
          "site.webmanifest, assets/img/mark.svg")


if __name__ == "__main__":
    main()
