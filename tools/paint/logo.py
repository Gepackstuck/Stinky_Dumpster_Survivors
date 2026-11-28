import json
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
PARTS = os.path.join(ROOT, "assets", "hd", "ui", "logo")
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


def letter_image(mask):
    outline = gen_art.dilate4(gen_art.dilate4(gen_art.dilate4(mask)))
    shadow = gen_art.new_mask(W, H)
    shadow.paste(outline, (3, 3))
    img = gen_art.new_img(W, H)
    gen_art.paint(img, gen_art.minus(shadow, outline), (255, 20, 150))
    gen_art.paint(img, outline, (0, 0, 0))
    gen_art.paint(img, mask, (255, 232, 36))
    lower = gen_art.new_mask(W, H)
    gen_art.rect(lower, 0, 24, W, 44)
    gen_art.dither(img, gen_art.inter(mask, lower), (255, 128, 20), "checker")
    hl = gen_art.new_mask(W, H)
    gen_art.rect(hl, 0, 6, W, 12)
    gen_art.paint(img, gen_art.inter(mask, hl), (255, 252, 170))
    full = gen_art.union(outline, shadow)
    bb = full.getbbox()
    return img.crop(bb), bb


def export_parts():
    os.makedirs(PARTS, exist_ok=True)
    chars, atlas = load_font()
    rng = random.Random(5)
    layout = {"letters": [], "drips": []}
    x = 12
    for i, ch in enumerate("ПОМОЙКА"):
        lm = letter_mask(chars, atlas, ch, 4, rng.uniform(-3, 3), rng)
        dy = rng.randint(-2, 2)
        mask = gen_art.new_mask(W, H)
        mask.paste(255, (int(x) - 24, 6 + dy - 24), lm)
        img, bb = letter_image(mask)
        name = "letter_%d.png" % i
        img.save(os.path.join(PARTS, name))
        layout["letters"].append({"file": name, "x": bb[0], "y": bb[1], "w": img.width, "h": img.height})
        layout["drips"].append({"x": bb[0] + img.width // 2, "y": bb[1] + img.height - 3})
        x += (chars[ord(ch)]["xadvance"] + 1) * 4
    bot, bw = compose("SURVIVORS", 2, 58, 54, 2, 9, (W, H))
    outline = gen_art.dilate4(gen_art.dilate4(bot))
    shadow = gen_art.new_mask(W, H)
    shadow.paste(outline, (3, 3))
    sub = gen_art.new_img(W, H)
    gen_art.paint(sub, gen_art.minus(shadow, outline), (255, 20, 150))
    gen_art.paint(sub, outline, (0, 0, 0))
    gen_art.paint(sub, bot, (240, 250, 255))
    gen_art.dither(sub, gen_art.inter(bot, gen_art.new_mask(W, H).point(lambda v: 255)), (150, 200, 255), "checker")
    bb = gen_art.union(outline, shadow).getbbox()
    sub.crop(bb).save(os.path.join(PARTS, "subtitle.png"))
    layout["subtitle"] = {"file": "subtitle.png", "x": bb[0], "y": bb[1]}
    period = 36
    wide = gen_art.new_img(period * 3, 16)
    wm = gen_art.new_mask(period * 3, 16)
    pts = [(xx, 8 + 4 * __import__("math").sin(6.283185 * xx / period)) for xx in range(0, period * 3, 2)]
    gen_art.line(wm, pts, 5)
    gen_art.paint(wide, gen_art.dilate4(wm), (0, 0, 0))
    gen_art.paint(wide, wm, (96, 56, 28))
    gen_art.dither(wide, wm, (60, 34, 16), "checker")
    wide.crop((period, 0, period * 2, 16)).save(os.path.join(PARTS, "ribbon.png"))
    layout["ribbon"] = {"file": "ribbon.png", "y": 70, "w": period, "h": 16}
    drop = gen_art.new_img(8, 11)
    dm = gen_art.new_mask(8, 11)
    gen_art.blob(dm, 4, 7, 2.4, 3.0, random.Random(3), 0.2, 8)
    gen_art.line(dm, [(4, 1), (4, 5)], 2)
    gen_art.paint(drop, gen_art.dilate4(dm), (0, 0, 0))
    gen_art.paint(drop, dm, (140, 255, 60))
    drop.save(os.path.join(PARTS, "drop.png"))
    json.dump(layout, open(os.path.join(PARTS, "layout.json"), "w"), indent=1)
    gd = ["class_name LogoLayout", "extends RefCounted", "", "const LETTERS: Array[Dictionary] = ["]
    gd += ['\t{"file": "%s", "x": %d, "y": %d},' % (l["file"], l["x"], l["y"]) for l in layout["letters"]]
    gd += ["]", "const DRIPS: Array[Vector2] = ["]
    gd += ["\tVector2(%d, %d)," % (d["x"], d["y"]) for d in layout["drips"]]
    gd += ["]", "const SUBTITLE: Vector2 = Vector2(%d, %d)" % (layout["subtitle"]["x"], layout["subtitle"]["y"])]
    gd += ["const RIBBON_Y: int = %d" % layout["ribbon"]["y"], "const RIBBON_W: int = %d" % layout["ribbon"]["w"], "const RIBBON_H: int = %d" % layout["ribbon"]["h"]]
    open(os.path.join(ROOT, "scripts", "ui", "logo_layout.gd"), "w", encoding="utf-8").write("\n".join(gd) + "\n")
    print("parts ok", len(layout["letters"]))


if __name__ == "__main__":
    main()
    export_parts()
