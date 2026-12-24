"""Build every picture of the profile README into assets/.

Text is drawn as outlines because GitHub shows SVG images without web fonts.
All motion is CSS inside each SVG and stops under prefers-reduced-motion.

    pip install fonttools brotli uharfbuzz
    python scripts/build_assets.py
"""
import io
from math import hypot
from pathlib import Path

import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

HERE = Path(__file__).parent
OUT = HERE.parent / "assets"
LIME, INK = "#A3E635", "#10130E"
THEMES = {
    "dark": dict(bg="#0E110C", on="#F1F3EE", off="#2B3126", slot="#1A1E16", muted="#A9B19F", edge="#2B3126"),
    "light": dict(bg="#DDE3D5", on="#10130E", off="#C3CBB8", slot="#D0D7C6", muted="#4A5144", edge="#C3CBB8"),
}

class Type:
    def __init__(s, file, w, tracking=0):
        f = TTFont(HERE / "fonts" / file); f.flavor = None
        instantiateVariableFont(f, {"wght": w}, inplace=True)
        b = io.BytesIO(); f.save(b); s.f = TTFont(io.BytesIO(b.getvalue()))
        s.gs, s.order, s.upem = s.f.getGlyphSet(), s.f.getGlyphOrder(), s.f["head"].unitsPerEm
        s.track = tracking * s.upem
        s.h = hb.Font(hb.Face(b.getvalue()))
    def path(s, text, size, x, y, anchor="start"):
        buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties(); hb.shape(s.h, buf, {"kern": True})
        k = size / s.upem; w = sum(p.x_advance + s.track for p in buf.glyph_positions) * k
        x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
        pen = SVGPathPen(s.gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip(".")); c = 0
        for i, p in zip(buf.glyph_infos, buf.glyph_positions):
            assert i.codepoint, f"missing glyph in {text!r}"
            s.gs[s.order[i.codepoint]].draw(TransformPen(pen, (k, 0, 0, -k, x + (c + p.x_offset) * k, y)))
            c += p.x_advance + s.track
        return pen.getCommands()
    def width(s, text, size):
        buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties(); hb.shape(s.h, buf, {"kern": True})
        return sum(p.x_advance + s.track for p in buf.glyph_positions) * size / s.upem
    def wrap(s, text, size, width, balance=True):
        lines = [""]
        for word in text.split():
            trial = (lines[-1] + " " + word).strip()
            if s.width(trial, size) <= width: lines[-1] = trial
            else: lines.append(word)
        if balance and len(lines) > 1:
            while width > 60 and len(s.wrap(text, size, width - 6, False)) == len(lines): width -= 6
            return s.wrap(text, size, width, False)
        return lines
    def rise(s, text, size, x, y, fill, start=0):
        """One path per letter; each comes up once when the picture opens."""
        out = []
        for i, c in enumerate(text):
            if c != " ": out.append(f'<path class="r" style="animation-delay:{start + i * .035:.3f}s" fill="{fill}" d="{s.path(c, size, x + s.width(text[:i + 1], size) - s.width(c, size), y)}"/>')
        return "".join(out)
RISE = "@keyframes rise{from{transform:translateY(46px);opacity:0}}.r{animation:rise .6s cubic-bezier(.23,1,.32,1) backwards}"
# Names use Bricolage Grotesque; everything else uses Geist.
HEAVY = Type("BricolageGrotesque-latin.woff2", 800, -.02)
REG, SEMI = (Type("Geist-latin.woff2", w) for w in (400, 600))

