import os
import random
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gen_art import BLACK, blob, dilate4, dither, inter, line, minus, new_img, paint, px, rect, union
import layers

P = 4.0 / 3.0

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
OUT_DIR = os.path.join(ROOT, "assets", "hd", "ui", "room")
CASS_DIR = os.path.join(ROOT, "assets", "hd", "ui", "cassettes")
PREV_DIR = os.path.join(ROOT, "tools", "_preview", "room")

WARM_RIM = (255, 190, 90)

BODY = layers.ramp3((158, 154, 146), (104, 100, 94), (50, 48, 45))
CRATE = layers.ramp3((150, 112, 62), (108, 78, 44), (58, 40, 24))
SLOT = layers.ramp3((44, 44, 46), (26, 26, 28), (12, 12, 14))
EJECT = layers.ramp3((220, 96, 74), (168, 50, 38), (88, 22, 18))
WIRE = layers.ramp3((90, 90, 96), (58, 58, 64), (30, 30, 34))
SOCKET = layers.ramp3((168, 156, 142), (116, 104, 92), (58, 52, 46))
BULB = layers.ramp3((255, 242, 190), (255, 212, 120), (200, 138, 60))
WOOD = layers.ramp3((150, 112, 62), (108, 78, 44), (58, 40, 24))
WOOD2 = layers.ramp3((132, 96, 54), (96, 68, 38), (52, 36, 22))
TIRE = layers.ramp3((66, 64, 66), (44, 42, 46), (24, 24, 26))
BAG = layers.ramp3((152, 150, 140), (112, 110, 104), (62, 60, 56))
BAG2 = layers.ramp3((132, 152, 120), (96, 114, 90), (52, 66, 50))
MATTRESS = layers.ramp3((122, 142, 122), (86, 106, 88), (48, 62, 50))
SPINE_COLS = [
    layers.ramp3((238, 118, 100), (196, 70, 58), (104, 32, 28)),
    layers.ramp3((250, 228, 122), (222, 188, 74), (118, 92, 32)),
    layers.ramp3((142, 214, 236), (88, 164, 194), (38, 82, 106)),
    layers.ramp3((142, 204, 112), (92, 158, 76), (44, 86, 38)),
    layers.ramp3((200, 152, 224), (156, 106, 184), (76, 46, 96)),
    layers.ramp3((242, 168, 82), (206, 120, 48), (112, 62, 24)),
    layers.ramp3((186, 184, 178), (138, 136, 130), (68, 66, 64)),
]
SEAM = (34, 30, 32)
STICK_A = (235, 210, 80)
STICK_B = (90, 200, 220)
TAPE = (196, 196, 190)
TAPE_RIB = (70, 52, 34)


def canvas(wu, hu):
    return layers.KCanvas(int(round(wu)), int(round(hu)), P)


def render_prop(c, sil, parts, rng, rim_col=WARM_RIM):
    layers.silhouette(c, sil, parts[0][1][1])
    layers.volume(c, parts, rng)
    layers.rim(c, sil, rim_col)
    layers.material(c, parts, rng)
    return layers.outline(c, sil)


def _cassette(pid):
    path = os.path.join(CASS_DIR, "cassette_%s.png" % pid)
    if not os.path.exists(path):
        return None
    return Image.open(path).convert("RGBA")


