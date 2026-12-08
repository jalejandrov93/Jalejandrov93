#!/usr/bin/env python3
"""Build the animated profile banner (dark and light variants).

GitHub serves README images in a sandbox that blocks scripts and external
fonts, so every piece of text is converted to vector paths at build time and
all motion is plain CSS inside the SVG.

The banner draws agent-hub as a transit map: a request leaves Claude Code,
reaches the agent-hub interchange and fans out to three coding agents.

Requirements: fonttools, uharfbuzz, and the Overpass variable font
(OFL, https://github.com/google/fonts/tree/main/ofl/overpass).

Usage:
    python scripts/build_banner.py --font path/to/Overpass[wght].ttf
"""

from __future__ import annotations

import argparse
import io
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

WIDTH, HEIGHT = 1280, 360

THEMES = {
    "dark": {
        "bg": "#15171B",
        "border": "#262A30",
        "text": "#ECEFE8",
        "muted": "#9AA198",
        "line": "#343940",
        "pulse": "#A3E635",
        "lime": "#A3E635",
        "mark": "#ECEFE8",
    },
    "light": {
        "bg": "#F7F8F5",
        "border": "#DCE0D6",
        "text": "#15171B",
        "muted": "#596057",
        "line": "#D2D7CC",
        "pulse": "#65A30D",
        "lime": "#A3E635",
        "mark": "#15171B",
    },
}

# CodeByJav isotipo (CJ monogram), viewBox 0 0 456 365 after its own translate.
LOGO_PATHS = (
    "M432 35L360 125L200 125C190 125 181 130 174 137L144 169C137 177 133 190 133 204"
    "L133 279C133 291 140 298 151 298L240 298C244 298 245 301 242 305L168 391"
    "C165 394 161 395 156 395L143 395C111 395 82 382 61 357C45 338 36 315 35 292"
    "L35 194C35 176 42 160 54 148L139 60C156 44 177 35 200 35Z",
    "M355 151L425 151C426 151 427 152 427 154L427 303C427 311 424 318 418 325"
    "L372 377C362 389 349 396 334 396L209 396C206 396 205 394 207 391L279 308"
    "C282 305 285 304 290 304L328 304C336 304 341 298 341 290L341 165"
    "C341 157 347 151 355 151Z",
)


class Typesetter:
    """Shapes text with HarfBuzz (kerning included) and returns SVG paths."""

    def __init__(self, font_path: Path, weight: int):
        font = TTFont(font_path)
        instantiateVariableFont(font, {"wght": weight}, inplace=True)
        buffer = io.BytesIO()
        font.save(buffer)
        self.font = TTFont(io.BytesIO(buffer.getvalue()))
        self.glyphs = self.font.getGlyphSet()
        self.order = self.font.getGlyphOrder()
        self.upem = self.font["head"].unitsPerEm
        self.hb_font = hb.Font(hb.Face(buffer.getvalue()))

    def measure(self, text: str, size: float) -> float:
        return sum(p.x_advance for p in self._shape(text)[1]) * size / self.upem

    def path(self, text: str, size: float, x: float, y: float, anchor: str = "start") -> str:
        infos, positions = self._shape(text)
        scale = size / self.upem
        width = sum(p.x_advance for p in positions) * scale
        if anchor == "end":
            x -= width
        elif anchor == "middle":
            x -= width / 2
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        cursor = 0
        for info, pos in zip(infos, positions):
            gx = x + (cursor + pos.x_offset) * scale
            gy = y - pos.y_offset * scale
            name = self.order[info.codepoint]
            self.glyphs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, gx, gy)))
            cursor += pos.x_advance
        return pen.getCommands()

    def _shape(self, text: str):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb_font, buf, {"kern": True, "liga": True})
        return buf.glyph_infos, buf.glyph_positions


