#!/usr/bin/env python3
"""Emit the profile card as one tall SVG, dark for every visitor.

One image rather than several stacked: GitHub puts whitespace between block
images, which would show as seams across a continuous background. And one
image rather than markdown because a README container cannot be styled, so a
background running the whole length has to be part of the content itself.

Every moving part is SMIL. GitHub serves README images through a proxy that
strips scripts, and an SVG rendered as <img> cannot pull a webfont either,
so the type is the system stack and nothing depends on JS.

Live figures come from tools/stats.json, refreshed nightly by the workflow,
and tools/langs.json, refreshed by hand with tools/langs.py. If either file
is missing the card still builds, without that block.

The card was rebuilt on 2026-09-11 from a reviewed preview; docs/PROFILE-PLAN.md
records what was decided and why. Copy is a senior engineer's register:
precise nouns, said once, no em dashes.

Since 2026-11-24 the card is black and white, to sit beside Ali's avatar (a
black-and-white racing helmet inside a thin ring of light), and the ring is its
signature: the "Eclipse" look, picked from five built side by side. It is dark
in both of GitHub's modes, Ali's call on seeing the light version, so there is
one card, assets/card-dark.svg, for every visitor.

Since 2026-12-26 a banner stands above the card and leads to the portfolio: a
real picture of the room, assets/room.jpg, with the call written on its floor.
It is drawn twice, wide for a desk and tall for a phone, and each once more
without motion. tools/room.py puts a new picture in; this file only embeds the
one that is there, so the nightly job needs nothing but Python.
"""
import base64, json, pathlib

from logos import LINKEDIN, INTERFACE, SYSTEMS

W = 1000
PAD = 64
CONTENT = W - PAD * 2 - 40          # the width every section respects
FONT = "system-ui,-apple-system,'Segoe UI',Roboto,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

# The avatar's own neutrals: saturation 0, near-black, off-white highlights. `hi`
# is the ring's light. Small type in faint stays at 4.5:1 or better on the ground.
DARK = dict(
    ground="#0a0a0a", ink="#ededed", muted="#a3a3a3", faint="#7c7c7c",
    line="#262626", inset="#121212", brand="#ffffff", sweep="#ffffff",
    track="#1c1c1c", hi="#ffffff", name="#d2d2d2",
    # The language bar, largest share first. From the third on each tone is drawn
    # at 0.55 opacity, which settles these at about #6c6c6c and #505050.
    bar=["#f2f2f2", "#9a9a9a", "#bdbdbd", "#8a8a8a", "#8a8a8a", "#8a8a8a"],
    # The stack's spotlight is a ring, like the avatar's: brightest at 60% of its
    # radius and dark in the middle, so each tile lights as the ring crosses it.
    spotc="#ffffff", spot=[(0, 0), (0.42, 0), (0.6, 0.9), (0.74, 0.32), (1, 0)],
)

# The halos behind the card: centre, radius, the way its arc of light travels
# (1 clockwise) and how long a lap takes. The first frames the name from the
# right, the second sits on the right edge halfway down, the third rises from
# the bottom corner. The third replaced a soft pool of light that the card's
# edge cut in half (Ali, 2026-11-24: "why is it not a circle as well?").
RINGS = [((862, 118), 300, 1, 22), ((1000, "{MID}"), 210, -1, 30), ((900, "{FOOT}"), 230, 1, 26)]

# AI stays first, because it is the title. UI/UX and FRONTEND follow because
# they are where the work is strongest; FULL STACK, the broadest claim, goes
# last. Each line names what the work actually is, from the repositories.
ROLES = [
    ("AI",         "Agents grounded in retrieval over enterprise document sets, served "
                   "through a streaming gateway"),
    ("UI/UX",      "Design systems, accessible component libraries, and every "
                   "state an interface can be in"),
    ("FRONTEND",   "Next.js architecture: routing, data fetching, command palettes, "
                   "responsive layouts"),
    ("FULL STACK", "API design, relational data modelling, caching, and production "
                   "observability"),
]

# The first FEATURED carry an image above the text, when one exists in
# assets/shots/<name>.jpg, with spaces as hyphens; the rest are text in the
# same grid.
#
# These are Ali's own projects, the ones his portfolio shows (his call,
# 2026-12-26), under the names it gives them. The people and shops on the
# screens are made up. Each project opens on its landing page where it has one
# (for the game its title screen, for the Armory its door); the next two are the
# product.
#
# Nothing here sells Arabic or RTL as an achievement. Ali's note, 2026-09-11:
# shipping both languages is the bare minimum, and naming it as a credential
# reads as though it were hard.
WORK = [
    ("KHAYARAK", "Price comparison platform for the Jordanian market: live shop data, price alerts, and a chat that answers from both.",
     "Next.js 16 · Tailwind v4 · TypeScript · Python gateway"),
    ("THE VERDICT", "Live scoring for judged competitions: judges mark on their phones, the ranking works itself out, and the winners go up on the big screen.",
     "TypeScript · Vite · Cloudflare Pages · Cloudflare D1"),
    ("THE ARMORY", "Front-end library built as a room: a code opens the door, and twelve lockers hold live parts, layouts, motion and charts.",
     "Three.js · React · TypeScript · Vite · Cloudflare Workers"),
    ("GUESS THE PROMPT", "Event game scored by meaning: players guess the prompt behind an AI image, graded offline by an embedding model in the browser.",
     "React 19 · Transformers.js · MiniLM on WASM · Tailwind v4"),
    ("THE PADDOCK", "The portfolio, built as a 3D room: start the 911 behind the glass and scroll past the projects.",
     "Three.js · TypeScript · Vite · Blender"),
]
FEATURED = 4

# The portfolio's address, shown beside its name on the card and on the banner.
# Nothing on the card can be clicked, so the line under it says where the link is.
PORTFOLIO = "THE PADDOCK"
ADDRESS = "thepaddock.page"
ADDRESS_NOTE = "Linked at the top of this page"

# The request path, the platform it runs on, and what the client does with
# every token that comes back. Each row says something the others do not.
PIPE = [("UI", "Next.js"), ("GATEWAY", "FastAPI"), ("RETRIEVAL", "pgvector"), ("MODEL", "Ollama")]
PLATFORM = [("POSTGRESQL", "relational store"), ("REDIS", "cache"),
            ("DOCKER", "containers"), ("PROMETHEUS", "metrics")]
CLIENT = [("STREAM CLIENT", "SSE"), ("APPLICATION STATE", "per token"),
          ("COMPONENTS", "shadcn/ui on Radix"), ("RENDER", "React")]

# The strip at the top runs one exchange on a loop: the question typed, four
# tools lit in turn, the answer arriving, a hold, then every line fading
# together before it starts again. The card demonstrates the work instead of
# describing it. The answer names the architecture and ends on the interface.
ASK = "what do you actually own on a project?"
TRACE = ["ROUTE", "RETRIEVE", "STREAM", "RENDER"]
ANSWER = [
    "The interface, and everything it talks to. The design system and the",
    "screens, the API and the data underneath, and the model in between.",
]
STRIP_H = 150
CYCLE = 14
FADE_AT, FADE_DUR = 11.8, 1.2
# The shine crosses the name once per strip cycle, just after the answer lands
# and before every line fades, rather than every five seconds on its own clock.
SHINE_AT, SHINE_DUR = 9.8, 1.4