def console_frame(state, sub):
    rng = random.Random(4000 + sub * 7)
    c = canvas(108, 96)
    sh = 0
    if state == "loading":
        sh = 1 if sub % 2 else -1
    crate = c.mask()
    c.rect(crate, 9, 51, 99, 96)
    body = c.mask()
    c.rect(body, 12 + sh, 12, 96 + sh, 51)
    slot = c.mask()
    c.rect(slot, 33, 38, 75, 46)
    eject = c.mask()
    c.rect(eject, 84, 20, 93, 29)
    parts = [(crate, CRATE), (body, BODY), (slot, SLOT), (eject, EJECT)]
    sil = union(crate, body, slot, eject)
    img = render_prop(c, sil, parts, rng)

    if state == "loading":
        glow_col = (150, 230, 180) if sub % 2 == 0 else (90, 170, 130)
        gl = c.mask()
        c.rect(gl, 33, 39, 75, 43)
        paint(img, inter(gl, slot), glow_col)
    else:
        mouth = c.mask()
        c.rect(mouth, 33, 39, 75, 41)
        paint(img, inter(mouth, slot), (60, 60, 64))

    diod = c.mask()
    c.blob(diod, 21, 21, 4.5, 4.5, 5, 0.2, 8)
    paint(img, inter(diod, body), (16, 16, 16))

    st_a = c.mask()
    c.rect(st_a, 36, 16, 50, 22)
    paint(img, inter(st_a, body), STICK_A)
    st_b = c.mask()
    c.rect(st_b, 52, 16, 62, 21)
    paint(img, inter(st_b, body), STICK_B)

    tape = c.mask()
    c.rect(tape, 78, 12, 82, 51)
    paint(img, inter(tape, body), TAPE)

    smudge = c.mask()
    c.blob(smudge, 88, 32, 5, 2.5, 7, 0.5, 8)
    paint(img, inter(smudge, body), (52, 46, 40))

    cord = c.mask()
    c.line(cord, [(92, 14), (102, 20), (100, 34), (107, 44), (103, 58)], 1)
    c.line(cord, [(94, 12), (106, 16), (108, 30)], 1)
    paint(img, cord, (40, 40, 44))

    slat = c.mask()
    for x in range(15, 96, 12):
        c.line(slat, [(x, 53), (x, 94)], 1)
    paint(img, inter(slat, crate), WOOD[2])

    if state == "chew":
        ln = 6 + sub * 7
        rib = c.mask()
        c.line(rib, [(36, 42), (38 + (sub % 2) * 3, 46 + ln), (34, 52 + ln)], 3)
        paint(img, inter(rib, union(body, crate)), TAPE_RIB)
        if sub >= 3:
            c.blob(rib, 38, 52 + ln, 4, 3, rng, 0.6, 8)
            paint(img, inter(rib, crate), TAPE_RIB)
    return img


def crate_sprite():
    rng = random.Random(4200)
    c = canvas(96, 84)
    box = c.mask()
    c.rect(box, 6, 30, 70, 84)
    parts = [(box, WOOD)]
    crate = render_prop(c, box, parts, rng)

    img = new_img(c.w, c.h)
    shelf = c.mask()
    c.rect(shelf, 13, 18, 63, 32)
    paint(img, dilate4(shelf), (24, 21, 22))
    paint(img, shelf, SEAM)
    for i, ramp in enumerate(SPINE_COLS):
        x = 14 + i * 7
        spine = c.mask()
        c.rect(spine, x, 18, x + 6, 32)
        paint(img, spine, ramp[1])
        edge = c.mask()
        c.rect(edge, x + 5, 18, x + 6, 32)
        paint(img, edge, ramp[2])
        label = c.mask()
        c.rect(label, x + 1, 20, x + 5, 22)
        paint(img, label, ramp[0])
        under = c.mask()
        c.rect(under, x + 1, 22, x + 5, 23)
        paint(img, under, ramp[2])
        bar = c.mask()
        c.rect(bar, x, 18, x + 6, 19)
        paint(img, bar, ramp[2])
    img.alpha_composite(crate)

    for pid, wx, wy in (("hobo", 20, 22), ("squid", 40, 28)):
        cs = _cassette(pid)
        if cs is not None:
            sc = 0.4
            w = int(64 * sc * P)
            h = int(42 * sc * P)
            small = cs.resize((w, h), Image.NEAREST)
            img.alpha_composite(small, (int(wx * P), int(wy * P)))

    slat = c.mask()
    for x in range(11, 68, 11):
        c.line(slat, [(x, 32), (x, 82)], 1)
    paint(img, inter(slat, box), WOOD[2])
    return img


def lamp():
    rng = random.Random(4300)
    c = canvas(54, 86)
    wire = c.mask()
    c.line(wire, [(27, 0), (27, 22), (26, 45), (27, 67)], 1)
    socket = c.mask()
    c.rect(socket, 21, 67, 33, 75)
    bulb = c.mask()
    c.blob(bulb, 27, 80, 7, 8, 8, 0.3, 10)
    parts = [(wire, WIRE), (socket, SOCKET), (bulb, BULB)]
    sil = union(wire, socket, bulb)
    img = render_prop(c, sil, parts, rng)
    core = c.mask()
    c.blob(core, 27, 80, 3.5, 3.5, 9, 0.2, 8)
    paint(img, inter(core, bulb), (255, 250, 225))
    return img