# box: x, y, w, h of the whole mark. key: x, y, size of the lime square.
MARKS = {
 "codedbyjav": dict(box=(34,34,455,363), key=(422,329.5,67), d=["M432 35L360 125L200 125C190 125 181 130 174 137L144 169C137 177 133 190 133 204L133 279C133 291 140 298 151 298L240 298C244 298 245 301 242 305L168 391C165 394 161 395 156 395L143 395C111 395 82 382 61 357C45 338 36 315 35 292L35 194C35 176 42 160 54 148L139 60C156 44 177 35 200 35Z","M355 151L425 151C426 151 427 152 427 154L427 303C427 311 424 318 418 325L372 377C362 389 349 396 334 396L209 396C206 396 205 394 207 391L279 308C282 305 285 304 290 304L328 304C336 304 341 298 341 290L341 165C341 157 347 151 355 151Z"]),
 "agent-hub": dict(box=(35,35,396,360), key=(190,172,86), d=["M316 35Q322 35 318.3 39.7L256.2 117.2Q250 125 240 125L206 125Q176 125 155.6 147L145.4 158Q125 180 125 210L125 289Q125 305 141 305L237 305Q243 305 239.2 309.6L174.4 387.3Q168 395 158 395L154 395Q140 395 129.4 385.9L86.2 348.9Q35 305 35 237.5L35 220Q35 170 69 133.3L119.2 79Q160 35 220 35Z","M351.3 39.7Q355 35 361 35L417 35Q431 35 431 49L431 381Q431 395 417 395L208 395Q202 395 205.8 390.4L270.6 312.7Q277 305 287 305L327 305Q341 305 341 291L341 135Q341 125 331 125L289 125Q283 125 286.7 120.3Z"]),
 "Bitácora": dict(box=(35,20,360,369), key=(165,20,72), d=["M49 20H111Q125 20 125 34V283Q125 299 141 299H215Q221 299 217.2 303.6L152.4 381.3Q146 389 136 389H100Q80 389 66 375L49 358Q35 344 35 324V34Q35 20 49 20Z","M165 119H240Q290 119 325 154L360 189Q395 224 395 262Q395 300 366 330L336 361Q309 389 270 389H186Q180 389 183.8 384.4L248.6 306.7Q255 299 265 299Q281 299 291 288L298 280Q305 272 305 260Q305 247 296 238L280 222Q267 209 249 209H165Q155 209 155 199V129Q155 119 165 119Z"]),
 "Bitvora": dict(box=(35,20,360,364), key=(165,60,100), d=["M125 154.6Q125 176.6 139.1 193.5L241.3 316.1Q249 325.3 249 337.3L249 370.1Q249 384.1 235 384.1L197 384.1Q181 384.1 170.8 371.8L52.9 230.5Q35 209 35 181L35 34Q35 20 49 20L111 20Q125 20 125 34Z","M395 181Q395 209 377.1 230.5L296.9 326.7Q291.7 332.8 286.6 326.7L238.4 268.8Q233.2 262.7 238.4 256.5L290.9 193.5Q305 176.6 305 154.6L305 34Q305 20 319 20L381 20Q395 20 395 34Z"]),
 "TransfiPRO": dict(box=(35,20,350,369), key=(258,142,96), d=["M139 20H201Q215 20 215 34V178Q215 188 208.6 195.7L134.6 284.4Q125 296 125 281V249Q125 235 111 235H49Q35 235 35 221V159Q35 145 49 145H111Q125 145 125 131V34Q125 20 139 20Z","M205.4 249.1Q215 237.6 215 252.6V275Q215 299 239 299H381Q387 299 383.2 303.6L318.4 381.3Q312 389 302 389H195Q175 389 161 375L136 350Q129 343 135.4 335.3Z"]),
}
n = lambda v: f"{v:.2f}".rstrip("0").rstrip(".")

def key(limb, cls="", legs=True, hand=True):
    """Key, drawn on a 100 unit body centred on 0,0. Feet touch y=74."""
    limbs = (f'<g class="legs" fill="none" stroke="{limb}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"><path d="M-20 44V67.500H-25"/><path d="M20 44V67.500H25"/></g>' if legs else "")
    arms = (f'<g class="arms" fill="none" stroke="{limb}" stroke-width="13" stroke-linecap="round"><path d="M-46 10L-66 26"/><g class="hand"><path d="M46 8L68 -12"/></g></g>' if hand else "")
    return (f'<g class="body {cls}">{limbs}{arms}<rect x="-50" y="-50" width="100" height="100" rx="23" fill="{LIME}"/>'
            f'<g class="gaze"><g class="eyes" fill="{INK}"><rect x="-27" y="-22" width="14" height="32" rx="7"/><rect x="13" y="-22" width="14" height="32" rx="7"/></g></g></g>')

def kf(name, T, frames):
    """frames: (second, css, easing or None)"""
    out = []
    for f in frames:
        t, css, ease = (*f, None)[:3]
        out.append(f"{n(100*t/T)}%{{{css}{';animation-timing-function:'+ease if ease else ''}}}")
    return f"@keyframes {name}{{{''.join(out)}}}"
UP, DOWN = "cubic-bezier(.2,.7,.4,1)", "cubic-bezier(.6,0,.85,.4)"

def svg(w, h, title, desc, css, body, bg, edge):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d"><title id="t">{title}</title><desc id="d">{desc}</desc>'
            f'<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
            f'<defs><clipPath id="c"><rect width="{w}" height="{h}" rx="20"/></clipPath></defs><g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{bg}"/>{body}</g></svg>\n')

BLINK = "@keyframes blink{0%,93%,100%{transform:scaleY(1)}96%{transform:scaleY(.1)}}.eyes{transform-origin:0 -6px;animation:blink 3.7s infinite}"

def place(name, x, base, h):
    m = MARKS[name]; bx, by, bw, bh = m["box"]; s = h / bh; kx, ky, ks = m["key"]
    tx, ty = x - bx * s, base - (by + bh) * s
    return dict(name=name, s=s, tx=tx, ty=ty, w=bw * s, x=x, top=base - h, kx=tx + (kx + ks / 2) * s, ky=ty + (ky + ks / 2) * s, ks=ks * s)

