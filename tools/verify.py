#!/usr/bin/env python3
"""The card's audit gate: prove it is sound, then shoot it mid-motion.

Seven checks and three screenshots:

  1. The card parses as XML, and so does every link button.
  2. The number of indefinitely-repeating animations stays under the ceiling a
     headless renderer can cope with (see build.py).
  3. No <text> runs past the card's right edge — the regression that a longer
     sentence in build.py's copy causes every time.
  4. No <text> escapes the box drawn around it. Ali caught the STREAMING pill
     doing exactly that, five pixels of it, so the check exists now.
  5. The layout hash matches tools/layout.sha256 (see tools/snapshot.py), so a
     refactor cannot move a section unseen.
  6. The work shown is Ali's own: the card carries exactly the projects in
     PROJECTS, in that order, the README's description names each of them, every
     picture belongs to one, and no name that was taken off the profile stands
     anywhere in the repository.
  7. The way into the portfolio is there: the banner is the first thing in the
     README, in drawings that hold their own picture and stay light, both it
     and the first link button lead to HOME, and a visitor who asked for less
     motion gets a drawing in which nothing moves.

Then it shoots the card with every `begin` shifted negative. A headless
screenshot driven by --virtual-time-budget stops advancing the clock on a
document this animated, so the card comes out frozen on its first frame and
looks broken. Shifting every begin back by the moment we want to see lands the
load frame on an already-running animation instead, which is the only way to
verify the motion without watching it in a real browser.

Usage:  python3 tools/verify.py [--at 6.0] [--out DIR]
"""
import argparse, hashlib, os, pathlib, re, shutil, subprocess, sys, xml.etree.ElementTree as ET

W = 1000
CEILING = 35
MARGIN = 16
THEMES = ("dark",)   # one card since 2026-11-24, dark in both of GitHub's modes

HOME = "https://thepaddock.page"
PROJECTS = ["KHAYARAK", "THE VERDICT", "THE ARMORY", "GUESS THE PROMPT", "THE PADDOCK"]
BANNERS = {"wide": 1000, "tall": 500}
BANNER_MAX = 400_000     # bytes
# Names that were taken off the profile (Ali, 2026-12-26: only his own projects).
# Kept as fingerprints, so that the check doesn't print what it keeps out.
TAKEN_OFF = {"183fb6566b7a0fb4", "a3ce85f8c8a6616a",
             "832d293b4d30b48c", "dc6aa7ef4175b71e"}


def chrome():
    """The browser that shoots the card.

    Was a hardcoded macOS path, which meant the gate could only run on Ali's
    machine and the nightly job rebuilt and pushed the card with no check at
    all. The Actions runner has google-chrome on PATH; CHROME overrides.
    """
    for cand in (os.environ.get("CHROME"),
                 "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                 shutil.which("google-chrome"), shutil.which("google-chrome-stable"),
                 shutil.which("chromium-browser"), shutil.which("chromium")):
        if cand and pathlib.Path(cand).exists():
            return cand
    sys.exit("no Chrome or Chromium found; set CHROME=/path/to/binary")


CHROME = chrome()
NS = "{http://www.w3.org/2000/svg}"
ANIM = re.compile(r'<(animate|animateTransform|animateMotion)\b[^>]*/>')
BEGIN = re.compile(r'begin="(-?[\d.]+)s"')
TRANSLATE = re.compile(r"translate\(\s*(-?[\d.]+)[ ,]+(-?[\d.]+)\s*\)")

# Rough advance width per em: enough to catch a sentence running off the card,
# not enough to be trusted for layout.
ADVANCE = {"mono": 0.60, "sans": 0.55, "caps": 0.74}


def shift(svg, at):
    """Rewrite every begin so the document's load frame is the frame at `at`.

    An animation's local time is (t - begin), so a begin of (begin - at) puts
    it at exactly `at` when the page loads. Animations with no begin default
    to zero and get one.
    """
    def one(m):
        tag = m.group(0)
        if BEGIN.search(tag):
            return BEGIN.sub(lambda b: f'begin="{round(float(b.group(1)) - at, 3)}s"', tag)
        return tag[:-2] + f' begin="-{at}s"/>'
    return ANIM.sub(one, svg)


def extent(t):
    """A text run as (string, left, right) in user units, or None with no x.

    Uppercase runs get a wider per-em figure. Tracked caps are the thing that
    actually overflows, and averaging them in with lowercase prose is how the
    STREAMING pill came out five pixels too narrow.
    """
    s = "".join(t.itertext())
    if not s or t.get("x") is None:
        return None
    size = float(t.get("font-size", 16))
    if "mono" in (t.get("font-family") or ""):
        per = ADVANCE["mono"]
    else:
        per = ADVANCE["caps"] if s == s.upper() else ADVANCE["sans"]
    # A run with a textLength is drawn at exactly that width, in any typeface.
    wide = float(t.get("textLength") or len(s) * size * per + len(s) * float(t.get("letter-spacing", 0)))
    x, anchor = float(t.get("x")), t.get("text-anchor")
    left = x if anchor is None else (x - wide / 2 if anchor == "middle" else x - wide)
    return s, left, left + wide


