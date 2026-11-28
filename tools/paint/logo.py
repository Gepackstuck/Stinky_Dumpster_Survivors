import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from PIL import Image

import gen_art

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
FONT_FNT = os.path.join(ROOT, "assets", "fonts", "pixel_font.fnt")
FONT_PNG = os.path.join(ROOT, "assets", "fonts", "pixel_font.png")
OUT = os.path.join(ROOT, "assets", "hd", "ui", "logo.png")
W, H = 236, 84


def load_font():
    chars = {}
    for line in open(FONT_FNT, encoding="utf-8"):
        if line.startswith("char "):
            f = dict(re.findall(r"(\w+)=(-?\d+)", line))
            chars[int(f["id"])] = {k: int(v) for k, v in f.items()}
    return chars, Image.open(FONT_PNG).convert("RGBA")


def glyph(chars, atlas, ch):
    c = chars[ord(ch)]
    return atlas.crop((c["x"], c["y"], c["x"] + c["width"], c["y"] + c["height"]))


def letter_mask(chars, atlas, ch, scale, rot, rng):
    g = glyph(chars, atlas, ch)
    alpha = g.getchannel("A").point(lambda v: 255 if v > 40 else 0)
    big = alpha.resize((alpha.width * scale, alpha.height * scale), Image.NEAREST)
    pad = 6 * scale
    canvas = Image.new("L", (big.width + pad * 2, big.height + pad * 2), 0)
    canvas.paste(big, (pad, pad))
    return canvas.rotate(rot, resample=Image.NEAREST, expand=False)


def compose(text, scale, x0, y0, tilt, seed, size):
    chars, atlas = load_font()
    rng = random.Random(seed)
    mask = gen_art.new_mask(*size)
    x = x0
    for ch in text:
        lm = letter_mask(chars, atlas, ch, scale, rng.uniform(-tilt, tilt), rng)
        dy = rng.randint(-2, 2)
        mask.paste(255, (int(x) - 6 * scale, y0 + dy - 6 * scale), lm)
        x += (chars[ord(ch)]["xadvance"] + 1) * scale
    return mask, x - x0


def main():
    img = gen_art.new_img(W, H)
    rng = random.Random(77)
    top, tw = compose("ПОМОЙКА", 4, 12, 6, 3, 5, (W, H))
    bot, bw = compose("SURVIVORS", 2, 58, 54, 2, 9, (W, H))
    ribbon = gen_art.new_mask(W, H)
    pts = [(x, 75 + 3 * ((x // 18) % 2) + (x % 9) // 4) for x in range(0, W, 3)]
    gen_art.line(ribbon, pts, 5)
    outline_top = gen_art.dilate4(gen_art.dilate4(gen_art.dilate4(top)))
    outline_bot = gen_art.dilate4(gen_art.dilate4(bot))
    shadow = gen_art.new_mask(W, H)
    shadow.paste(gen_art.union(outline_top, outline_bot), (3, 3))
    gen_art.paint(img, gen_art.minus(shadow, gen_art.union(outline_top, outline_bot)), (255, 20, 150))
    gen_art.paint(img, gen_art.dilate4(ribbon), (0, 0, 0))
    gen_art.paint(img, ribbon, (96, 56, 28))
    gen_art.dither(img, gen_art.inter(ribbon, gen_art.new_mask(W, H).point(lambda v: 255)), (60, 34, 16), "checker")
    gen_art.paint(img, outline_top, (0, 0, 0))
    gen_art.paint(img, outline_bot, (0, 0, 0))
    gen_art.paint(img, top, (255, 232, 36))
    lower = gen_art.new_mask(W, H)
    gen_art.rect(lower, 0, 24, W, 44)
    gen_art.dither(img, gen_art.inter(top, lower), (255, 128, 20), "checker")
    hl = gen_art.new_mask(W, H)
    gen_art.rect(hl, 0, 6, W, 12)
    gen_art.paint(img, gen_art.inter(top, hl), (255, 252, 170))
    gen_art.paint(img, bot, (240, 250, 255))
    gen_art.dither(img, gen_art.inter(bot, gen_art.new_mask(W, H).point(lambda v: 255)), (150, 200, 255), "checker")
    drips = gen_art.new_mask(W, H)
    xs = [x for x in range(14, 14 + int(tw), 3)]
    for _ in range(9):
        x = rng.choice(xs)
        y0 = 37
        ln = rng.randint(4, 10)
        gen_art.line(drips, [(x, y0), (x, y0 + ln)], rng.choice([2, 3]))
        gen_art.blob(drips, x, y0 + ln, 2.2, 2.6, random.Random(rng.randint(1, 999)), 0.3, 8)
    drips = gen_art.inter(drips, gen_art.minus(gen_art.new_mask(W, H).point(lambda v: 255), top))
    gen_art.paint(img, gen_art.dilate4(drips), (0, 0, 0))
    gen_art.paint(img, drips, (140, 255, 60))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT)
    print("ok", OUT, img.size)


if __name__ == "__main__":
    main()
