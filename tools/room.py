#!/usr/bin/env python3
"""Put a new picture of the room into the banner, in one go.

    python3 tools/room.py <picture>

The picture is the portfolio's first view, straight on, 2400 x 1260 or larger
in that shape (a window of 1200 x 630 at sharpness 2), without the page's bar
or buttons. This cuts out the part the banner uses, saves it as
assets/room.jpg, draws the banners again, and raises the number after ?v= in
the README, because GitHub's proxy keeps an old picture until its address
changes.

A picture from another place in the room needs its own cut: --cut takes the
left, top and right edge as shares of the picture. The room's sign has to come
out whole and in the middle, where SIGN in tools/build.py says it hangs.

Runs on Ali's Mac only, because it needs Pillow; the nightly job never calls it.
"""
import argparse, io, pathlib, re, sys

from PIL import Image

sys.dont_write_bytecode = True
import build  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
HEAVIEST = 280_000       # bytes; a third more once embedded, so a banner stays under 400 KB
SHAPE = 1200 / 630
CUT = (331 / 2400, 320 / 1260, 2069 / 2400)

ap = argparse.ArgumentParser()
ap.add_argument("picture")
ap.add_argument("--cut", type=lambda s: tuple(float(v) for v in s.split(",")), default=CUT)
a = ap.parse_args()

pic = Image.open(a.picture).convert("RGB")
if a.cut == CUT and abs(pic.width / pic.height - SHAPE) > 0.01:
    sys.exit(f"{pic.width} x {pic.height} isn't the first view's shape (1200 x 630); give --cut left,top,right")
left, top, right = a.cut[0] * pic.width, a.cut[1] * pic.height, a.cut[2] * pic.width
bottom = top + (right - left) * build.ROOM_H / build.ROOM_W
if bottom > pic.height + 1:
    sys.exit("the cut runs past the bottom of the picture")
if right - left < build.ROOM_W * 0.95:
    sys.exit(f"too small: the cut is {right - left:.0f} px wide and the banner wants {build.ROOM_W}")
pic = pic.resize((build.ROOM_W, build.ROOM_H), Image.LANCZOS, box=(left, top, right, min(bottom, pic.height)))

for quality in range(90, 60, -1):
    out = io.BytesIO()
    pic.save(out, "JPEG", quality=quality, optimize=True, progressive=True)
    if out.tell() <= HEAVIEST:
        break
(ROOT / "assets" / "room.jpg").write_bytes(out.getvalue())
print(f"assets/room.jpg  {build.ROOM_W} x {build.ROOM_H}, {out.tell():,} bytes, quality {quality}")

readme = ROOT / "README.md"
readme.write_text(re.sub(r"(banner-[\w-]+\.svg\?v=)(\d+)", lambda m: m[1] + str(int(m[2]) + 1), readme.read_text()))
build.main()