def build(theme: dict, heavy: Typesetter, regular: Typesetter, semi: Typesetter) -> str:
    t = theme
    text = []

    def add(ts: Typesetter, s: str, size: float, x: float, y: float, cls: str, anchor="start"):
        text.append(f'<path class="{cls}" d="{ts.path(s, size, x, y, anchor)}"/>')

    # Left column: identity.
    add(heavy, "Alejandro Vásquez", 62, 56, 182, "ink")
    add(regular, "Full-stack engineer and system architect.", 23, 58, 228, "ink")
    add(regular, "I build AI agent tooling, automation and public-sector platforms.", 23, 58, 260, "ink")
    add(semi, "IT Lead at Liceo Taller San Miguel", 16, 58, 316, "muted")
    lead_w = semi.measure("IT Lead at Liceo Taller San Miguel", 16)
    add(semi, "Pereira, Colombia", 16, 58 + lead_w + 28, 316, "muted")

    # Right column: the transit map.
    add(semi, "Claude Code", 17, 784, 102, "muted", "end")
    add(semi, "agent-hub", 17, 954, 218, "muted", "end")
    for label, y in (("agy", 122), ("opencode", 182), ("copilot", 242)):
        add(semi, label, 17, 1160, y, "muted")

    routes = {
        "in": "M800 96H904L962 154",
        "agy": "M1000 176L1060 116H1138",
        "opencode": "M1000 176H1138",
        "copilot": "M1000 176L1060 236H1138",
    }
    lines = "".join(f'<path class="track" d="{d}"/>' for d in routes.values())
    pulses = (
        f'<path class="pulse p-in" pathLength="100" d="{routes["in"]}"/>'
        f'<path class="pulse p-out" style="animation-delay:0s" pathLength="100" d="{routes["agy"]}"/>'
        f'<path class="pulse p-out" style="animation-delay:.14s" pathLength="100" d="{routes["opencode"]}"/>'
        f'<path class="pulse p-out" style="animation-delay:.28s" pathLength="100" d="{routes["copilot"]}"/>'
    )
    stations = (
        '<circle class="origin" cx="800" cy="96" r="8"/>'
        '<circle class="stop" style="animation-delay:0s" cx="1146" cy="116" r="8"/>'
        '<circle class="stop" style="animation-delay:.14s" cx="1146" cy="176" r="8"/>'
        '<circle class="stop" style="animation-delay:.28s" cx="1146" cy="236" r="8"/>'
    )
    hub = '<rect class="hub" x="960" y="156" width="40" height="40" rx="10"/>'

    logo = (
        '<g transform="translate(56 50) scale(0.1534)">'
        f'<g transform="translate(-34 -34)"><path class="mark" d="{LOGO_PATHS[0]}"/>'
        f'<path class="mark" d="{LOGO_PATHS[1]}"/>'
        '<rect class="lime" x="422" y="329" width="67" height="68" rx="16"/></g></g>'
    )

    style = f"""
    .ink{{fill:{t['text']}}} .muted{{fill:{t['muted']}}} .mark{{fill:{t['mark']}}} .lime{{fill:{t['lime']}}}
    .track{{fill:none;stroke:{t['line']};stroke-width:4;stroke-linecap:round;stroke-linejoin:round}}
    .pulse{{fill:none;stroke:{t['pulse']};stroke-width:4;stroke-linecap:round;stroke-dasharray:16 240;stroke-dashoffset:20}}
    .p-in{{animation:travel-in 7s linear infinite}}
    .p-out{{animation:travel-out 7s linear infinite}}
    .origin{{fill:{t['pulse']};stroke:{t['bg']};stroke-width:3}}
    .stop{{fill:{t['bg']};stroke:{t['muted']};stroke-width:3;animation:arrive 7s linear infinite}}
    .hub{{fill:{t['lime']};transform-box:fill-box;transform-origin:center;animation:interchange 7s ease-out infinite}}
    @keyframes travel-in{{0%{{stroke-dashoffset:20}}14%,100%{{stroke-dashoffset:-120}}}}
    @keyframes travel-out{{0%,17%{{stroke-dashoffset:20}}31%,100%{{stroke-dashoffset:-120}}}}
    @keyframes interchange{{0%,13%{{transform:scale(1)}}16%{{transform:scale(1.16)}}21%,100%{{transform:scale(1)}}}}
    @keyframes arrive{{0%,29%{{fill:{t['bg']};stroke:{t['muted']}}}31%,82%{{fill:{t['pulse']};stroke:{t['pulse']}}}90%,100%{{fill:{t['bg']};stroke:{t['muted']}}}}}
    @media (prefers-reduced-motion:reduce){{
      .pulse{{display:none}} .hub,.stop{{animation:none}} .stop{{fill:{t['pulse']};stroke:{t['pulse']}}}
    }}"""

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
        f'viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="t d">'
        '<title id="t">Alejandro Vásquez</title>'
        '<desc id="d">Full-stack engineer and system architect building AI agent tooling, automation '
        "and public-sector platforms. An animated map shows a request travelling from Claude Code "
        "through agent-hub to the agy, opencode and copilot coding agents.</desc>"
        f"<style>{style}</style>"
        f'<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="20" '
        f'fill="{t["bg"]}" stroke="{t["border"]}"/>'
        f"{logo}{lines}{pulses}{hub}{stations}{''.join(text)}</svg>\n"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--font", type=Path, required=True, help="Overpass variable font (.ttf)")
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent.parent / "assets")
    args = parser.parse_args()

    heavy = Typesetter(args.font, 800)
    regular = Typesetter(args.font, 400)
    semi = Typesetter(args.font, 600)
    args.out.mkdir(parents=True, exist_ok=True)
    for name, theme in THEMES.items():
        target = args.out / f"banner-{name}.svg"
        target.write_text(build(theme, heavy, regular, semi), encoding="utf-8")
        print(f"wrote {target} ({target.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