def lamp_glow():
    s = int(100 * P)
    yy, xx = np.mgrid[0:s, 0:s]
    d = np.sqrt((xx - s / 2.0) ** 2 + (yy - s / 2.0) ** 2) / (s / 2.0)
    a = np.clip(1.0 - d, 0.0, 1.0) ** 1.6
    out = np.zeros((s, s, 4), np.uint8)
    out[..., 0] = 255
    out[..., 1] = 200
    out[..., 2] = 120
    out[..., 3] = (a * 255.0).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def remote():
    rng = random.Random(4400)
    c = canvas(45, 21)
    body = c.mask()
    c.rect(body, 3, 4, 42, 19)
    img = render_prop(c, body, [(body, BODY)], rng)
    for y in range(6, 17, 4):
        for x in range(6, 38, 5):
            btn = c.mask()
            c.rect(btn, x, y, x + 4, y + 3)
            paint(img, inter(btn, body), (60, 60, 62))
    stuck = c.mask()
    c.rect(stuck, 30, 6, 34, 9)
    paint(img, inter(stuck, body), (170, 60, 50))
    dot = c.mask()
    c.rect(dot, 38, 6, 40, 8)
    paint(img, inter(dot, body), (220, 40, 40))
    return img


def jar():
    rng = random.Random(4500)
    c = canvas(24, 33)
    lid = c.mask()
    c.rect(lid, 5, 3, 19, 9)
    glass = c.mask()
    c.rect(glass, 6, 9, 18, 30)
    liquid = c.mask()
    c.rect(liquid, 6, 20, 18, 30)
    parts = [(lid, CRATE), (glass, SOCKET), (liquid, layers.ramp3((140, 170, 90), (96, 128, 60), (52, 74, 34)))]
    sil = union(lid, glass)
    img = render_prop(c, sil, parts, rng)
    blb = c.mask()
    c.blob(blb, 12, 25, 3, 3, 11, 0.4, 8)
    paint(img, inter(blb, liquid), (50, 40, 26))
    return img


def slipper():
    rng = random.Random(4600)
    c = canvas(39, 18)
    sole = c.mask()
    c.rect(sole, 2, 12, 38, 18)
    upper = c.mask()
    c.rect(upper, 6, 6, 33, 12)
    parts = [(sole, BODY), (upper, layers.ramp3((200, 120, 100), (150, 78, 62), (84, 40, 32)))]
    sil = union(sole, upper)
    img = render_prop(c, sil, parts, rng)
    stain = c.mask()
    c.blob(stain, 15, 13, 4, 3, 12, 0.5, 8)
    paint(img, inter(stain, upper), (70, 48, 26))
    return img


def fly(x, y, wing, rng):
    c = canvas(24, 20)
    wl = c.mask()
    c.blob(wl, x - 2.4, y - 1 - wing, 2.6, 1.1, rng.randrange(1000), 0.4, 8)
    wr = c.mask()
    c.blob(wr, x + 2.4, y - 1 - wing, 2.6, 1.1, rng.randrange(1000), 0.4, 8)
    body = c.mask()
    c.blob(body, x, y, 2.2, 1.3, rng.randrange(1000), 0.4, 8)
    img = new_img(c.w, c.h)
    paint(img, union(wl, wr), (205, 210, 222))
    paint(img, body, (34, 34, 38))
    for dx in (0.7, 1.5):
        eye = c.mask()
        c.blob(eye, x + dx, y - 0.5, 0.6, 0.6, rng.randrange(1000), 0.2, 6)
        paint(img, eye, (220, 40, 40))
    return img


def flies_frame(sub):
    rng = random.Random(4700 + sub)
    c = canvas(24, 20)
    img = new_img(c.w, c.h)
    for i, (x, y) in enumerate(((6, 6), (16, 10), (11, 15))):
        wing = [0, 1, 2, 1][sub % 4]
        f = fly(x, y, wing + (i % 2), rng)
        img.alpha_composite(f)
    return img


def junk():
    rng = random.Random(4800)
    c = canvas(96, 44)
    tire = c.mask()
    c.blob(tire, 24, 28, 17, 13, 13, 0.5, 12)
    hole = c.mask()
    c.blob(hole, 24, 28, 8, 5, 14, 0.4, 8)
    ring = minus(tire, hole)
    bag1 = c.mask()
    c.blob(bag1, 52, 32, 11, 9, 15, 0.6, 10)
    bag2 = c.mask()
    c.blob(bag2, 66, 30, 8, 7, 16, 0.6, 10)
    box1 = c.mask()
    c.rect(box1, 78, 18, 94, 42)
    box2 = c.mask()
    c.rect(box2, 86, 14, 96, 20)
    parts = [(ring, TIRE), (bag1, BAG), (bag2, BAG2), (box1, WOOD), (box2, WOOD2)]
    sil = union(ring, bag1, bag2, box1, box2)
    img = render_prop(c, sil, parts, rng)
    for a in range(8):
        x = 24 + np.cos(a / 8.0 * 6.283) * 12
        y = 28 + np.sin(a / 8.0 * 6.283) * 9
        m = c.mask()
        c.rect(m, x, y, x + 1.2, y + 2)
        paint(img, inter(m, ring), TIRE[2])
    return img