def walk(el, dx=0.0):
    """Every element, with the horizontal offset of its translated ancestors.

    Without this the gate reads raw x attributes, so anything inside a
    translated group looks like it sits at zero — which is precisely where
    AMMAN, JO lives, the label that was hanging 37px past the margin while
    this check reported nothing.
    """
    m = TRANSLATE.search(el.get("transform") or "")
    if m:
        dx += float(m.group(1))
    yield el, dx
    for kid in el:
        yield from walk(kid, dx)


def overflow(path):
    """Every text run's right edge, worst first."""
    worst = []
    for el, dx in walk(ET.parse(path).getroot()):
        if el.tag == NS + "text":
            e = extent(el)
            if e:
                worst.append((round(e[2] + dx), e[0][:46]))
    return sorted(worst, reverse=True)


def escapes(path):
    """Type that runs outside the box drawn around it.

    Any group holding exactly one rect and some text is a chip: the status
    pill, a tool in the trace, a pipeline node, a link button. The rect is the
    box and the text has to sit inside it with a little air. This is the check
    that would have caught the STREAMING pill before it shipped.
    """
    out = []
    root_el = ET.parse(path).getroot()
    # The root counts as a container too: a link button is a rect, a mark and
    # a label sitting directly in its own <svg>, with no group around them.
    for g, dx in walk(root_el):
        if g is not root_el and g.tag != NS + "g":
            continue
        rects, texts = g.findall(NS + "rect"), g.findall(NS + "text")
        if len(rects) != 1 or not texts or rects[0].get("width") is None:
            continue
        bx = float(rects[0].get("x", 0)) + dx
        bw = float(rects[0].get("width"))
        for t in texts:
            e = extent(t)
            if not e:
                continue
            left, right = e[1] + dx, e[2] + dx
            if left < bx + 3 or right > bx + bw - 3:
                out.append(f"{e[0]!r} spans {round(left)}..{round(right)} in a box "
                           f"of {round(bx)}..{round(bx + bw)}")
    return out


def project_names(path):
    """The names over the projects on the card, in order: the only bold 14 px type."""
    return [t.text for t in ET.parse(path).getroot().iter(NS + "text")
            if t.get("font-size") == "14" and t.get("font-weight") == "700" and t.text != "WALK IN"]


def taken_off(root):
    """Every place a name in TAKEN_OFF still stands: file names, text, drawings."""
    found = []
    for f in sorted(root.rglob("*")):
        rel = f.relative_to(root)
        if not f.is_file() or rel.parts[0] == ".git" or "__pycache__" in rel.parts:
            continue
        said = [str(rel)]
        if f.suffix in (".md", ".py", ".svg", ".yml", ".json"):
            said += re.sub(r"base64,[A-Za-z0-9+/=]+", "", f.read_text()).splitlines()
        for n, line in enumerate(said):
            for word in re.findall(r"[a-z0-9]+", line.lower()):
                if hashlib.sha256(word.encode()).hexdigest()[:16] in TAKEN_OFF:
                    found.append(f"{rel}{f':{n}' if n else ''}: a name that was taken off the profile")
                    break
    return found


def work(root):
    """The projects on the card, in the README's description and in assets/shots."""
    out = []
    shown = project_names(root / "assets" / "card-dark.svg")
    if shown != PROJECTS:
        out.append(f"the card shows {len(shown)} projects that aren't the {len(PROJECTS)} in PROJECTS, in that order")
    card = re.search(r'<img src="assets/card-dark\.svg[^>]*alt="([^"]*)"', (root / "README.md").read_text())
    said = card.group(1).lower() if card else ""
    at = [said.find(name.lower() + ", ", max(said.find("selected work"), 0)) for name in PROJECTS]
    if -1 in at or at != sorted(at):
        out.append("README: the card's description doesn't name every project, in the card's order")
    slugs = [name.lower().replace(" ", "-") for name in PROJECTS]
    for f in sorted((root / "assets" / "shots").iterdir()):
        if re.sub(r"-\d$", "", f.stem) not in slugs:
            out.append("assets/shots holds a picture of a project the card doesn't show")
    return out + taken_off(root)