def story(t, W, H, slots, big, labels):
    """Key stands on the last mark, dives, turns every mark on, and climbs back."""
    home = slots[-1]; stand = (home["x"] + home["w"] * .5, home["top"] - 74 * big)
    X, Y, S, L, G, Q = [], [], [], [], [], []
    X.append((0, stand[0])); Y.append((0, stand[1], None)); S.append((0, big)); L.append((0, 1)); G.append((0, 0)); G.append((.8, 0)); G.append((1, -9)); G.append((1.8, -9)); G.append((2, 0)); Q.append((0, 1, 1))
    Q += [(2.75, 1, 1), (3.0, 1.14, .82), (3.2, .9, 1.12), (3.5, 1, 1)]
    X.append((3.05, stand[0])); X.append((3.95, stand[0])); Y += [(3.05, stand[1], UP), (3.35, stand[1] - 46, DOWN), (3.95, H + 140, None)]
    S += [(3.05, big), (3.95, big * .8)]
    f = slots[0]; X += [(4.0, f["kx"])]; Y += [(4.05, H + 140, UP), (4.5, f["top"] - 16, DOWN), (4.8, f["ky"], None)]; S += [(4.0, .6), (4.5, .54), (4.8, f["ks"] / 100)]
    lit = [4.8]; time = 4.8
    L += [(4.6, 1), (4.8, 0)]; Q += [(4.78, 1, 1), (4.88, 1.18, .8), (5.05, 1, 1)]
    for a, b in zip(slots, slots[1:]):
        go = time + 1.25; end = go + .7
        look = 11 if b["kx"] > a["kx"] else -11
        G += [(time + .15, 0), (time + .35, -11), (time + .7, -11), (time + .9, look), (end - .1, look), (end + .05, 0)]
        X += [(go, a["kx"]), (end, b["kx"])]; Y += [(go, a["ky"], UP), (go + .35, min(a["top"], b["top"]) - 18, DOWN), (end, b["ky"], None)]
        S += [(go, a["ks"] / 100), (go + .35, .54), (end, b["ks"] / 100)]; L += [(go, 0), (go + .1, 1), (end - .15, 1), (end, 0)]
        Q += [(go - .15, 1, 1), (go, 1.12, .84), (go + .15, .92, 1.1), (end - .02, 1, 1), (end + .08, 1.18, .8), (end + .25, 1, 1)]
        lit.append(end); time = end
    go = time + 1.4; end = go + .75; T = end + 1.6
    X += [(go, home["kx"]), (end, stand[0]), (T, stand[0])]; Y += [(go, home["ky"], UP), (go + .42, stand[1] - 60, DOWN), (end, stand[1], None), (T, stand[1], None)]
    S += [(go, home["ks"] / 100), (go + .42, big), (T, big)]; L += [(go, 0), (go + .12, 1), (T, 1)]; G += [(T, 0)]
    Q += [(go - .15, 1, 1), (go, 1.12, .84), (go + .15, .92, 1.1), (end, 1, 1), (end + .1, 1.16, .82), (end + .3, 1, 1), (T, 1, 1)]
    hop = lambda a: f"transform:translateY({n(a)}px)"
    css = [kf("x", T, [(a, f"transform:translateX({n(b)}px)") for a, b in X]), kf("y", T, [(a, hop(b), e) for a, b, e in Y]),
           kf("s", T, [(a, f"transform:scale({n(b)})") for a, b in S]), kf("legs", T, [(a, f"transform:scaleY({b})") for a, b in L]), kf("arms", T, [(a, f"opacity:{b}") for a, b in L]),
           kf("gaze", T, [(a, f"transform:translateX({b}px)") for a, b in G]), kf("q", T, [(a, f"transform:scale({b},{c})") for a, b, c in Q]),
           kf("wave", T, [(0, "transform:rotate(0)"), (.5, "transform:rotate(0)"), (.75, "transform:rotate(-32deg)"), (1, "transform:rotate(8deg)"), (1.25, "transform:rotate(-32deg)"), (1.5, "transform:rotate(8deg)"), (1.8, "transform:rotate(0)"), (T, "transform:rotate(0)")])]
    A = f"{n(T)}s linear infinite"
    css.append(f".kx{{transform:translateX({n(stand[0])}px);animation:x {A}}}.ky{{transform:translateY({n(stand[1])}px);animation:y {A}}}.ks{{transform:scale({big});animation:s {A}}}"
               f".body{{transform-origin:0 60px;animation:q {A}}}.legs{{transform-origin:0 44px;animation:legs {A}}}.arms{{animation:arms {A}}}.hand{{transform-origin:46px 8px;animation:wave {A}}}.gaze{{animation:gaze {A}}}")
    body = []
    for i, (p, at) in enumerate(zip(slots, lit)):
        m = MARKS[p["name"]]; kx, ky, k = m["key"]; r = k * .23
        css += [kf(f"m{i}", T, [(0, f"fill:{t['on']}"), (3.7, f"fill:{t['on']}"), (3.95, f"fill:{t['off']}"), (at, f"fill:{t['off']}"), (at + .12, f"fill:{t['on']}"), (T, f"fill:{t['on']}")]),
                kf(f"k{i}", T, [(0, "opacity:1"), (3.7, "opacity:1"), (3.95, "opacity:0"), (at, "opacity:0"), (at + .02, "opacity:1"), (T, "opacity:1")]), f".m{i}{{fill:{t['on']};animation:m{i} {A}}}.k{i}{{animation:k{i} {A}}}"]
        body.append(f'<g transform="translate({n(p["tx"])} {n(p["ty"])}) scale({p["s"]:.4f})"><g class="m{i}">' + "".join(f'<path d="{d}"/>' for d in m["d"]) + f'</g><rect x="{kx}" y="{ky}" width="{k}" height="{k}" rx="{n(r)}" fill="{t["slot"]}"/><rect class="k{i}" x="{kx}" y="{ky}" width="{k}" height="{k}" rx="{n(r)}" fill="{LIME}"/></g>')
        if labels: body.append(f'<path fill="{t["muted"]}" d="{SEMI.path(p["name"], 19, p["x"], labels)}"/>')
    body.append(f'<g class="kx"><g class="ky"><g class="ks">{key(t["on"])}</g></g></g>')
    return "".join(css) + BLINK + RISE, "".join(body)