# The banner. The room's picture is one file, ROOM_W x ROOM_H, and both drawings
# are cut from it: `cut` is the left and top of the cut and its width, in the
# picture's pixels. The room's own sign is the banner's title, so the cuts keep
# it whole and in the middle; SIGN is where it hangs, for the lights that come
# on around it. The words stand on the white floor, in black. `type` is the size
# and the drawn width of the call and of the address, as in LABELS.
ROOM_W, ROOM_H = 1738, 895
SIGN = (514, 92, 710, 82)
BANNER_LINE = "My portfolio, built as a room"
BANNER_CALL = "WALK IN"
BANNERS = {
    "wide": dict(w=1000, h=470, cut=(0, 0, 1738), rx=18, line=(26, 368), pill=(300, 48, 390), type=((13.5, 70.3), (16.5, 130.5)),
                 sides=((0, 0.85), (0.025, 0.5), (0.09, 0), (0.91, 0), (0.975, 0.5), (1, 0.85))),
    "tall": dict(w=500, h=438, cut=(364, 10, 1010), rx=18, line=(29, 318), pill=(444, 66, 344), type=((21, 99.4), (24, 182)),
                 sides=((0, 0.42), (0.07, 0), (0.93, 0), (1, 0.42))),
}

MARK_COLOUR = False    # True paints the stack marks in their brand colours

# The links row, which cannot live on the card: GitHub serves that image
# through a proxy as an <img>, so nothing drawn inside it can be clicked. Each
# link is therefore its own small image, wrapped in an <a> out in the README.
LINKS = [
    ("portfolio", "PORTFOLIO", "stroke", "M13.5 3h8v18h-8M2.5 12h12M10 7.5l4.5 4.5-4.5 4.5"),
    ("linkedin", "LINKEDIN", "fill", LINKEDIN),
    ("email", "EMAIL", "stroke", "M2.5 5.5h19v13h-19zM2.5 6.5l9.5 7 9.5-7"),
    ("x", "X", "fill", "M18.9 1.2h3.7l-8 9.2 9.5 12.5h-7.4l-5.8-7.6-6.6 7.6H.6l8.6-9.8L0 1.2h7.6l5.2 6.9zm-1.3 19.5h2L6.5 3.2H4.3z"),
    ("build", "HOW IT'S BUILT", "stroke", "M9 7l-5 5 5 5M15 7l5 5-5 5"),
]

# How wide each label runs at 12px, weight 600, tracked 1.6, read from Chrome on
# a Mac. Each is drawn at exactly this width (textLength), so a button has the
# same air on both sides in every system's typeface.
LABELS = {"PORTFOLIO": 84.2, "LINKEDIN": 69.8, "EMAIL": 45.3, "X": 10.2, "HOW IT'S BUILT": 116.9}


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def caps_w(s, size, ls=0):
    """Estimated width of a run of tracked uppercase type.

    There is no way to measure a font here, so every box that wraps type
    derives its width from this. 0.74em is calibrated against the STREAMING
    pill; verify.py checks the result.
    """
    return round(len(s) * size * 0.74 + len(s) * ls, 1)


def wrap(s, size, maxw, per=0.55):
    """Break a sentence to fit a column."""
    out, cur = [], ""
    for word in s.split():
        trial = f"{cur} {word}".strip()
        if cur and len(trial) * size * per > maxw:
            out.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        out.append(cur)
    return out


def txt(x, y, s, fill, size=16, weight=None, ls=None, family=None, anchor=None, wide=None):
    a = f'x="{x}" y="{y}" font-size="{size}" fill="{fill}"'
    if weight: a += f' font-weight="{weight}"'
    if ls:     a += f' letter-spacing="{ls}"'
    if family: a += f' font-family="{family}"'
    if anchor: a += f' text-anchor="{anchor}"'
    if wide:   a += f' textLength="{wide}"'
    return f'  <text {a}>{esc(s)}</text>'


def section(y, label, c):
    """A quiet caps label with a hairline running out toward the right margin."""
    x2 = PAD + 10.5 * len(label) + 16
    return (txt(PAD, y, label, c["faint"], 11.5, 600, 2) + "\n" +
            f'  <rect x="{x2}" y="{y - 5}" width="{W - PAD - 40 - x2}" height="1" fill="{c["line"]}"/>')


def keyed(frames, cycle, mode="linear"):
    """values/keyTimes for a list of (seconds, value), on the strip's clock."""
    frames = sorted(frames)
    kt = ";".join(str(round(s / cycle, 5)) for s, _ in frames)
    vs = ";".join(str(v) for _, v in frames)
    return (f'values="{vs}" keyTimes="{kt}" dur="{cycle}s" begin="0s" calcMode="{mode}" '
            f'repeatCount="indefinite"')


def type_in(uid, x, y, s, fill, size, start, dur, feather=22):
    """Reveal a line smoothly, left to right, on the strip's shared clock.

    A soft-edged mask slides across the text and each glyph fades in as the
    edge passes: continuous, not stepped. begin=0 with the phase in keyTimes,
    because a per-line begin let each line restart on its own schedule: the
    question was typing its next cycle while the answer still sat there from
    the last. At FADE_AT every line fades together.

    The gradient carries a static transform too, so a renderer that has not
    started the animation shows nothing rather than the first two letters.
    """
    w = round(len(s) * size * 0.6 + feather, 1)
    s0, s1 = round(start / CYCLE, 5), round((start + dur) / CYCLE, 5)
    f0, f1 = round(FADE_AT / CYCLE, 5), round((FADE_AT + FADE_DUR) / CYCLE, 5)
    return (
        f'  <linearGradient id="{uid}g" gradientUnits="userSpaceOnUse" x1="{x}" y1="0" '
        f'x2="{x + feather}" y2="0" spreadMethod="pad" gradientTransform="translate({-feather} 0)">'
        f'<stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>'
        f'<animateTransform attributeName="gradientTransform" type="translate" '
        f'values="{-feather} 0;{-feather} 0;{w} 0;{w} 0" keyTimes="0;{s0};{s1};1" dur="{CYCLE}s" '
        f'begin="0s" calcMode="linear" repeatCount="indefinite"/></linearGradient>\n'
        f'  <mask id="{uid}m" maskUnits="userSpaceOnUse" x="{x - 4}" y="{y - size}" '
        f'width="{w + 8}" height="{size * 1.7}">'
        f'<rect x="{x - 4}" y="{y - size}" width="{w + 8}" height="{size * 1.7}" fill="url(#{uid}g)"/></mask>\n'
        f'  <text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" fill="{fill}" '
        f'mask="url(#{uid}m)"><animate attributeName="opacity" values="1;1;0;0" '
        f'keyTimes="0;{f0};{f1};1" dur="{CYCLE}s" begin="0s" repeatCount="indefinite"/>'
        f'{esc(s)}</text>'
    )


