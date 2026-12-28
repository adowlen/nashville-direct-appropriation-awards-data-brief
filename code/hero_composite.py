# Hero: generated illustration (hero_source/*.webp, supplied by parent run) with headline composited over a dark scrim band at top via Pillow.
import os, glob
from PIL import Image, ImageDraw, ImageFont
PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = sorted(glob.glob(PKG + "/hero_source/*.webp"))[0]
art = Image.open(src).convert("RGB")
W, H = 1600, 1000
art = art.resize((W, H))
overlay = Image.new("RGB", (W, 300), (24, 24, 24))
art.paste(overlay, (0, 0))
d = ImageDraw.Draw(art)
d.rectangle([0, 296, W, 300], fill=(245, 158, 11))
def font(sz, bold=True):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    try: return ImageFont.truetype(p, sz)
    except Exception: return ImageFont.load_default()
lines = [l.strip() for l in open(PKG + "/hero-headline.txt") if l.strip()]
def fit(text, start, bold=True):
    sz = start
    while sz > 20:
        f = font(sz, bold)
        if d.textlength(text, font=f) <= W - 112: return f
        sz -= 4
    return font(sz, bold)
d.text((56, 42), lines[0], font=fit(lines[0], 76), fill=(245, 158, 11))
if len(lines) > 1: d.text((56, 150), lines[1], font=fit(lines[1], 34), fill=(245, 245, 245))
if len(lines) > 2: d.text((56, 215), lines[2], font=fit(lines[2], 25, bold=False), fill=(170, 215, 210))
d.text((56, 930), "Machine Readable - Nashville Direct Appropriation Awards, 2026-12-28", font=font(26, bold=False), fill=(245, 245, 245))
art.save(PKG + "/hero.png")
print(art.size, src)