ABOUT = "Full-stack engineer and system architect."
def cover(t):
    W, H, base, h = 1280, 540, 462, 178
    order = ["agent-hub", "Bitácora", "Bitvora", "TransfiPRO", "codedbyjav"]
    ws = [MARKS[o]["box"][2] * h / MARKS[o]["box"][3] for o in order]; gap = (W - 128 - sum(ws)) / 4; x = 64; slots = []
    for o, w in zip(order, ws): slots.append(place(o, x, base, h)); x += w + gap
    css, body = story(t, W, H, slots, 1.05, 502)
    text = (f'{HEAVY.rise("Alejandro Vásquez", 76, 61, 122, t["on"])}<path fill="{t["on"]}" d="{REG.path(ABOUT, 27, 64, 176)}"/>'
            f'<path fill="{t["muted"]}" d="{REG.path("AI agent tooling, automation and public-sector platforms.", 27, 64, 212)}"/>')
    return svg(W, H, "Alejandro Vásquez", ABOUT + " Key, a small lime square with eyes and legs, jumps into the empty slot of five logos and turns each one on: agent-hub, Bitácora, Bitvora, TransfiPRO and codedbyjav.", css, text + body, t["bg"], t["edge"])

def cover_narrow(t):
    W, H = 640, 880
    names = ["agent-hub", "Bitácora", "Bitvora", "TransfiPRO"]
    xs = 48; slots = []
    ws = [MARKS[o]["box"][2] * 112 / MARKS[o]["box"][3] for o in names]; gap = (W - 96 - sum(ws)) / 3
    for o, w in zip(names, ws): slots.append(place(o, xs, 832, 112)); xs += w + gap
    slots.append(place("codedbyjav", 341, 664, 200))
    css, body = story(t, W, H, slots, 1.0, None)
    text = (f'{HEAVY.rise("Alejandro", 88, 44, 116, t["on"])}{HEAVY.rise("Vásquez", 88, 44, 204, t["on"], .2)}'
            f'<path fill="{t["on"]}" d="{REG.path("Full-stack engineer", 34, 48, 262)}"/><path fill="{t["on"]}" d="{REG.path("and system architect.", 34, 48, 304)}"/>')
    return svg(W, H, "Alejandro Vásquez", ABOUT + " Key, a small lime square with eyes and legs, turns on five logos one by one.", css, text + body, t["bg"], t["edge"])

def contact(t, narrow):
    W, H = (640, 520) if narrow else (1280, 300)
    p = place("codedbyjav", 48, 470, 200) if narrow else place("codedbyjav", 820, 252, 204)
    m = MARKS["codedbyjav"]; kx, ky, k = m["key"]
    b = .92; gx, gy = p["kx"] + (120 if narrow else 120), (470 if narrow else 252) - 74 * b
    T = 7
    css = BLINK + kf("look", T, [(0, "transform:translate(0,0)"), (1.6, "transform:translate(0,0)"), (1.9, "transform:translate(-13px,6px)"), (4, "transform:translate(-13px,6px)"), (4.3, "transform:translate(0,0)"), (T, "transform:translate(0,0)")]) \
        + kf("point", T, [(0, "transform:rotate(0)"), (4.4, "transform:rotate(0)"), (4.7, "transform:rotate(-34deg)"), (5, "transform:rotate(8deg)"), (5.3, "transform:rotate(-34deg)"), (5.7, "transform:rotate(0)"), (T, "transform:rotate(0)")]) \
        + kf("hop", T, [(0, "transform:translateY(0)"), (4.4, "transform:translateY(0)", UP), (4.65, "transform:translateY(-22px)", DOWN), (4.9, "transform:translateY(0)"), (T, "transform:translateY(0)")]) \
        + f".gaze{{animation:look {T}s infinite}}.hand{{transform-origin:46px 8px;animation:point {T}s infinite}}.body{{animation:hop {T}s linear infinite}}"
    mark = f'<g transform="translate({n(p["tx"])} {n(p["ty"])}) scale({p["s"]:.4f})" fill="{t["on"]}">' + "".join(f'<path d="{d}"/>' for d in m["d"]) + f'<rect x="{kx+3}" y="{ky+3}" width="{k-6}" height="{k-6}" rx="14" fill="none" stroke="{t["muted"]}" stroke-width="5" stroke-dasharray="11 9"/></g>'
    if narrow: tx = [("What doesn’t fit", 66, 44, 96, HEAVY, "on"), ("together yet?", 66, 44, 164, HEAVY, "on"), ("Bring me the pieces.", 32, 47, 220, REG, "muted")]
    else: tx = [("What doesn’t fit", 68, 61, 112, HEAVY, "on"), ("together yet?", 68, 61, 182, HEAVY, "on"), ("Bring me the pieces: codedbyjav.cc", 27, 64, 236, REG, "muted")]
    text = "".join(f'<path fill="{t[c]}" d="{f.path(a, s, x, y)}"/>' for a, s, x, y, f, c in tx)
    return svg(W, H, "What doesn’t fit together yet?", "The codedbyjav logo with an empty slot. Key stands next to it, looks at the gap and waves.", css, text + mark + f'<g transform="translate({n(gx)} {n(gy)}) scale({b})">{key(t["on"])}</g>', t["bg"], t["edge"])