def mattress():
    rng = random.Random(4900)
    c = canvas(64, 16)
    body = c.mask()
    c.rect(body, 2, 4, 62, 15)
    img = render_prop(c, body, [(body, MATTRESS)], rng)
    for y in (7, 10):
        m = c.mask()
        c.line(m, [(4, y), (60, y)], 1)
        paint(img, inter(m, body), MATTRESS[2])
    stain = c.mask()
    c.blob(stain, 30, 9, 8, 3, 17, 0.6, 8)
    paint(img, inter(stain, body), (82, 62, 42))
    return img


def tape_ribbon():
    rng = random.Random(5000)
    c = canvas(50, 14)
    rib = c.mask()
    c.line(rib, [(4, 7), (18, 5), (30, 8), (42, 5), (48, 9)], 2)
    img = new_img(c.w, c.h)
    paint(img, dilate4(rib), (30, 24, 18))
    paint(img, rib, TAPE_RIB)
    for x in (10, 26, 40):
        m = c.mask()
        c.rect(m, x, 5, x + 1.5, 9)
        paint(img, inter(m, rib), (92, 72, 48))
    return img


def sheet(frames):
    cols = len(frames)
    fw, fh = frames[0].size
    out = Image.new("RGBA", (cols * fw, fh), (0, 0, 0, 0))
    for i, fr in enumerate(frames):
        out.alpha_composite(fr, (i * fw, 0))
    return out


def make_console_sheet():
    rows = []
    rows.append([console_frame("idle", 0)])
    rows.append([console_frame("loading", i) for i in range(4)])
    rows.append([console_frame("chew", i) for i in range(6)])
    cols = 6
    c0 = console_frame("idle", 0)
    fw = c0.width
    fh = c0.height
    out = Image.new("RGBA", (cols * fw, 3 * fh), (0, 0, 0, 0))
    for ri, row in enumerate(rows):
        for ci in range(len(row)):
            out.alpha_composite(row[ci], (ci * fw, ri * fh))
    return out


def contact_sheet(items):
    cols = max(len(r) for r in items)
    fw = max(f.size[0] for r in items for f in r)
    fh = max(f.size[1] for r in items for f in r)
    out = Image.new("RGBA", (cols * fw, len(items) * fh), (28, 26, 30, 255))
    for ri, row in enumerate(items):
        for ci, f in enumerate(row):
            out.alpha_composite(f, (ci * fw, ri * fh))
    return out.resize((out.width * 4, out.height * 4), Image.NEAREST)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(PREV_DIR, exist_ok=True)
    console_sheet = make_console_sheet()
    console_sheet.save(os.path.join(OUT_DIR, "console.png"))
    crate = crate_sprite()
    crate.save(os.path.join(OUT_DIR, "crate.png"))
    lp = lamp()
    lp.save(os.path.join(OUT_DIR, "lamp.png"))
    lamp_glow().save(os.path.join(OUT_DIR, "lamp_glow.png"))
    remote().save(os.path.join(OUT_DIR, "remote.png"))
    jar().save(os.path.join(OUT_DIR, "jar.png"))
    slipper().save(os.path.join(OUT_DIR, "slipper.png"))
    flies_sheet = sheet([flies_frame(i) for i in range(4)])
    flies_sheet.save(os.path.join(OUT_DIR, "flies.png"))
    junk().save(os.path.join(OUT_DIR, "junk.png"))
    mattress().save(os.path.join(OUT_DIR, "mattress.png"))
    tape_ribbon().save(os.path.join(OUT_DIR, "tape.png"))

    rows = []
    rows.append([console_frame("idle", 0), console_frame("loading", 1), console_frame("chew", 4)])
    rows.append([crate, junk()])
    rows.append([lp, lamp_glow().resize((lp.width, lp.height))])
    rows.append([remote(), jar(), slipper(), mattress(), tape_ribbon()])
    rows.append([flies_frame(i) for i in range(4)])
    contact_sheet(rows).convert("RGB").save(os.path.join(PREV_DIR, "props_contact.png"))

    print("console", console_sheet.size)
    print("crate", crate.size)
    print("lamp", lp.size)
    print("flies", flies_sheet.size)
    print("junk", junk().size)
    print("mattress", mattress().size)
    print("tape", tape_ribbon().size)


if __name__ == "__main__":
    main()