def button(c, label, kind, d):
    """One link, as its own small image in the card's own materials."""
    h, m = 44, 20
    w = round(20 + m + 12 + LABELS[label] - 1.6 + 20)
    mark = (f'<path d="{d}" fill="{c["brand"]}"/>' if kind == "fill" else
            f'<path d="{d}" fill="none" stroke="{c["brand"]}" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" fill="none" font-family="{FONT}">\n'
            f'  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" '
            f'fill="{c["inset"]}" stroke="{c["line"]}"/>\n'
            f'  <svg x="20" y="{(h - m) / 2}" width="{m}" height="{m}" '
            f'viewBox="0 0 24 24">{mark}</svg>\n'
            f'{txt(20 + m + 12, h / 2 + 4.5, label, c["ink"], 12, 600, 1.6, wide=LABELS[label])}\n'
            f'</svg>\n')


def banner(c, kind, room=None, still=False):
    """The way into the portfolio: its room, its sign, and one call on the floor.

    The picture travels inside the drawing, like the card's screens, because the
    proxy lets an image load nothing else. The room starts dark, the sign comes
    on, then the lamps, once; after that one light laps the edge of the call.
    The lit room is the base state, so a renderer that animates nothing shows it.

    A browser doesn't tell a drawing shown as an image that its visitor asked
    for less motion (tried in Chrome, 2026-12-26), so for them there is a second
    file, `still`, with the lights already on, and the README's <picture> picks it.
    """
    b = BANNERS[kind]
    w, h, rx = b["w"], b["h"], b["rx"]
    cx, cy, cw = b["cut"]
    scale = cw / w
    sx, sy, sw, sh = SIGN
    (size, base), (pw, ph, py), ((caps, long), (plain, wide)) = b["line"], b["pill"], b["type"]
    px, r = (w - pw) / 2, ph / 2
    feather = 46
    sides = "".join(f'<stop offset="{at}" stop-color="{c["ground"]}" stop-opacity="{op}"/>'
                    for at, op in b["sides"])
    blob = (f'<rect x="{sx - 40}" y="{sy - 40}" width="{sw + 80}" height="{sh + 80}" rx="60" '
            f'fill="{{}}" filter="url(#soft)"/>')
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
         f'fill="none" font-family="{FONT}">']
    if not still:
        o.append('''  <style>
    .room, .sign { opacity: 0 }
    .sign { animation: sign 1.5s linear }
    .room { animation: lamps 3.2s linear }
    .lap { animation: lap 7s linear infinite }
    @keyframes sign { 0%, 22% { opacity: .94 } 26% { opacity: .2 } 34% { opacity: .7 } 52% { opacity: .7 } 60%, 100% { opacity: 0 } }
    @keyframes lamps { 0%, 42% { opacity: .94 } 45% { opacity: .5 } 50% { opacity: .8 } 58% { opacity: .8 } 64% { opacity: .22 } 100% { opacity: 0 } }
    @keyframes lap { to { stroke-dashoffset: -100 } }
  </style>''')
    o.append(f'  <defs><clipPath id="frame"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>'
             f'<filter id="soft" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="{feather}"/></filter>'
             f'<mask id="on" maskUnits="userSpaceOnUse" x="0" y="0" width="{ROOM_W}" height="{ROOM_H}">{blob.format("#fff")}</mask>'
             f'<mask id="off" maskUnits="userSpaceOnUse" x="0" y="0" width="{ROOM_W}" height="{ROOM_H}">'
             f'<rect width="{ROOM_W}" height="{ROOM_H}" fill="#fff"/>{blob.format("#000")}</mask>'
             f'<linearGradient id="top" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["ground"]}" stop-opacity="0.5"/>'
             f'<stop offset="1" stop-color="{c["ground"]}" stop-opacity="0"/></linearGradient>'
             # The room falls into the dark at both sides, so what the frame cuts
             # through (a door, a poster) doesn't end on a hard edge.
             f'<linearGradient id="sides" x1="0" y1="0" x2="1" y2="0">{sides}</linearGradient>'
             f'<filter id="under" x="-10%" y="-60%" width="120%" height="240%"><feGaussianBlur stdDeviation="7"/></filter></defs>')
    o.append('  <g clip-path="url(#frame)">')
    o.append(f'    <rect width="{w}" height="{h}" fill="{c["ground"]}"/>')
    o.append(f'    <svg width="{w}" height="{h}" viewBox="{cx} {cy} {cw} {round(h * scale, 2)}">')
    if room:
        o.append(f'      <image width="{ROOM_W}" height="{ROOM_H}" preserveAspectRatio="none" '
                 f'href="data:image/jpeg;base64,{base64.b64encode(room).decode()}"/>')
    o.append('    </svg>')
    o.append(f'    <rect width="{w}" height="{round(h * 0.13)}" fill="url(#top)"/>'
             f'<rect width="{w}" height="{h}" fill="url(#sides)"/>')
    # What is on the floor lies under the dark as well: the lamps bring it out.
    o.append(txt(w / 2, base, BANNER_LINE, c["ground"], size, 600, -0.2, anchor="middle"))
    if not still:
        o.append(f'    <svg width="{w}" height="{h}" viewBox="{cx} {cy} {cw} {round(h * scale, 2)}">'
                 f'<rect class="sign" width="{ROOM_W}" height="{ROOM_H}" fill="{c["ground"]}" mask="url(#on)"/>'
                 f'<rect class="room" width="{ROOM_W}" height="{ROOM_H}" fill="{c["ground"]}" mask="url(#off)"/></svg>')
    o.append('  </g>')
    # The call: the card's own black, its light lapping the edge, and an arrow.
    o.append(f'  <rect x="{px + 8}" y="{py + 8}" width="{pw - 16}" height="{ph}" rx="{r}" fill="#000" fill-opacity="0.34" filter="url(#under)"/>')
    disc = ph / 2 - 6
    ax, ay = px + pw - r, py + r
    k = disc / 18
    base = round(ay + plain * 0.35, 1)
    o.append(f'  <g><rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="{r}" fill="{c["ground"]}"/>'
             f'{txt(px + r, base, BANNER_CALL, c["hi"], caps, 700, 1.8, wide=long)}'
             f'{txt(round(px + r + long - 1.8 + plain * 0.72, 1), base, ADDRESS, "#c4c4c4", plain, wide=wide)}</g>')
    o.append(f'  <circle cx="{ax}" cy="{ay}" r="{disc}" fill="{c["hi"]}"/>'
             f'<path transform="translate({ax} {ay}) scale({round(k, 3)})" d="M-6.5 0H6.5M1.2 -5.3L6.5 0l-5.3 5.3" '
             f'stroke="{c["ground"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
    ring = (f'x="{px + 1}" y="{py + 1}" width="{pw - 2}" height="{ph - 2}" rx="{r - 1}" pathLength="100" stroke="{c["hi"]}"')
    o.append(f'  <rect {ring} stroke-opacity="0.2" stroke-width="1.2"/>'
             # The light has a tail: faint strokes on top of each other, each shorter
             # than the one before, and a bright head. They share one lap of 7 s, and
             # their delays make their front ends meet.
             + "".join(f'<rect class="lap" style="animation-delay:{round(long * 0.07 - 7, 3)}s" {ring} '
                       f'stroke-width="1.8" stroke-linecap="round" stroke-opacity="{op}" '
                       f'stroke-dasharray="{long} {100 - long}"/>'
                       for long, op in [(22 - 2.5 * i, 0.17) for i in range(8)] + [(2, 0.9)] if not still))
    o.append(f'  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{rx}" stroke="{c["line"]}"/>')
    o.append('</svg>')
    return "\n".join(o) + "\n"


def marks_row(o, y, group, c):
    """One run of brand marks, each named beneath it, arriving left to right
    once on load. The cell width is derived from the count, so a new mark
    re-spaces the row instead of pushing it past the margin."""
    tile, mark, lab = 44, 24, 8.5
    cell = CONTENT / len(group)
    row = 1.6
    for i, (label, brand_hex, d) in enumerate(group):
        mid = PAD + cell * i + cell / 2
        tx = round(mid - tile / 2, 1)
        # The base opacity is the FINAL state and the animation runs from t=0
        # with the stagger in keyTimes, so a renderer without SMIL still draws
        # the row and one with it never shows a snap.
        at = round((0.2 + i * 0.055) / row, 4)
        fade = (f'<animate attributeName="opacity" values="0;0;1;1" '
                f'keyTimes="0;{at};{round(at + 0.28 / row, 4)};1" dur="{row}s" begin="0s" '
                f'fill="freeze" calcMode="spline" '
                f'keySplines="0 0 1 1;0.16 1 0.3 1;0 0 1 1"/>')
        o.append(f'  <g opacity="1"><rect x="{tx}" y="{y}" width="{tile}" height="{tile}" '
                 f'rx="11" fill="{c["inset"]}" stroke="{c["line"]}"/>'
                 f'<svg x="{tx + (tile - mark) / 2}" y="{y + (tile - mark) / 2}" '
                 f'width="{mark}" height="{mark}" viewBox="0 0 24 24">'
                 f'<path d="{d}" fill="{brand_hex if MARK_COLOUR else c["ink"]}" '
                 f'fill-opacity="{1 if MARK_COLOUR else 0.82}"/></svg>{fade}</g>')
        o.append(f'  <g opacity="1">'
                 f'{txt(round(mid, 1), y + tile + 16, label.upper(), c["faint"], lab, 600, anchor="middle")}'
                 f'{fade}</g>')
    return y + tile + 30


def spotlight(o, rows, c):
    """A ring of light lapping the stack at one steady speed.

    Along INTERFACE to the right, round the end, back along SYSTEMS and round
    again, lighting each icon, tile edge and tile face it passes. The glow is
    masked by the stack's own shapes, so only the tiles light, never the
    ground. Paced motion on one path: one loop for the whole stack. Ali's
    call, 2026-09-27: a focus ring that hopped tile to tile read as jumpy.
    """
    tile, mark = 44, 24
    off = (tile - mark) / 2
    shapes = []
    for y, group in rows:
        cell = CONTENT / len(group)
        for i, (_, _, d) in enumerate(group):
            x = round(PAD + cell * i + cell / 2 - tile / 2, 1)
            shapes.append(f'<rect x="{x}" y="{y}" width="{tile}" height="{tile}" rx="11" fill="#fff" '
                          f'fill-opacity="0.12" stroke="#fff" stroke-width="1.4"/>'
                          f'<svg x="{x + off}" y="{y + off}" width="{mark}" height="{mark}" '
                          f'viewBox="0 0 24 24"><path d="{d}" fill="#fff"/></svg>')
    first = CONTENT / len(rows[0][1])
    xl, xr = round(PAD + first / 2, 1), round(PAD + CONTENT - first / 2, 1)
    yi, ys = rows[0][0] + tile / 2, rows[1][0] + tile / 2
    r = round((ys - yi) / 2, 1)
    lap = f"M{xl} {yi} H{xr} A{r} {r} 0 0 1 {xr} {ys} H{xl} A{r} {r} 0 0 1 {xl} {yi} Z"
    mx, my = PAD - 14, rows[0][0] - 10
    mw, mh = CONTENT + 28, rows[-1][0] + tile + 10 - my
    stops = "".join(f'<stop offset="{at}" stop-color="{c["spotc"]}" stop-opacity="{op}"/>'
                    for at, op in c["spot"])
    o.append(f'  <defs><radialGradient id="spotg">{stops}</radialGradient>'
             f'<mask id="spotm" maskUnits="userSpaceOnUse" x="{mx}" y="{my}" width="{mw}" height="{mh}">'
             f'{"".join(shapes)}</mask></defs>')
    o.append(f'  <g mask="url(#spotm)"><circle r="120" fill="url(#spotg)">'
             f'<animateMotion path="{lap}" dur="16s" begin="0s" repeatCount="indefinite"/></circle></g>')


SCREEN_HOLD, SCREEN_FADE = 4.5, 0.7


def screen_mask(o, made, phase, k, n):
    """The mask that shows screen k of n on one of the two shared clocks.

    Every project image rides one of two clocks, half a screen apart and
    laid out as a checkerboard, so two cards change at a time and never all
    four. The animation lives in the mask, not the image, so a clock costs
    one loop per screen after the first however many projects ride it: four
    loops for twelve screens, where one per image would cost eight and put
    the card over the gate's ceiling. Each screen but the last drops out
    once the next covers it; the last fades to reveal the first.
    """
    uid = f"screen{phase}-{k}of{n}"
    if uid in made:
        return uid
    made.add(uid)
    per = SCREEN_HOLD + SCREEN_FADE
    dur = round(n * per, 2)
    on, full = k * per - SCREEN_FADE, k * per
    if k < n - 1:
        vals, kt = "0;0;1;1;0;0", [0, on, full, full + per, full + per + 0.01, dur]
    else:
        vals, kt = "0;0;1;1;0", [0, on, full, dur - SCREEN_FADE, dur]
    begin = f"-{round(per / 2, 2)}s" if phase else "0s"
    # The crossfade eases in and out; the holds and the drop behind a covering
    # screen stay linear, since nothing moves in them.
    ease, flat = "0.45 0 0.55 1", "0 0 1 1"
    splines = [flat, ease, flat, flat, flat] if k < n - 1 else [flat, ease, flat, ease]
    o.append(f'  <mask id="{uid}" maskContentUnits="objectBoundingBox"><rect width="1" height="1" '
             f'fill="#fff" opacity="0"><animate attributeName="opacity" values="{vals}" '
             f'keyTimes="{";".join(str(round(t / dur, 5)) for t in kt)}" dur="{dur}s" '
             f'begin="{begin}" calcMode="spline" keySplines="{";".join(splines)}" '
             f'repeatCount="indefinite"/></rect></mask>')
    return uid


def shot(o, x, y, w, h, paths, c, uid, phase=0, made=None):
    """A project's screens, embedded. The proxy blocks external references
    from an SVG served as <img>, so the bytes travel inside the card.

    With more than one screen the card cycles through them on a shared
    clock (see screen_mask). The first is the base state, so a renderer
    without SMIL still shows it.
    """
    made = set() if made is None else made
    o.append(f'  <clipPath id="{uid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9"/></clipPath>')
    imgs = []
    for k, p in enumerate(paths):
        mime = "image/jpeg" if p.suffix.lower() in (".jpg", ".jpeg") else "image/png"
        data = base64.b64encode(p.read_bytes()).decode()
        mask = f' mask="url(#{screen_mask(o, made, phase, k, len(paths))})"' if k else ""
        imgs.append(f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"'
                    f'{mask} href="data:{mime};base64,{data}"/>')
    o.append(f'  <g><g clip-path="url(#{uid})">{"".join(imgs)}</g>'
             f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="none" stroke="{c["line"]}"/></g>')


def strip(o, c):
    """The exchange at the top. Every animation shares one clock."""
    px, py, pw = PAD, 36, W - PAD * 2
    qy, cq, ay = py + 40, 13.5, py + 110
    cw = cq * 0.6

    o.append(f'  <rect x="{px}" y="{py}" width="{pw}" height="{STRIP_H}" rx="12" '
             f'fill="{c["inset"]}" stroke="{c["line"]}"/>')
    o.append(f'  <path d="M{px+22} {qy-9} l6 5 l-6 5" stroke="{c["brand"]}" stroke-width="1.8" '
             f'fill="none" stroke-linecap="round"/>')

    o.append(type_in("ask", px + 42, qy, ASK, c["muted"], cq, 0.6, 1.9))
    o.append(type_in("a1", px + 22, ay, ANSWER[0], c["ink"], cq, 4.4, 2.6))
    o.append(type_in("a2", px + 22, ay + 22, ANSWER[1], c["ink"], cq, 7.0, 2.4))

    # The caret glides with the question, solid while it types as a real one
    # is, blinks every half second while the prompt waits, and goes dark while
    # the answer streams. A path rather than a rect: verify.py
    # reads a lone rect beside text as a chip whose type has escaped its box.
    full = round(len(ASK) * cw, 1)
    kx = [(0.0, "0 0"), (0.6, "0 0"), (2.5, f"{full} 0"), (CYCLE, f"{full} 0")]
    ko, t, on = [(0.0, 1)], 2.5, 1
    while t < 4.4 - 0.01:
        ko.append((round(t, 2), on)); on ^= 1; t += 0.5
    ko += [(4.4, 0), (CYCLE, 0)]
    o.append(f'  <path d="M{px+44} {qy-11} h7 v14 h-7 z" fill="{c["brand"]}" opacity="0">'
             f'<animateTransform attributeName="transform" type="translate" {keyed(kx, CYCLE)}/>'
             f'<animate attributeName="opacity" {keyed(ko, CYCLE, "discrete")}/></path>')

    # The tool trace: each pill lights in turn, decays, and settles when the
    # answer is done.
    tx = px + 22
    for i, label in enumerate(TRACE):
        tw = caps_w(label, 10, 1.4) + 24
        at = 2.9 + 0.5 * i
        kf = [(0.0, 0.18), (at - 0.2, 0.18), (at, 1.0), (at + 0.8, 0.5), (9.4, 0.5), (10.4, 0.18), (CYCLE, 0.18)]
        o.append(f'  <g><rect x="{tx}" y="{py+60}" width="{tw}" height="22" rx="6" fill="none" '
                 f'stroke="{c["brand"]}" stroke-width="1.2" stroke-opacity="0.18">'
                 f'<animate attributeName="stroke-opacity" {keyed(kf, CYCLE)}/></rect>'
                 f'<text x="{tx + tw/2}" y="{py+75}" text-anchor="middle" font-size="10" '
                 f'font-weight="600" letter-spacing="1.4" fill="{c["faint"]}">{label}</text></g>')
        if i < len(TRACE) - 1:
            o.append(f'  <path d="M{tx+tw+9} {py+67} l5 4 l-5 4" stroke="{c["faint"]}" '
                     f'stroke-width="1.4" fill="none"/>')
        tx += tw + 26

    # The status pill, lit only while tokens are arriving.
    sw = caps_w("STREAMING", 10, 1.4) + 48
    sx = px + pw - 22 - sw
    kd = [(0.0, 0.15), (4.2, 0.15), (5.2, 1.0), (6.6, 0.4), (8.0, 1.0), (9.5, 0.15), (CYCLE, 0.15)]
    o.append(f'  <g><rect x="{sx}" y="{py+26}" width="{sw}" height="22" rx="11" fill="none" '
             f'stroke="{c["line"]}"/>'
             f'<circle cx="{sx+18}" cy="{py+37}" r="3.5" fill="{c["brand"]}">'
             f'<animate attributeName="opacity" {keyed(kd, CYCLE)}/>'
             f'</circle><text x="{sx+30}" y="{py+41}" font-size="10" font-weight="600" '
             f'letter-spacing="1.4" fill="{c["faint"]}">STREAMING</text></g>')


def chips(o, y, items, c):
    """A row of four labelled chips in the pipeline's own materials."""
    w = (CONTENT - 3 * 22) / 4
    for i, (top, sub) in enumerate(items):
        bx = PAD + i * (w + 22)
        o.append(f'  <g><rect x="{bx}" y="{y}" width="{w}" height="40" rx="9" fill="none" '
                 f'stroke="{c["line"]}"/>'
                 f'<text x="{bx+w/2}" y="{y+17}" text-anchor="middle" font-size="10.5" '
                 f'font-weight="600" letter-spacing="1.4" fill="{c["ink"]}">{top}</text>'
                 f'<text x="{bx+w/2}" y="{y+31}" text-anchor="middle" font-size="10" '
                 f'fill="{c["faint"]}">{esc(sub)}</text></g>')
        if i < 3:
            o.append(f'  <path d="M{bx+w+7} {y+16} l5 4 l-5 4" stroke="{c["faint"]}" '
                     f'stroke-width="1.4" fill="none"/>')
    return y + 40


# The diagram's clock, in seconds. The request leaves each box and lands in the
# next (HOPS), and each box is lit from its landing to its leaving (LANDS). Then
# three response tokens run back along the lane, TOKEN_GAP apart, each taking
# TOKEN_RUN. A hop is 1.3 s at one steady speed, about a third of a second across
# each gap: Ali, 2026-11-24, after an eased 0.6 s hop crossed the gaps too fast
# to follow. The loop grew from 6 s to 9 s to hold it.
ARCH = 9
HOPS = (0.7, 2.0, 2.4, 3.7, 4.1, 5.4)
LANDS = [(0.3, 0.7), (2.0, 2.4), (3.7, 4.1), (5.4, 5.9)]
TOKENS_AT, TOKEN_GAP, TOKEN_RUN = 5.8, 0.3, 2.4


def shine_anim(a, b):
    """One eased pass from a to b per strip cycle, just after the answer lands."""
    k0, k1 = round(SHINE_AT / CYCLE, 4), round((SHINE_AT + SHINE_DUR) / CYCLE, 4)
    return (f'<animateTransform attributeName="gradientTransform" type="translate" additive="sum" '
            f'values="{a} 0;{a} 0;{b} 0;{b} 0" keyTimes="0;{k0};{k1};1" calcMode="spline" '
            f'keySplines="0 0 1 1;0.45 0 0.55 1;0 0 1 1" dur="{CYCLE}s" begin="0s" '
            f'repeatCount="indefinite"/>')


def field_defs(o, c):
    """The name's shine and the halos' gradients."""
    hi, name = c["hi"], c["name"]
    stops = ((0, name), (0.40, name), (0.50, c["sweep"]), (0.60, name), (1, name))
    o.append('    <linearGradient id="sweep" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="360" y2="0">'
             + "".join(f'<stop offset="{off}" stop-color="{col}"/>' for off, col in stops)
             + shine_anim(-230, 380) + '</linearGradient>')
    # The corona: dark inside, brightest just inside the ring, gone a little past
    # it. Its brightest stop breathes, and every halo shares this gradient, so
    # one animation makes all three breathe together.
    stops = "".join(f'<stop offset="{a}" stop-color="{hi}" stop-opacity="{op}"/>'
                    for a, op in ((0, 0), (0.6, 0), (0.79, 0.045)))
    stops += (f'<stop offset="0.865" stop-color="{hi}" stop-opacity="0.2">'
              f'<animate attributeName="stop-opacity" values="0.14;0.34;0.14" keyTimes="0;0.5;1" '
              f'dur="7s" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1" '
              f'repeatCount="indefinite"/></stop>')
    stops += "".join(f'<stop offset="{a}" stop-color="{hi}" stop-opacity="{op}"/>' for a, op in ((0.9, 0.06), (1, 0)))
    o.append(f'    <radialGradient id="halo">{stops}</radialGradient>')
    # Each arc of light fades from its tail to a bright head, along its own chord;
    # the arc spans 110 degrees from three o'clock.
    for n, (_, r, sense, _) in enumerate(RINGS):
        head, tail = (round(r * -0.342, 1), round(r * 0.94, 1)), (r, 0)
        a, b = (tail, head) if sense > 0 else (head, tail)
        o.append(f'    <linearGradient id="arc{n}" gradientUnits="userSpaceOnUse" x1="{a[0]}" y1="{a[1]}" '
                 f'x2="{b[0]}" y2="{b[1]}"><stop offset="0" stop-color="{hi}" stop-opacity="0"/>'
                 f'<stop offset="0.65" stop-color="{hi}" stop-opacity="0.55"/>'
                 f'<stop offset="1" stop-color="{hi}" stop-opacity="1"/></linearGradient>')


def field(o, c):
    """What lies behind everything: three halos like the avatar's ring, each with
    an arc of light travelling round it, a spark at the arc's head and a faint
    counter-arc across the ring. Spark and counter-arc ride the arc's own
    rotation, so a ring costs one looping animation, and the three replace the
    three blurred blobs one for one. Those blobs sat in a 110px blur that was
    redone every frame: 3.6 CPU cores down to about 0.6 when the browser draws
    without the graphics chip (measured 2026-11-24)."""
    hi = c["hi"]
    tau = 2 * 3.14159265
    for n, ((cx, cy), r, sense, lap) in enumerate(RINGS):
        arc = round(r * 1.92, 1)
        gap = round(tau * r - arc, 1)
        dash = f'stroke-dasharray="{arc} {gap}"'
        # The spark sits on the arc's leading end; the counter-arc spans 36
        # degrees directly across the ring from the arc's middle.
        hx, hy = (round(r * -0.342, 1), round(r * 0.94, 1)) if sense > 0 else (r, 0)
        span = round(r * 0.6283, 1)
        counter = (f'stroke-dasharray="{span} {round(tau * r - span, 1)}" '
                   f'stroke-dashoffset="{round(-r * 3.7874, 1)}"')
        o.append(f'    <g transform="translate({cx} {cy})">'
                 f'<circle r="{r + 44}" fill="url(#halo)"/>'
                 f'<circle r="{r}" stroke="{hi}" stroke-opacity="0.42" stroke-width="1.2"/>'
                 f'<g><circle r="{r}" stroke="url(#arc{n})" stroke-opacity="0.22" stroke-width="10" {dash}/>'
                 f'<circle r="{r}" stroke="url(#arc{n})" stroke-width="2.2" stroke-linecap="round" {dash}/>'
                 f'<circle r="{r}" stroke="{hi}" stroke-opacity="0.3" stroke-width="1.3" stroke-linecap="round" {counter}/>'
                 f'<circle cx="{hx}" cy="{hy}" r="7" fill="{hi}" fill-opacity="0.16"/>'
                 f'<circle cx="{hx}" cy="{hy}" r="2.4" fill="{hi}"/>'
                 f'<animateTransform attributeName="transform" type="rotate" values="0;{360 * sense}" '
                 f'dur="{lap}s" repeatCount="indefinite"/></g></g>')


def build(c, stats, langs, shots):
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{{H}}" '
         f'viewBox="0 0 {W} {{H}}" fill="none" font-family="{FONT}">']

    # ---- defs -------------------------------------------------------------
    o.append('  <defs>')
    o.append(f'    <clipPath id="card"><rect width="{W}" height="{{H}}" rx="18"/></clipPath>')
    field_defs(o, c)
    o.append(f'    <linearGradient id="beam" x1="0" y1="0" x2="1" y2="0">'
             f'<stop offset="0" stop-color="{c["sweep"]}" stop-opacity="0"/>'
             f'<stop offset="1" stop-color="{c["sweep"]}" stop-opacity="0.9"/></linearGradient>')
    o.append(f'    <linearGradient id="rule" x1="0" y1="0" x2="1" y2="0">'
             f'<stop offset="0" stop-color="{c["brand"]}" stop-opacity="0.9"/>'
             f'<stop offset="1" stop-color="{c["brand"]}" stop-opacity="0"/></linearGradient>')
    o.append('  </defs>')

    # ---- ground and field -------------------------------------------------
    o.append('  <g clip-path="url(#card)">')
    o.append(f'    <rect width="{W}" height="{{H}}" fill="{c["ground"]}"/>')
    field(o, c)
    o.append('  </g>')
    o.append(f'  <rect x="0.5" y="0.5" width="{W-1}" height="{{HB}}" rx="18" fill="none" stroke="{c["line"]}"/>')

    # ---- the answer strip -------------------------------------------------
    strip(o, c)

    # ---- identity ---------------------------------------------------------
    y = 36 + STRIP_H + 82
    o.append(f'  <text x="{PAD}" y="{y}" font-size="56" font-weight="700" letter-spacing="7" '
             f'fill="url(#sweep)">ALI TAMIMI</text>')
    # Full width, fading to the right: the wordmark owns the whole line, so
    # the right side reads as composed rather than as a hole.
    o.append(f'  <rect x="{PAD+2}" y="{y+22}" width="{CONTENT}" height="2" rx="1" fill="url(#rule)"/>')
    o.append(txt(PAD + 2, y + 58, "AI Solutions Engineer", c["ink"], 21, 600))
    o.append(txt(PAD + 2, y + 86, "Full stack engineer specialising in UI/UX and frontend architecture.",
                 c["ink"], 17))
    o.append(txt(PAD + 2, y + 110, "9XAI Fellow · Al Hussein Technical University", c["faint"], 13))

    # ---- what I do --------------------------------------------------------
    y += 156
    o.append(section(y, "WHAT I DO", c))
    y += 40
    for label, detail in ROLES:
        o.append(f'  <circle cx="{PAD}" cy="{y}" r="4.3" stroke="{c["brand"]}" stroke-width="1.6" fill="none"/>')
        o.append(txt(PAD + 18, y + 4, label, c["ink"], 11.5, 600, 1.6))
        o.append(txt(PAD + 136, y + 4, detail, c["ink"], 14.5))
        y += 34

    # ---- stack ------------------------------------------------------------
    y += 26
    o.append(section(y, "STACK", c))
    y += 34
    o.append(txt(PAD, y, "INTERFACE", c["brand"], 9.5, 700, 1.6))
    rows = [(y + 20, INTERFACE)]
    y = marks_row(o, y + 20, INTERFACE, c)
    o.append(txt(PAD, y + 14, "SYSTEMS", c["brand"], 9.5, 700, 1.6))
    rows.append((y + 34, SYSTEMS))
    y = marks_row(o, y + 34, SYSTEMS, c)
    spotlight(o, rows, c)

    # ---- selected work ----------------------------------------------------
    # The same air above this label as above every other section's; at 22
    # it sat half as far from the stack as STACK sits from WHAT I DO.
    y += 44
    o.append(section(y, "SELECTED WORK", c))
    y += 36
    # Two columns the whole way down. The FEATURED carry an image above the
    # words; the rest sit in the same grid without one, so the section reads
    # as one thing rather than a feature strip and a list. Each row is as
    # tall as its tallest card, so the next row starts level. Every card's
    # type sits flush with its image's left edge, including those without an
    # image, so every row reads as the same grid. Ali's call, 2026-09-27: the
    # centred type read as a caption rather than a column. A card left alone
    # on the last row spans both columns rather than hanging in one: the
    # portfolio keeps its words in the first and its address in the second.
    colw = round((CONTENT - 40) / 2)
    imgh = round(colw / 1.6)          # the screenshots' own aspect, uncropped
    made = set()                      # the screen clocks' masks, drawn once
    for r in range(0, len(WORK), 2):
        top, tallest = y, 0
        row = WORK[r:r + 2]
        for col, (name, what, tech) in enumerate(row):
            cx = PAD + col * (colw + 40)
            here = name == PORTFOLIO
            cw = colw if len(row) == 2 or here else colw * 2 + 40
            cy = top
            pic = shots.get(name)
            if pic:
                shot(o, cx, cy, cw, imgh, pic, c, f"shot{r}{col}", (r // 2 + col) % 2, made)
                cy += imgh + 18
            o.append(txt(cx, cy + 12, name, c["brand"], 14, 700, 1.4))
            ly = cy + 36
            for line in wrap(what, 14, cw):
                o.append(txt(cx, ly, line, c["ink"], 14))
                ly += 19
            o.append(txt(cx, ly + 4, tech, c["faint"], 12))
            if here:
                ax = cx + colw + 40
                o.append(txt(ax, cy + 12, BANNER_CALL, c["brand"], 14, 700, 1.4))
                o.append(txt(ax, cy + 51, ADDRESS, c["ink"], 27, 700))
                o.append(txt(ax, ly + 4, ADDRESS_NOTE, c["faint"], 12))
            tallest = max(tallest, ly + 4 - top)
        y = top + tallest + 44
    y += 10

    # ---- architecture -----------------------------------------------------
    o.append(section(y, "ARCHITECTURE", c))
    y += 52
    bw, gap, bh = 182, 40, 52
    cy = y + bh / 2
    xs = [PAD + i * (bw + gap) for i in range(4)]
    for i in range(3):
        o.append(f'  <path d="M{xs[i]+bw} {cy} H{xs[i+1]}" stroke="{c["line"]}" stroke-width="1.5"/>')
        o.append(f'  <path d="M{xs[i+1]-9} {cy-4} l5 4 l-5 4" stroke="{c["faint"]}" '
                 f'stroke-width="1.4" fill="none"/>')
    o.append(txt(PAD, y - 12, "the request", c["faint"], 11))
    # The request, as a beam with a tail. Drawn BEFORE the nodes, so their
    # opaque fill hides it: it shows in the gaps and passes behind each box.
    # It lands in each box, rests while the box works, and travels on at one
    # steady speed. It starts and stops behind the boxes, so easing there would
    # never be seen; in the gaps, where it is seen, it moves calmly.
    kp = "0;0;0.33333;0.33333;0.66667;0.66667;1;1"
    kt = ";".join(str(round(t / ARCH, 4)) for t in (0, *HOPS, ARCH))
    show = ";".join(str(round(t / ARCH, 4)) for t in (0, 0.1, 0.2, LANDS[3][0] + 0.1, LANDS[3][0] + 0.3, ARCH))
    o.append(f'  <g><rect x="-30" y="-2" width="30" height="4" rx="2" fill="url(#beam)"/>'
             f'<circle r="4.5" fill="{c["sweep"]}"/>'
             f'<animateMotion dur="{ARCH}s" repeatCount="indefinite" keyPoints="{kp}" '
             f'keyTimes="{kt}" calcMode="linear" '
             f'path="M{xs[0]+bw/2} {cy} H{xs[3]+bw/2}"/>'
             f'<animate attributeName="opacity" values="0;0;1;1;0;0" '
             f'keyTimes="{show}" dur="{ARCH}s" repeatCount="indefinite"/></g>')
    for i, (top, sub) in enumerate(PIPE):
        # Each node brightens as the request lands in it and stays lit while
        # it rests there, placed by keyTimes so the glows stay locked to the beam.
        arrive, leave = LANDS[i]
        kt = ";".join(str(round(t / ARCH, 4)) for t in (0, arrive - 0.2, arrive, leave, leave + 0.6, ARCH))
        o.append(f'  <g><rect x="{xs[i]}" y="{y}" width="{bw}" height="{bh}" rx="10" '
                 f'fill="{c["inset"]}" stroke="{c["brand"]}" stroke-width="1.2" stroke-opacity="0.3">'
                 f'<animate attributeName="stroke-opacity" '
                 f'values="0.3;0.3;1;1;0.3;0.3" keyTimes="{kt}" dur="{ARCH}s" repeatCount="indefinite"/></rect>'
                 f'<text x="{xs[i]+bw/2}" y="{y+21}" text-anchor="middle" font-size="11.5" '
                 f'font-weight="600" letter-spacing="1.6" fill="{c["ink"]}">{top}</text>'
                 f'<text x="{xs[i]+bw/2}" y="{y+39}" text-anchor="middle" font-size="11" '
                 f'fill="{c["faint"]}">{esc(sub)}</text></g>')
    # The response runs its own lane under the row, dashed, as separate tokens.
    ret = round(y + bh + 24)
    lane = (f'M{xs[3]+bw/2} {y+bh} V{ret} H{xs[0]+bw/2} V{y+bh}')
    o.append(f'  <path d="{lane}" stroke="{c["line"]}" stroke-width="1.5" fill="none" '
             f'stroke-dasharray="3 5"/>')
    for i in range(3):
        start = TOKENS_AT + i * TOKEN_GAP
        at, end = round(start / ARCH, 3), round((start + TOKEN_RUN) / ARCH, 3)
        o.append(f'  <rect x="-4" y="-1.5" width="8" height="3" rx="1.5" fill="{c["sweep"]}" '
                 f'opacity="0">'
                 f'<animateMotion dur="{ARCH}s" repeatCount="indefinite" path="{lane}" '
                 f'keyPoints="0;0;1;1" keyTimes="0;{at};{end};1" calcMode="linear"/>'
                 f'<animate attributeName="opacity" values="0;0;0.95;0.95;0;0" '
                 f'keyTimes="0;{at};{round(at+0.02,3)};{round(end-0.02,3)};{end};1" '
                 f'dur="{ARCH}s" repeatCount="indefinite"/></rect>')
    o.append(txt((xs[0] + xs[3] + bw) / 2, ret + 17, "response tokens streamed back over SSE",
                 c["faint"], 11.5, anchor="middle"))
    y = ret + 50

    # Still rows: a second moving thing here competes with the beam.
    o.append(txt(PAD, y, "PLATFORM", c["brand"], 9.5, 700, 1.6))
    o.append(txt(PAD + 92, y, "the services every request runs on", c["faint"], 11))
    y = chips(o, y + 14, PLATFORM, c) + 30
    o.append(txt(PAD, y, "INTERFACE LAYER", c["brand"], 9.5, 700, 1.6))
    o.append(txt(PAD + 136, y, "what the client does with each token as it arrives", c["faint"], 11))
    y = chips(o, y + 14, CLIENT, c) + 46

    # ---- this year --------------------------------------------------------
    if stats:
        o.append(section(y, "THIS YEAR", c))
        y += 44
        figures = [(f'{stats["total"]:,}', "contributions"),
                   (str(stats.get("best_streak", stats["streak"])), "longest daily streak"),
                   (str(stats["active_days"]), "active days")]
        for i, (big, small) in enumerate(figures):
            x = PAD + i * 230
            o.append(txt(x, y, big, c["ink"], 27, 700))
            # A comma is about half a digit wide. Counting it as a whole one
            # left twice the gap after 1,025 that there was after 24.
            wide = sum(8 if ch == "," else 16.2 for ch in big)
            o.append(txt(round(x + wide + 12, 1), y, small, c["muted"], 14))
        y += 34

        # The language bar. TypeScript is the largest share of everything
        # written, which is the frontend claim made as a fact rather than a
        # sentence. Drawn once, from the left; the base width is the final
        # one, so a renderer without SMIL still shows the whole bar.
        if langs:
            by = langs["bytes"]
            total = sum(by.values())
            top = sorted(by.items(), key=lambda kv: -kv[1])[:5]
            shown = sum(v for _, v in top)
            segs = top + ([("Other", total - shown)] if total - shown > 0 else [])
            # Greys, largest share brightest. Never the hairline colour: at line
            # on the dark ground, HTML's legend dot did not show at all.
            tone = c["bar"]
            o.append(f'  <clipPath id="langbar"><rect x="{PAD}" y="{y}" width="{CONTENT}" height="10">'
                     f'<animate attributeName="width" values="0;{CONTENT}" dur="1.1s" begin="0s" '
                     f'fill="freeze" calcMode="spline" keySplines="0.16 1 0.3 1"/></rect></clipPath>')
            o.append('  <g clip-path="url(#langbar)">')
            bx = PAD
            for i, (name, v) in enumerate(segs):
                seg = CONTENT * v / total
                o.append(f'  <rect x="{round(bx,1)}" y="{y}" width="{round(max(seg-2,1),1)}" '
                         f'height="10" rx="5" fill="{tone[min(i,5)]}" '
                         f'opacity="{1 if i < 2 else 0.55}"/>')
                bx += seg
            o.append('  </g>')
            lx = PAD
            for i, (name, v) in enumerate(segs[:4]):
                pct = 100 * v / total
                o.append(f'  <circle cx="{lx+4}" cy="{y+28}" r="4" fill="{tone[min(i,5)]}" '
                         f'opacity="{1 if i < 2 else 0.55}"/>')
                o.append(txt(lx + 14, y + 32, f"{name} {pct:.0f}%",
                             c["ink"] if i < 2 else c["faint"], 12, 600 if i < 2 else None))
                lx += 26 + len(f"{name} {pct:.0f}%") * 7.1
            y += 50

    height = y + 26
    o.append('</svg>')

    return ("\n".join(o)
            .replace("{H}", str(height))
            .replace("{HB}", str(height - 1))
            .replace("{MID}", str(round(height * 0.45)))
            .replace("{FOOT}", str(height + 60)) + "\n")


def main():
    root = pathlib.Path(__file__).resolve().parent
    stats_file, langs_file = root / "stats.json", root / "langs.json"
    stats = json.loads(stats_file.read_text()) if stats_file.exists() else None
    langs = json.loads(langs_file.read_text()) if langs_file.exists() else None
    assets = root.parent / "assets"
    assets.mkdir(exist_ok=True)
    # Project images, when Ali has dropped them in. Nothing placeholder is
    # drawn in their absence: the row simply renders as text. <name>-2,
    # <name>-3 and on, when present, join the first and the card cycles
    # through them.
    shots = {}
    for name, _, _ in WORK[:FEATURED]:
        slug = name.lower().replace(" ", "-")
        found = []
        for stem in [slug] + [f"{slug}-{k}" for k in range(2, 6)]:
            for ext in (".png", ".jpg", ".jpeg"):
                p = assets / "shots" / f"{stem}{ext}"
                if p.exists():
                    found.append(p)
                    break
            else:
                break
        if found:
            shots[name] = found

    for name, palette in (("dark", DARK),):
        out = assets / f"card-{name}.svg"
        svg = build(palette, stats, langs, shots)
        out.write_text(svg)
        # Past roughly 35 indefinitely-repeating animations a headless renderer
        # stops advancing the clock and the card screenshots frozen. Counting
        # it here keeps that ceiling visible.
        loops = svg.count('repeatCount="indefinite"')
        flag = "  <-- over the headless ceiling" if loops > 35 else ""
        print(f"assets/card-{name}.svg  ({out.stat().st_size:,} bytes, {loops} looping"
              f"{', ' + str(len(shots)) + ' images' if shots else ''}){flag}")

        room = assets / "room.jpg"
        for kind in BANNERS if room.exists() else ():
            for tail, still in (("", False), ("-still", True)):
                drawn = assets / f"banner-{kind}{tail}.svg"
                drawn.write_text(banner(palette, kind, room.read_bytes(), still))
                print(f"assets/{drawn.name}  ({drawn.stat().st_size:,} bytes)")

        for slug, label, kind, d in LINKS:
            btn = assets / f"link-{slug}-{name}.svg"
            btn.write_text(button(palette, label, kind, d))
            print(f"  {btn.name}  ({btn.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