def poly(pts, r=14):
    """Closed polygon with rounded corners."""
    out = []; N = len(pts)
    for i, (x, y) in enumerate(pts):
        (ax, ay), (bx, by) = pts[i - 1], pts[(i + 1) % N]
        la, lb = hypot(ax - x, ay - y), hypot(bx - x, by - y); q = min(r, la / 2, lb / 2)
        out.append(f'{"L" if i else "M"}{n(x + (ax - x) * q / la)} {n(y + (ay - y) * q / la)}Q{n(x)} {n(y)} {n(x + (bx - x) * q / lb)} {n(y + (by - y) * q / lb)}')
    return "".join(out) + "Z"

def lines(font, rows, size, x, y, step, cls):
    return "".join(f'<path class="{cls}" d="{font.path(r, size, x, y + i * step)}"/>' for i, r in enumerate(rows))

# ---------- The public employment platform ----------
SENA = [
 ("Admin portal", "Back-office portal for agency staff, part of a monorepo of independent apps", "React, TypeScript, Turborepo"),
 ("APE CMS", "Content management for the agency, with its own rich-text editor and renderer suite", "React, TipTap"),
 ("Accessibility", "WCAG hooks, DOM tools and components shared across the apps", "React, TypeScript"),
 ("Identity", "Single sign-on shared by the agency’s applications", "Keycloak, OpenAPI"),
 ("Core services", "The labor-intermediation business logic behind every app", "Go, PostgreSQL"),
 ("Matching engine", "Candidate-to-vacancy matching driven by a trained weight vector", "Python"),
 ("Platform", "Test and production environments, dev containers and repository mirroring", "Kubernetes, Kustomize"),
]
PIECE = {"dark": dict(off="#20261C", slot="#0E110C", text="#F1F3EE", soft="#AAB3A1", lit="#F1F3EE", ltext="#10130E", lsoft="#4A5144"),
         "light": dict(off="#F1F3EE", slot="#C3CBB8", text="#10130E", soft="#4A5144", lit="#10130E", ltext="#F1F3EE", lsoft="#B3BBA9")}

def platform(theme, narrow):
    t, p = THEMES[theme], PIECE[theme]; g, d, k = 6, 40, 60 if narrow else 54; W = 640 if narrow else 1280
    shapes, texts, keys = [], [], []
    if narrow:
        y = 28; x0, x1 = 28, 612; j = 360; H0 = 196
        for i, (name, desc, stack) in enumerate(SENA):
            a, b = y + i * H0, y + (i + 1) * H0 + (40 if i == 6 else 0); top = d if i else 0; low = d if i < 6 else 0
            pts = [(x0, a + top + g)] + ([(j - g, a + top + g), (j + 32 - g, a + g)] if i else []) + [(x1, a + g), (x1, b - g)] + ([(j + 32 + 2, b - g), (j + 2, b + low - g)] if low else []) + [(x0, b + low - g)]
            shapes.append(poly(pts)); ty = a + top + 44 if i else a + 56
            texts.append((HEAVY.path(name, 38, x0 + 26, ty + 8), lines(REG, REG.wrap(desc, 26, 530), 26, x0 + 26, ty + 48, 31, "b"), SEMI.path(stack, 23, x0 + 26, ty + 119)))
            keys.append((x1 - 26 - k / 2, a + g + 22 + k / 2))
        H = y * 2 + 7 * H0 + 40
    else:
        X0, X1 = 36, 1244
        def row(y0, y1, cuts):
            ym = y0 + (y1 - y0) * .42; edges = [None, *cuts, None]
            for l, r in zip(edges, edges[1:]):
                L = [(X0, y1), (X0, y0)] if l is None else [(l - d + g, y1), (l - d + g, ym + 50), (l + g, ym), (l + g, y0)]
                R = [(X1, y0), (X1, y1)] if r is None else [(r - g, y0), (r - g, ym), (r - d - g, ym + 50), (r - d - g, y1)]
                yield poly(L + R), (X0 if l is None else l + g), (X1 if r is None else r - g)
        rows = [(36, 224, [640]), (236, 348, []), (360, 580, [404, 806]), (592, 704, [])]; H = 740; i = 0
        for y0, y1, cuts in rows:
            for path, xa, xb in row(y0, y1, cuts):
                name, desc, stack = SENA[i]; i += 1; x = xa + 28; shapes.append(path)
                if cuts:
                    b = lines(REG, REG.wrap(desc, 23.5, xb - xa - 56 - (d if xb < X1 else k)), 23.5, x, y0 + 92, 30, "b")
                    texts.append((HEAVY.path(name, 35, x, y0 + 54), b, SEMI.path(stack, 20.5, x, y1 - 22))); keys.append((xb - 22 - k / 2, y0 + 16 + k / 2))
                else:
                    texts.append((HEAVY.path(name, 35, x, y0 + 50), lines(REG, [desc], 23.5, x, y0 + 86, 30, "b"), SEMI.path(stack, 20.5, xb - 110, y0 + 50, "end"))); keys.append((xb - 26 - k / 2, (y0 + y1) / 2))
    stay, hop = 1.5, .62; step = stay + hop; T = step * 7; A = f"{n(T)}s linear infinite"; s = k / 100
    Xs, Ys, Q, L, G = [], [], [], [], []; css = []; body = []
    for i, (kx, ky) in enumerate(keys):
        a = i * step; e = a + stay; z = a + step; nx, ny = keys[(i + 1) % 7]
        Xs += [(a, kx), (e, kx)]; Ys += [(a, ky, None), (e, ky, UP), (e + hop * .5, min(ky, ny) - 46, DOWN)]
        Q += [(a, 1.02, .98), (a + .09, 1.16, .82), (a + .26, 1, 1), (e - .16, 1, 1), (e, 1.12, .84), (e + .12, .93, 1.09)]
        L += [(a, 0), (e, 0), (e + .1, 1), (z - .12, 1)]; look = 12 if nx > kx + 5 else -12 if nx < kx - 5 else 0
        G += [(a, 0), (a + .35, 0), (a + .5, -11), (a + .95, -11), (a + 1.1, look), (z - .05, look)]
        for q, off, lit in (("p", p["off"], p["lit"]), ("t", p["text"], p["ltext"]), ("u", p["soft"], p["lsoft"])):
            fr = [(0, off), (a, off), (a + .1, lit), (e, lit), (e + .16, off), (T, off)] if i else [(0, lit), (e, lit), (e + .16, off), (T - .02, off), (T, lit)]
            css.append(kf(f"{q}{i}", T, [(x, f"fill:{c}") for x, c in fr]) + f".{q}{i}{{animation:{q}{i} {A}}}")
        rest = i == 0; name, b, stack = texts[i]; c = lambda q: p[{"p": "lit", "t": "ltext", "u": "lsoft"}[q]] if rest else p[{"p": "off", "t": "text", "u": "soft"}[q]]
        body.append(f'<path class="p{i}" fill="{c("p")}" d="{shapes[i]}"/><rect x="{n(kx - k / 2)}" y="{n(ky - k / 2)}" width="{k}" height="{k}" rx="{n(k * .23)}" fill="{p["slot"]}"/>'
                    f'<g class="t{i}" fill="{c("t")}"><path d="{name}"/>{b}</g><path class="u{i}" fill="{c("u")}" d="{stack}"/>')
    Xs.append((T, keys[0][0])); Ys.append((T, keys[0][1], None)); Q.append((T, 1.02, .98)); L.append((T, 0)); G.append((T, 0))
    css += [kf("x", T, [(a, f"transform:translateX({n(b)}px)") for a, b in Xs]), kf("y", T, [(a, f"transform:translateY({n(b)}px)", e) for a, b, e in Ys]),
            kf("q", T, [(a, f"transform:scale({b},{c})") for a, b, c in Q]), kf("l", T, [(a, f"opacity:{b}") for a, b in L]), kf("g", T, [(a, f"transform:translateX({b}px)") for a, b in G]),
            f".kx{{transform:translateX({n(keys[0][0])}px);animation:x {A}}}.ky{{transform:translateY({n(keys[0][1])}px);animation:y {A}}}.body{{transform-origin:0 50px;animation:q {A}}}.legs,.arms{{opacity:0;animation:l {A}}}.gaze{{animation:g {A}}}", BLINK]
    body.append(f'<g class="kx"><g class="ky"><g transform="scale({s})">{key(t["on"])}</g></g></g>')
    return svg(W, H, "The public employment platform", "Seven interlocking pieces. " + " ".join(f"{a}: {b} ({c})." for a, b, c in SENA), "".join(css), "".join(body), t["bg"], None)