def way_in(root):
    """The banner and the first link button."""
    out, readme = [], (root / "README.md").read_text()
    if not re.match(r'<p align="center">\s*<a href="' + re.escape(HOME) + r'"[^>]*>\s*<picture>\s*'
                    r'<source media="\(max-width: \d+px\) and \(prefers-reduced-motion: reduce\)" srcset="assets/banner-tall-still\.svg\?v=\d+">\s*'
                    r'<source media="\(max-width: \d+px\)" srcset="assets/banner-tall\.svg\?v=\d+">\s*'
                    r'<source media="\(prefers-reduced-motion: reduce\)" srcset="assets/banner-wide-still\.svg\?v=\d+">\s*'
                    r'<img src="assets/banner-wide\.svg\?v=\d+"[^>]*alt="[^"]+">\s*</picture>\s*</a>\s*</p>\n', readme):
        out.append("README: the first thing isn't the banner, linked to the portfolio and with its phone and still drawings")
    first = re.search(r'<a href="([^"]+)"[^>]*><img height="44"', readme)
    if not first or first.group(1) != HOME:
        out.append("README: the first link button doesn't lead to the portfolio")
    for kind, wide in [(k + tail, w) for k, w in BANNERS.items() for tail in ("", "-still")]:
        path = root / "assets" / f"banner-{kind}.svg"
        if not path.exists():
            out.append(f"{path.name}: missing")
            continue
        svg = path.read_text()
        try:
            ET.fromstring(svg)
        except ET.ParseError as e:
            out.append(f"{path.name}: not well-formed — {e}")
            continue
        if len(svg.encode()) > BANNER_MAX:
            out.append(f"{path.name}: {len(svg.encode()):,} bytes, the most is {BANNER_MAX:,}")
        refs = re.findall(r'href="([^"]{0,40})', svg)
        if len(refs) != 1 or not refs[0].startswith("data:image/jpeg;base64,"):
            out.append(f"{path.name}: has to hold one picture, embedded")
        if kind.endswith("-still") and re.search(r"<style|<animate|<set", svg):
            out.append(f"{path.name}: moves for a visitor who asked for less motion")
        out += [f"{path.name}: text reaches {right}px (limit {wide - MARGIN}) — {s!r}"
                for right, s in overflow(path) if right > wide - MARGIN]
        out += [f"{path.name}: {e}" for e in escapes(path)]
    return out


def shoot(source, png, wide, high):
    """One picture of a drawing, at twice its size. Returns what went wrong, or nothing."""
    png.unlink(missing_ok=True)
    run = subprocess.run(
        [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-sandbox",
         f"--window-size={wide},{high}", "--force-device-scale-factor=2",
         f"--screenshot={png}", source.as_uri()],
        capture_output=True, text=True)
    if not png.exists() or not png.stat().st_size:
        return f"{png.name}: screenshot failed — {run.stderr.strip()[:200]}"


ap = argparse.ArgumentParser()
ap.add_argument("--at", type=float, default=6.0, help="the second of the loop to shoot")
ap.add_argument("--out", default="/tmp", help="where the PNGs go")
a = ap.parse_args()

root = pathlib.Path(__file__).resolve().parent.parent
out = pathlib.Path(a.out)
out.mkdir(parents=True, exist_ok=True)
bad = []

for theme in THEMES:
    svg_path = root / "assets" / f"card-{theme}.svg"
    svg = svg_path.read_text()

    try:
        height = ET.fromstring(svg).get("height")
    except ET.ParseError as e:
        bad.append(f"{theme}: not well-formed — {e}")
        continue

    loops = svg.count('repeatCount="indefinite"')
    if loops > CEILING:
        bad.append(f"{theme}: {loops} looping animations, ceiling is {CEILING}")

    over = [w for w in overflow(svg_path) if w[0] > W - MARGIN]
    for right, s in over:
        bad.append(f"{theme}: text reaches {right}px (limit {W - MARGIN}) — {s!r}")

    for esc in escapes(svg_path):
        bad.append(f"{theme}: {esc}")

    # The link buttons are cards too, small ones, and their labels set their
    # width — so they get the same containment check and the same parse.
    for btn in sorted((root / "assets").glob(f"link-*-{theme}.svg")):
        try:
            ET.parse(btn)
        except ET.ParseError as e:
            bad.append(f"{btn.name}: not well-formed — {e}")
            continue
        for esc in escapes(btn):
            bad.append(f"{btn.name}: {esc}")

    frame = out / f"card-{theme}-at{a.at}s.svg"
    frame.write_text(shift(svg, a.at))
    png = out / f"card-{theme}.png"
    wrong = shoot(frame, png, W, height)
    if wrong:
        bad.append(wrong)

    print(f"{theme:5}  {height}px tall  {loops} looping  "
          f"widest text {overflow(svg_path)[0][0]}px  ->  {'no shot' if wrong else png}")

# 6 and 7. Whose work it shows, and the way into the portfolio.
bad += work(root) + way_in(root)
for kind in BANNERS:
    path = root / "assets" / f"banner-{kind}-still.svg"
    if path.exists():
        # The still one: a picture is taken before the lights have come on.
        svg, png = path.read_text(), out / f"banner-{kind}.png"
        wide, high = re.search(r'width="(\d+)" height="(\d+)"', svg).groups()
        wrong = shoot(path, png, wide, high)
        bad += [wrong] if wrong else []
        print(f"{kind:5}  {wide} x {high}  {len(svg.encode()):,} bytes  ->  {'no shot' if wrong else png}")

# 5. The layout has not moved. tools/snapshot.py builds the card without its
#    live figures and compares the hash to the pinned one; a refactor that
#    shifts a section passes every check above and fails this one.
snap = subprocess.run([sys.executable, str(root / "tools" / "snapshot.py")],
                      capture_output=True, text=True)
print(snap.stdout.strip() or snap.stderr.strip())
if snap.returncode:
    bad.append(snap.stderr.strip() or snap.stdout.strip())

if bad:
    print("\nFAIL")
    print("\n".join(f"  {b}" for b in bad))
    sys.exit(1)
print("\nOK")