# ---------- One card per app ----------
CARD = {
 "agent-hub": dict(bg="#181C15", on="#F1F3EE", soft="#B3BBA9", off="#2B3126", key=LIME, claim="Key picks who does the work.", stack="JavaScript, MCP. Open source, MIT.",
    desc="An MCP server that hands bounded coding tasks to agy, OpenCode, Copilot, Codex and Jules. It handles routing, retries and quotas."),
 "TransfiPRO": dict(bg=LIME, on="#10130E", soft="#28310F", off="#86C626", key="#FFFFFF", claim="Key leaves with the file.", stack="Rust, Tauri 2, React. Private code.",
    desc="A Windows app that sends whole folders to an FTPS server and uploads only what is missing."),
 "Bitvora": dict(bg="#DDE3D5", on="#10130E", soft="#3C4336", off="#C3CBB8", key=LIME, claim="Key drops into place.", stack="Tauri, FastAPI, libtorrent. Private code.",
    desc="A BitTorrent client for Windows that resumes a download where it left off."),
 "Bitácora": dict(bg="#F1F3EE", on="#10130E", soft="#4A5144", off="#D5DACD", key=LIME, claim="Key takes notes with no signal.", stack="Expo, SQLite. Private code.",
    desc="An offline field log for utility contractors. Photos reach the desktop over local Wi-Fi after scanning a QR code."),
}
def tok(i, T, a, z, start, dur, size, fill, arc=0, end=None):
    """A small key that travels from a to z, stays, and fades just before the loop restarts."""
    end = end or T - .5; at = lambda p, s=1: f"transform:translate({n(p[0])}px,{n(p[1])}px) scale({s})"; mid = ((a[0] + z[0]) / 2, min(a[1], z[1]) - arc)
    fr = [(0, "opacity:0;" + at(a, .3)), (start, "opacity:0;" + at(a, .3), UP if arc else "cubic-bezier(.4,0,.2,1)"), (start + .08, "opacity:1;" + at(a, .7), UP if arc else "cubic-bezier(.4,0,.2,1)")]
    if arc: fr.append((start + dur * .5, "opacity:1;" + at(mid), DOWN))
    fr += [(start + dur, "opacity:1;" + at(z)), (end, "opacity:1;" + at(z)), (end + .3, "opacity:0;" + at(z)), (T, "opacity:0;" + at(a, .3))]
    return (kf(f"k{i}", T, fr) + f".k{i}{{{at(z)};animation:k{i} {T}s linear infinite}}", f'<rect class="k{i}" x="{-size/2}" y="{-size/2}" width="{size}" height="{size}" rx="{n(size*.23)}" fill="{fill}"/>')

def scene(name, c):
    """Drawn in a 540 by 260 box: the logo on the left, the job on the right."""
    p = place(name, 0, 235, 210); m = MARKS[name]; kx, ky, k = m["key"]; T = 7; K = (p["kx"], p["ky"]); mv = lambda x, y, s="": f"transform:translate({x}px,{y}px){s}"
    css, body, go, look = [], [], [], []
    def token(*a, **o): x, y = tok(len(css), T, *a, **o); css.append(x); body.append(y)
    sq = lambda x, y, s, f, more="": f'<rect x="{n(x)}" y="{n(y)}" width="{s}" height="{s}" rx="{n(s*.23)}" fill="{f}"{more}/>'
    if name == "agent-hub":
        for i, a in enumerate(["agy", "OpenCode", "Copilot", "Codex", "Jules"]):
            y = 32 + i * 49
            body.append(f'<path d="M{n(p["w"]+14)} 130C{n(p["w"]+60)} 130 {n(p["w"]+50)} {y} {n(p["w"]+100)} {y}H350" fill="none" stroke="{c["off"]}" stroke-width="4"/>' + sq(352, y - 17, 34, c["off"]) + f'<path fill="{c["on"]}" d="{SEMI.path(a, 25, 402, y + 9)}"/>')
        for i, o in enumerate([1, 3, 0, 4, 2]):
            y = 32 + o * 49; token((p["w"] + 6, 130), (369, y), .5 + i * 1.05, .75, 34, c["key"]); s = .5 + i * 1.05
            look += [(s - .3, mv(0, 0)), (s - .1, mv(13, (o - 2) * 5)), (s + .5, mv(13, (o - 2) * 5)), (s + .7, mv(0, 0))]
    elif name == "TransfiPRO":
        hole = [3, 9, 11, 18]
        for i in range(20):
            x, y = 268 + (i % 5) * 54, 28 + (i // 5) * 54; body.append(sq(x, y, 44, c["off"] if i in hole else c["on"]))
        for i, o in enumerate(hole):
            s = .7 + i * 1.35; token(K, (290 + (o % 5) * 54, 50 + (o // 5) * 54), s, .8, 44, c["key"], arc=34)
            go += [(s - .25, mv(0, 0)), (s - .05, mv(-9, 9)), (s + .15, mv(6, -6)), (s + .4, mv(0, 0))]; look += [(s - .3, mv(0, 0)), (s - .1, mv(12, -9)), (s + .7, mv(12, -4)), (s + .9, mv(0, 0))]
    elif name == "Bitvora":
        for i in range(32):
            x, y = 270 + (i % 8) * 34, 116 + (3 - i // 8) * 34; body.append(sq(x, y, 28, c["on"] if i < 19 else c["off"]))
        for j, i in enumerate(range(19, 31)):
            x, y = 284 + (i % 8) * 34, 130 + (3 - i // 8) * 34; token((x, -60), (x, y), .4 + j * .42, .5, 28, c["key"])
        go = [(5.4, mv(0, 0)), (5.7, mv(0, 0, " scale(0)")), (5.75, mv(0, -330)), (6, mv(0, -330), DOWN), (6.4, mv(0, 0)), (6.5, mv(0, 9, " scale(1.14,.82)")), (6.7, mv(0, 0))]; look = [(.2, mv(0, 0)), (.4, mv(13, -6)), (5, mv(13, 6)), (5.2, mv(0, 0))]
    else:
        body.append(f'<rect x="262" y="24" width="122" height="212" rx="18" fill="none" stroke="{c["on"]}" stroke-width="8"/><path d="M416 78H540V178H416ZM400 206H556" fill="none" stroke="{c["on"]}" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"/>')
        for i, w in enumerate([62, 46, 56, 34]):
            s = .4 + i * .7; y = 62 + i * 34; css.append(kf(f"w{i}", T, [(0, "stroke-dashoffset:1"), (s, "stroke-dashoffset:1"), (s + .5, "stroke-dashoffset:0"), (T - .5, "stroke-dashoffset:0"), (T - .2, "stroke-dashoffset:1"), (T, "stroke-dashoffset:1")]) + f".w{i}{{animation:w{i} {T}s linear infinite}}")
            body.append(f'<path class="w{i}" pathLength="1" stroke-dasharray="1.2" d="M288 {y}h{w}" stroke="{c["on"]}" stroke-width="9" fill="none"/>')
        body += [sq(290 + i * 38, 188, 28, c["off"]) for i in range(2)] + [sq(441 + (i % 2) * 42, 92 + 0 * i, 32, c["off"]) for i in range(2)] + [sq(441 + i * 42, 134, 32, c["off"]) for i in range(2)]
        for i in range(4): token((304 + (i % 2) * 38, 202), (457 + (i % 2) * 42, 108 + (i // 2) * 42), 3.3 + i * .55, .75, 32, c["key"], arc=20)
        go = [(.4, mv(0, 0)), (1.4, mv(110, 0)), (1.8, mv(110, 0)), (2.6, mv(0, 0))]; look = [(.2, mv(0, 0)), (.4, mv(13, 5)), (1.6, mv(13, 5)), (1.8, mv(-13, 3)), (2.6, mv(-13, 3)), (3, mv(13, -3)), (5.6, mv(13, -3)), (6, mv(0, 0))]
    close = lambda fr: [(0, mv(0, 0)), *fr, (T, mv(0, 0))]
    if go: css.append(kf("go", T, close(go)) + f".go{{animation:go {T}s linear infinite}}")
    css.append(kf("look", T, close(look)) + f".gaze{{animation:look {T}s linear infinite}}" + BLINK)
    mark = f'<g transform="translate({n(p["tx"])} {n(p["ty"])}) scale({p["s"]:.4f})"><g fill="{c["on"]}">' + "".join(f'<path d="{d}"/>' for d in m["d"]) + f'</g><g transform="translate({kx + k/2} {ky + k/2})"><g class="go"><g transform="scale({k/100})">{key(c["on"], legs=False, hand=False).replace(LIME, c["key"])}</g></g></g></g>'
    return "".join(css), "".join(body) + mark

def card(name, narrow):
    c = CARD[name]; css, art = scene(name, c); W, H = (640, 690) if narrow else (1280, 340)
    f = lambda font, txt, size, x, y, col: f'<path fill="{c[col]}" d="{font.path(txt, size, x, y)}"/>'
    if narrow:
        rows = REG.wrap(c["desc"], 28, 548); text = f(HEAVY, name, 76, 42, 104, "on") + f(SEMI, c["claim"], 32, 46, 158, "on") + "".join(f(REG, r, 28, 46, 208 + i * 36, "on") for i, r in enumerate(rows)) + f(SEMI, c["stack"], 24, 46, 206 + len(rows) * 36 + 14, "soft"); at = (46, 410)
    else:
        rows = REG.wrap(c["desc"], 24.5, 520); text = f(HEAVY, name, 66, 57, 100, "on") + f(SEMI, c["claim"], 30, 60, 150, "on") + "".join(f(REG, r, 24.5, 60, 194 + i * 32, "on") for i, r in enumerate(rows)) + f(SEMI, c["stack"], 21, 60, 300, "soft"); at = (676, 38)
    return svg(W, H, name, f'{c["claim"]} {c["desc"]} {c["stack"]}', css, text + f'<g transform="translate({at[0]} {at[1]})">{art}</g>', c["bg"], None)

# ---------- Stack ribbon ----------
STACK = [["TypeScript", "React", "Next.js", "Tailwind CSS", "Tauri", "Go", "Python", "FastAPI", "Node.js", "PostgreSQL", "Prisma"],
         ["Docker", "Kubernetes", "Nginx", "GitHub Actions", "Linux", "Cloudflare", "Vercel", "Raspberry Pi", "Arduino", "Blender"]]
def ribbon(t, narrow):
    W, H, size, rh = (640, 192, 46, 82) if narrow else (1280, 200, 50, 84); css, body = [], []
    for i, row in enumerate(STACK):
        x, items, y = 0, "", 34 + rh * i + size * .92
        for w in row:
            items += f'<path d="{HEAVY.path(w, size, x, y)}"/>'; x += HEAVY.width(w, size) + 26
            items += f'<rect x="{n(x)}" y="{n(y - size * .53)}" width="{size*.36:.1f}" height="{size*.36:.1f}" rx="{size*.083:.1f}" fill="{LIME if t is THEMES["dark"] else INK}"/>'; x += size * .36 + 26
        a, b = (0, -x) if i == 0 else (-x, 0); css.append(f"@keyframes s{i}{{from{{transform:translateX({n(a)}px)}}to{{transform:translateX({n(b)}px)}}}}.s{i}{{animation:s{i} {x/26:.0f}s linear infinite}}")
        body.append(f'<g class="s{i}" fill="{t["on"]}">{items}<g transform="translate({n(x)} 0)">{items}</g></g>')
    return svg(W, H, "What I work with", ", ".join(STACK[0] + STACK[1]) + ".", "".join(css), "".join(body), t["bg"], None)

APPS = {"agent-hub": "agent-hub", "TransfiPRO": "transfipro", "Bitvora": "bitvora", "Bitácora": "bitacora"}

def main():
    files = {}
    for k, t in THEMES.items():
        files |= {f"cover-{k}": cover(t), f"cover-narrow-{k}": cover_narrow(t),
                  f"platform-{k}": platform(k, False), f"platform-narrow-{k}": platform(k, True),
                  f"stack-{k}": ribbon(t, False), f"stack-narrow-{k}": ribbon(t, True),
                  f"contact-{k}": contact(t, False), f"contact-narrow-{k}": contact(t, True)}
    for name, slug in APPS.items():
        files |= {f"app-{slug}": card(name, False), f"app-{slug}-narrow": card(name, True)}
    OUT.mkdir(exist_ok=True)
    for name, content in files.items():
        (OUT / f"{name}.svg").write_text(content, encoding="utf-8")
    print(f"{len(files)} files in {OUT}")

if __name__ == "__main__":
    main()
