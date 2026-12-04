import json
import math
import os
import random

from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
OUT = os.path.join(ROOT, "assets", "hd", "props3d")
SPRITES = os.path.join(ROOT, "assets", "hd", "props")
STANDING = os.path.join(ROOT, "assets", "hd", "props_tilt")
META = os.path.join(ROOT, "assets", "hd", "props.json")
PX = 2.0
VARIANTS = 3
ATLAS_W = 512

INK = (16, 10, 14, 255)
RUST = [(150, 74, 30, 255), (196, 108, 38, 255), (104, 50, 26, 255)]
GRIME = [(58, 40, 30, 255), (40, 30, 34, 255), (84, 62, 34, 255)]
BLOOD = [(120, 16, 24, 255), (170, 30, 34, 255)]
SLIME = [(86, 130, 46, 255), (128, 170, 60, 255)]
METAL = [(122, 126, 132, 255), (150, 154, 150, 255), (96, 98, 112, 255)]
WOOD = [(150, 110, 62, 255), (122, 84, 50, 255), (176, 140, 88, 255)]
RUBBER = [(44, 40, 48, 255), (58, 54, 62, 255), (36, 34, 40, 255)]
BONE = (214, 204, 176, 255)
GLASS = (46, 66, 82, 255)
SHINE = (150, 190, 200, 255)


def shade(color, k):
    return (min(int(color[0] * k), 255), min(int(color[1] * k), 255), min(int(color[2] * k), 255), color[3])


class Face:
    def __init__(self, w, h, base, rng, rust=0.35, grime=0.35, border=True):
        self.w = max(int(round(w * PX)), 4)
        self.h = max(int(round(h * PX)), 4)
        self.rng = rng
        self.img = Image.new("RGBA", (self.w, self.h), base)
        self.d = ImageDraw.Draw(self.img)
        self.base = base
        self.border = border
        self.dither(0, int(self.h * 0.62), self.w, self.h, shade(base, 0.74))
        self.dither(0, 0, self.w, max(int(self.h * 0.16), 2), shade(base, 1.18))
        self.blots(RUST, rust)
        self.blots(GRIME, grime)

    def dither(self, x0, y0, x1, y1, color):
        for y in range(y0, y1):
            for x in range(x0, x1):
                if (x + y) % 2 == 0:
                    self.img.putpixel((x, y), color)

    def blots(self, palette, amount):
        count = int(self.w * self.h / 150.0 * amount * 2.2)
        for _ in range(count):
            x = self.rng.randrange(self.w)
            y = int(self.h * self.rng.random() ** 0.6)
            color = self.rng.choice(palette)
            rx, ry = self.rng.randint(1, 3), self.rng.randint(1, 3)
            self.d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=color)
            if self.rng.random() < 0.3:
                self.d.line([(x, y), (x, y + self.rng.randint(3, 8))], fill=color)

    def area(self, x0, y0, x1, y1):
        left, top = x0 * self.w, y0 * self.h
        return [left, top, max(x1 * self.w - 1, left + 1), max(y1 * self.h - 1, top + 1)]

    def rect(self, x0, y0, x1, y1, fill, outline=INK):
        self.d.rectangle(self.area(x0, y0, x1, y1), fill=fill, outline=outline)

    def oval(self, x0, y0, x1, y1, fill, outline=INK):
        self.d.ellipse(self.area(x0, y0, x1, y1), fill=fill, outline=outline)

    def line(self, points, color=INK, width=1):
        self.d.line([(x * (self.w - 1), y * (self.h - 1)) for x, y in points], fill=color, width=width)

    def poly(self, points, fill, outline=INK):
        self.d.polygon([(x * (self.w - 1), y * (self.h - 1)) for x, y in points], fill=fill, outline=outline)

    def ribs(self, count, vertical=True):
        for i in range(1, count):
            t = i / count
            if vertical:
                self.line([(t, 0.04), (t, 0.96)], shade(self.base, 0.55))
                self.line([(t + 1.5 / self.w, 0.04), (t + 1.5 / self.w, 0.96)], shade(self.base, 1.25))
            else:
                self.line([(0.03, t), (0.97, t)], shade(self.base, 0.55))
                self.line([(0.03, t + 1.5 / self.h), (0.97, t + 1.5 / self.h)], shade(self.base, 1.25))

    def eyes(self, x, y, size):
        self.oval(x, y, x + size, y + size * self.w / self.h, BONE)
        self.oval(x + size * 1.15, y + size * 0.15, x + size * 1.8, y + size * 0.15 + size * 0.65 * self.w / self.h, BONE)
        self.oval(x + size * 0.45, y + size * 0.4, x + size * 0.65, y + size * 0.4 + size * 0.2 * self.w / self.h, INK)
        self.oval(x + size * 1.35, y + size * 0.4, x + size * 1.5, y + size * 0.4 + size * 0.15 * self.w / self.h, INK)

    def done(self):
        if self.border:
            self.d.rectangle([0, 0, self.w - 1, self.h - 1], outline=INK)
        return self.img


class Model:
    def __init__(self, width):
        self.width = width
        self.faces = []
        self.parts = []
        self.fires = []
        self.glow = None

    def face(self, image):
        self.faces.append(image)
        return len(self.faces) - 1

    def box(self, at, size, front, side=None, top=None, back=None, taper=(1.0, 1.0), yaw=0.0, tilt=0.0):
        side = front if side is None else side
        top = side if top is None else top
        back = front if back is None else back
        self.parts.append({"shape": "box", "at": list(at), "size": list(size), "taper": list(taper), "yaw": yaw, "tilt": tilt,
                           "faces": {"front": front, "back": back, "side": side, "top": top}})

    def cyl(self, at, radius, height, side, top, top_radius=None, axis="y", yaw=0.0):
        self.parts.append({"shape": "cyl", "at": list(at), "radius": radius, "top_radius": radius if top_radius is None else top_radius,
                           "height": height, "axis": axis, "yaw": yaw, "faces": {"side": side, "top": top}})

    def panel(self, at, size, face, yaw=0.0):
        self.parts.append({"shape": "panel", "at": list(at), "size": list(size), "yaw": yaw, "faces": {"front": face}})

    def save(self, name):
        x, y, row, rects = 0, 0, 0, []
        for image in self.faces:
            if x + image.width > ATLAS_W:
                x, y, row = 0, y + row + 1, 0
            rects.append((x, y, image.width, image.height))
            x += image.width + 1
            row = max(row, image.height)
        atlas = Image.new("RGBA", (ATLAS_W, y + row), (0, 0, 0, 0))
        for image, rect in zip(self.faces, rects):
            atlas.paste(image, rect[:2])
        atlas.save(os.path.join(OUT, name + ".png"))
        for part in self.parts:
            part["faces"] = {key: list(rects[index]) for key, index in part["faces"].items()}
        entry = {"width": self.width, "parts": self.parts}
        if self.fires:
            entry["fires"] = [list(fire) for fire in self.fires]
        if self.glow:
            entry["glow"] = [self.glow[0], self.glow[1], self.glow[2], list(self.glow[3][:3])]
        return entry


def plain(m, w, h, color, rng, **kw):
    return m.face(Face(w, h, color, rng, **kw).done())


def wheel(m, rng, at, radius, depth=7.0):
    side = Face(radius * 6.28, depth, RUBBER[0], rng, rust=0.05)
    side.ribs(14)
    cap = Face(radius * 2, radius * 2, RUBBER[1], rng, rust=0.05, border=False)
    cap.oval(0.0, 0.0, 1.0, 1.0, RUBBER[0])
    cap.oval(0.24, 0.24, 0.76, 0.76, METAL[0])
    cap.oval(0.42, 0.42, 0.58, 0.58, INK)
    m.cyl(at, radius, depth, m.face(side.done()), m.face(cap.done()), axis="z")


def car_wreck(rng, v):
    paint = [(146, 62, 40, 255), (64, 108, 112, 255), (170, 132, 52, 255)][v]
    m = Model(112.0)
    side = Face(112, 22, paint, rng, rust=0.7)
    side.rect(0.0, 0.7, 1.0, 1.0, shade(paint, 0.55))
    for x in (0.34, 0.52, 0.7):
        side.line([(x, 0.0), (x, 0.72)])
    side.rect(0.57, 0.2, 0.62, 0.3, METAL[1])
    for cx in (0.19, 0.81):
        side.oval(cx - 0.13, 0.35, cx + 0.13, 1.7, INK)
    side.line([(0.1, 0.2), (0.3, 0.45), (0.24, 0.62)], BLOOD[0], 2)
    front = Face(52, 22, paint, rng, rust=0.6)
    front.rect(0.28, 0.3, 0.72, 0.68, INK)
    for x in (0.36, 0.45, 0.55, 0.64):
        front.line([(x, 0.34), (x, 0.64)], METAL[2])
    front.oval(0.04, 0.24, 0.22, 0.6, (238, 214, 120, 255))
    front.oval(0.78, 0.3, 0.94, 0.58, INK)
    front.rect(0.0, 0.78, 1.0, 0.94, METAL[0])
    top = Face(112, 52, shade(paint, 1.12), rng, rust=0.8)
    top.line([(0.28, 0.02), (0.28, 0.98)])
    top.line([(0.76, 0.02), (0.76, 0.98)])
    top.oval(0.82, 0.3, 0.94, 0.62, INK)
    top.line([(0.05, 0.4), (0.22, 0.55), (0.2, 0.8)], BLOOD[1], 3)
    m.box((0, 7, 0), (112, 20, 50), m.face(side.done()), m.face(front.done()), m.face(top.done()))
    window = Face(58, 20, paint, rng, rust=0.35)
    window.poly([(0.08, 0.95), (0.18, 0.16), (0.47, 0.16), (0.47, 0.95)], GLASS)
    window.poly([(0.53, 0.95), (0.53, 0.16), (0.82, 0.16), (0.93, 0.95)], GLASS)
    window.line([(0.2, 0.8), (0.34, 0.3)], SHINE, 2)
    window.line([(0.55, 0.3), (0.78, 0.9), (0.6, 0.62), (0.85, 0.45)], BONE)
    window.eyes(0.6, 0.35, 0.09)
    glass = Face(46, 20, paint, rng, rust=0.3)
    glass.rect(0.08, 0.14, 0.92, 0.92, GLASS)
    glass.line([(0.2, 0.8), (0.42, 0.2)], SHINE, 2)
    glass.line([(0.62, 0.15), (0.55, 0.5), (0.75, 0.62), (0.68, 0.92)], BONE)
    roof = Face(46, 40, shade(paint, 1.05), rng, rust=0.9)
    roof.rect(0.18, 0.2, 0.62, 0.7, shade(paint, 0.7))
    m.box((6, 27, 0), (60, 20, 48), m.face(window.done()), m.face(glass.done()), m.face(roof.done()), taper=(0.76, 0.86))
    wheel(m, rng, (-35, 11, 24), 11)
    wheel(m, rng, (35, 11, 24), 11)
    wheel(m, rng, (-35, 11, -24), 11)
    brick = Face(14, 7, (150, 66, 48, 255), rng)
    brick.line([(0.5, 0.0), (0.5, 1.0)])
    face = m.face(brick.done())
    m.box((35, 0, -22), (14, 7, 9), face)
    return m


def container(rng, v):
    paint = [(44, 92, 138, 255), (128, 58, 44, 255), (74, 104, 72, 255)][v]
    m = Model(108.0)
    side = Face(108, 62, paint, rng, rust=0.55)
    side.ribs(13)
    side.rect(0.34, 0.26, 0.66, 0.5, shade(paint, 1.3))
    for y in (0.32, 0.38, 0.44):
        side.line([(0.38, y), (0.62, y)], INK)
    side.line([(0.16, 0.3), (0.2, 0.62), (0.13, 0.55), (0.24, 0.5)], BLOOD[1], 2)
    doors = Face(52, 62, shade(paint, 0.9), rng, rust=0.6)
    doors.rect(0.05, 0.05, 0.49, 0.95, shade(paint, 0.95))
    doors.rect(0.51, 0.05, 0.95, 0.95, INK)
    doors.poly([(0.55, 0.92), (0.62, 0.55), (0.72, 0.6), (0.8, 0.92)], (110, 74, 66, 255))
    doors.eyes(0.62, 0.3, 0.11)
    for x in (0.18, 0.36):
        doors.line([(x, 0.08), (x, 0.92)], METAL[1], 2)
        doors.rect(x - 0.05, 0.5, x + 0.05, 0.54, METAL[0])
    top = Face(108, 52, shade(paint, 0.82), rng, rust=1.0)
    top.ribs(13)
    back = Face(52, 62, paint, rng, rust=0.7)
    back.ribs(6)
    m.box((0, 0, 0), (108, 62, 52), m.face(side.done()), m.face(doors.done()), m.face(top.done()))
    post = plain(m, 6, 64, shade(paint, 0.6), rng)
    for x in (-54, 54):
        for z in (-26, 26):
            m.box((x, 0, z), (5, 65, 5), post)
    return m


def crate(rng, v):
    wood = [WOOD[0], WOOD[1], (128, 118, 84, 255)][v]
    m = Model(20.0)
    side = Face(20, 17, wood, rng, rust=0.1)
    side.ribs(4, vertical=False)
    side.rect(0.0, 0.0, 0.14, 1.0, shade(wood, 0.8))
    side.rect(0.86, 0.0, 1.0, 1.0, shade(wood, 0.8))
    side.line([(0.14, 0.9), (0.86, 0.1)], INK, 3)
    side.line([(0.14, 0.9), (0.86, 0.1)], shade(wood, 0.85), 1)
    if v == 2:
        side.eyes(0.32, 0.3, 0.2)
    top = Face(20, 18, shade(wood, 1.15), rng, rust=0.1)
    top.ribs(4)
    top.poly([(0.55, 0.2), (0.85, 0.35), (0.7, 0.62), (0.5, 0.45)], INK)
    face = m.face(side.done())
    m.box((0, 0, 0), (20, 17, 18), face, face, m.face(top.done()))
    return m


def fridge(rng, v):
    paint = [(188, 192, 180, 255), (166, 178, 190, 255), (196, 180, 140, 255)][v]
    m = Model(20.0)
    front = Face(20, 36, paint, rng, rust=0.5)
    front.rect(0.08, 0.05, 0.92, 0.95, INK)
    front.rect(0.14, 0.3, 0.86, 0.34, METAL[1])
    front.rect(0.14, 0.62, 0.86, 0.66, METAL[1])
    front.oval(0.2, 0.42, 0.62, 0.62, (120, 70, 70, 255))
    front.eyes(0.28, 0.44, 0.14)
    front.rect(0.55, 0.16, 0.8, 0.3, SLIME[0])
    front.line([(0.3, 0.66), (0.34, 0.9)], BLOOD[1], 2)
    side = Face(18, 36, shade(paint, 0.9), rng, rust=0.55)
    side.line([(0.05, 0.32), (0.95, 0.32)])
    top = plain(m, 20, 18, shade(paint, 1.1), rng, rust=0.8)
    m.box((0, 0, 0), (20, 36, 18), m.face(front.done()), m.face(side.done()), top)
    door = Face(18, 35, paint, rng, rust=0.4)
    door.line([(0.8, 0.12), (0.8, 0.44)], METAL[2], 3)
    door.rect(0.2, 0.2, 0.5, 0.34, BONE)
    door.line([(0.25, 0.24), (0.45, 0.24)], INK)
    face = m.face(door.done())
    m.box((14.2, 0.5, 17), (18, 35, 3), face, plain(m, 3, 35, shade(paint, 0.7), rng), face, yaw=-62.0)
    return m


def tv_wreck(rng, v):
    case = [(120, 88, 60, 255), (150, 150, 140, 255), (84, 76, 90, 255)][v]
    m = Model(26.0)
    front = Face(26, 21, case, rng, rust=0.3)
    front.rect(0.07, 0.1, 0.72, 0.9, (28, 40, 52, 255))
    front.line([(0.38, 0.45), (0.12, 0.14)], BONE)
    front.line([(0.38, 0.45), (0.7, 0.2)], BONE)
    front.line([(0.38, 0.45), (0.52, 0.88)], BONE)
    front.oval(0.3, 0.36, 0.48, 0.58, INK)
    if v != 1:
        front.eyes(0.16, 0.55, 0.12)
    for y in (0.2, 0.42):
        front.oval(0.79, y, 0.92, y + 0.15, METAL[1])
    for y in (0.68, 0.76, 0.84):
        front.line([(0.78, y), (0.93, y)])
    side = Face(20, 21, shade(case, 0.85), rng, rust=0.3)
    side.ribs(6, vertical=False)
    top = plain(m, 26, 20, shade(case, 1.15), rng, rust=0.5)
    m.box((0, 0, 0), (26, 21, 20), m.face(front.done()), m.face(side.done()), top)
    antenna = Face(20, 12, (0, 0, 0, 0), rng, rust=0.0, grime=0.0, border=False)
    antenna.img = Image.new("RGBA", antenna.img.size, (0, 0, 0, 0))
    antenna.d = ImageDraw.Draw(antenna.img)
    antenna.line([(0.5, 1.0), (0.08, 0.05)], METAL[1], 2)
    antenna.line([(0.5, 1.0), (0.96, 0.25)], METAL[1], 2)
    m.panel((0, 21, -3), (20, 12), m.face(antenna.done()))
    return m


def dumpster(rng, v):
    paint = [(70, 116, 70, 255), (58, 92, 128, 255), (148, 104, 44, 255)][v]
    m = Model(44.0)
    side = Face(44, 24, paint, rng, rust=0.6)
    side.ribs(4)
    side.eyes(0.33, 0.3, 0.12)
    side.poly([(0.28, 0.72), (0.72, 0.68), (0.66, 0.9), (0.36, 0.92)], INK)
    for x in (0.36, 0.46, 0.56, 0.64):
        side.poly([(x, 0.7), (x + 0.04, 0.7), (x + 0.02, 0.8)], BONE)
    end = Face(28, 24, shade(paint, 0.86), rng, rust=0.7)
    end.rect(0.2, 0.28, 0.8, 0.44, shade(paint, 0.6))
    trash = Face(44, 28, GRIME[0], rng, rust=0.4)
    for _ in range(22):
        x, y = rng.random() * 0.82, rng.random() * 0.74
        trash.oval(x, y, x + 0.18, y + 0.26, rng.choice([BONE, SLIME[0], (92, 92, 104, 255), BLOOD[0], WOOD[2]]))
    m.box((0, 4, 0), (38, 24, 24), m.face(side.done()), m.face(end.done()), m.face(trash.done()), taper=(1.16, 1.16))
    lid = Face(46, 14, shade(paint, 0.75), rng, rust=0.8)
    lid.ribs(5)
    face = m.face(lid.done())
    m.box((0, 28, -17), (45, 2.5, 13), face, face, face, tilt=-38.0)
    for x in (-15, 15):
        for z in (-9, 9):
            wheel(m, rng, (x, 3, z), 3, 3)
    return m


def barrel(m, rng, at, color, radius=7.5, height=18.0, face_eyes=False, open_top=True):
    side = Face(radius * 6.28, height, color, rng, rust=0.7)
    for y in (0.08, 0.5, 0.9):
        side.rect(0.0, y - 0.035, 1.0, y + 0.035, shade(color, 0.6))
    side.ribs(8)
    if face_eyes:
        side.eyes(0.18, 0.2, 0.07)
    cap = Face(radius * 2, radius * 2, shade(color, 1.1), rng, rust=0.4, border=False)
    cap.oval(0.0, 0.0, 1.0, 1.0, shade(color, 0.9))
    if open_top:
        cap.oval(0.14, 0.14, 0.86, 0.86, INK)
        cap.oval(0.3, 0.34, 0.72, 0.7, SLIME[0])
    else:
        cap.oval(0.14, 0.14, 0.86, 0.86, shade(color, 1.15))
        cap.oval(0.6, 0.3, 0.76, 0.46, INK)
    m.cyl(at, radius, height, m.face(side.done()), m.face(cap.done()))


def barrel_fire(rng, v):
    color = [(124, 70, 40, 255), (88, 82, 92, 255), (104, 62, 36, 255)][v]
    m = Model(16.0)
    barrel(m, rng, (0, 0, 0), color, 8.0, 19.0)
    m.fires = [(0, 19, 0, 13.0)]
    return m


def drum_stack(rng, v):
    colors = [[(168, 170, 150, 255), (190, 160, 110, 255)], [(70, 110, 140, 255), (150, 70, 50, 255)], [(150, 132, 50, 255), (92, 112, 80, 255)]][v]
    m = Model(30.0)
    barrel(m, rng, (-8, 0, 1), colors[0], 7.5, 20.0, True, False)
    barrel(m, rng, (8, 0, -2), colors[1], 7.5, 19.0, False, True)
    barrel(m, rng, (0, 20, -1), colors[v % 2], 6.5, 15.0, False, False)
    return m


def bucket(rng, v):
    color = [METAL[1], (150, 66, 54, 255), (78, 110, 120, 255)][v]
    m = Model(14.0)
    side = Face(36, 12, color, rng, rust=0.6)
    side.ribs(6)
    cap = Face(14, 14, color, rng, border=False)
    cap.oval(0.0, 0.0, 1.0, 1.0, shade(color, 0.8))
    cap.oval(0.12, 0.12, 0.88, 0.88, GRIME[0])
    cap.oval(0.26, 0.3, 0.7, 0.74, [SLIME[0], BLOOD[0], GRIME[2]][v])
    m.cyl((0, 0, 0), 5.0, 12.0, m.face(side.done()), m.face(cap.done()), top_radius=7.0)
    handle = Face(15, 9, (0, 0, 0, 0), rng, rust=0.0, grime=0.0, border=False)
    handle.img = Image.new("RGBA", handle.img.size, (0, 0, 0, 0))
    handle.d = ImageDraw.Draw(handle.img)
    handle.d.arc([1, 1, handle.w - 2, handle.h * 2 - 3], 180, 360, fill=METAL[0], width=2)
    m.panel((0, 12, 0), (15, 9), m.face(handle.done()))
    return m


def tires(rng, v):
    m = Model(24.0)
    lean = [0.0, 2.5, -2.0][v]
    count = [3, 4, 2][v]
    for i in range(count):
        side = Face(70, 6, RUBBER[i % 3], rng, rust=0.1)
        side.ribs(22)
        side.line([(0.0, 0.5), (1.0, 0.5)], INK, 2)
        cap = Face(23, 23, RUBBER[1], rng, rust=0.08, border=False)
        cap.oval(0.0, 0.0, 1.0, 1.0, RUBBER[1])
        cap.oval(0.14, 0.14, 0.86, 0.86, RUBBER[0], RUBBER[2])
        cap.oval(0.3, 0.3, 0.7, 0.7, INK)
        if i == count - 1:
            cap.oval(0.38, 0.42, 0.6, 0.62, [SLIME[0], METAL[2], BLOOD[0]][v])
        offset = lean * i + rng.uniform(-1.2, 1.2)
        m.cyl((offset, i * 6.2, rng.uniform(-1.2, 1.2)), 11.5, 6.0, m.face(side.done()), m.face(cap.done()))
    return m


def traffic_cone(rng, v):
    color = [(222, 112, 36, 255), (200, 60, 44, 255), (216, 170, 40, 255)][v]
    m = Model(13.0)
    base = plain(m, 13, 3, RUBBER[1], rng)
    m.box((0, 0, 0), (13, 2.5, 13), base, base, plain(m, 13, 13, shade(color, 0.7), rng))
    side = Face(26, 20, color, rng, rust=0.15)
    side.rect(0.0, 0.34, 1.0, 0.52, BONE, None)
    side.rect(0.0, 0.68, 1.0, 0.78, BONE, None)
    side.ribs(4)
    m.cyl((0, 2.5, 0), 4.8, 19.0, m.face(side.done()), plain(m, 3, 3, INK, rng), top_radius=1.2)
    return m


def sofa(rng, v):
    cloth = [(150, 90, 66, 255), (96, 102, 74, 255), (112, 74, 108, 255)][v]
    m = Model(46.0)
    front = Face(38, 10, cloth, rng, rust=0.1, grime=0.6)
    front.line([(0.5, 0.0), (0.5, 1.0)])
    top = Face(38, 18, shade(cloth, 1.15), rng, rust=0.1, grime=0.5)
    top.line([(0.5, 0.0), (0.5, 1.0)])
    top.oval(0.62, 0.2, 0.86, 0.7, INK)
    top.line([(0.66, 0.5), (0.7, 0.26), (0.74, 0.55), (0.79, 0.3)], METAL[1])
    top.oval(0.1, 0.3, 0.34, 0.8, BLOOD[0], None)
    side = plain(m, 20, 10, shade(cloth, 0.85), rng)
    m.box((0, 3, 2), (38, 10, 18), m.face(front.done()), side, m.face(top.done()))
    back = Face(38, 15, cloth, rng, rust=0.1, grime=0.6)
    back.line([(0.5, 0.0), (0.5, 1.0)])
    back.eyes(0.14, 0.3, 0.09)
    m.box((0, 13, -6), (38, 15, 6), m.face(back.done()), side, plain(m, 38, 6, shade(cloth, 1.2), rng), taper=(0.96, 1.0))
    arm = plain(m, 6, 15, shade(cloth, 0.95), rng, grime=0.6)
    arm_side = plain(m, 20, 15, shade(cloth, 0.85), rng)
    arm_top = plain(m, 6, 20, shade(cloth, 1.2), rng)
    for x in (-22, 22):
        m.box((x, 3, 1), (6, 15, 20), arm, arm_side, arm_top)
    leg = plain(m, 3, 3, WOOD[1], rng)
    for x in (-21, 21):
        for z in (-6, 9):
            m.box((x, 0, z), (3, 3, 3), leg)
    return m


def mattress(rng, v):
    cloth = [(150, 146, 120, 255), (138, 120, 132, 255), (120, 130, 136, 255)][v]
    m = Model(42.0)
    side = Face(42, 6, cloth, rng, grime=0.8)
    side.ribs(10)
    top = Face(42, 25, shade(cloth, 1.1), rng, rust=0.3, grime=0.9)
    top.ribs(5)
    top.ribs(3, vertical=False)
    top.oval(0.5, 0.3, 0.78, 0.74, BLOOD[0], None)
    top.oval(0.14, 0.18, 0.4, 0.5, GRIME[2], None)
    end = plain(m, 25, 6, shade(cloth, 0.85), rng)
    m.box((0, 0, 0), (42, 6, 25), m.face(side.done()), end, m.face(top.done()))
    return m


def bench(rng, v):
    wood = [WOOD[2], (104, 124, 92, 255), (150, 92, 62, 255)][v]
    m = Model(36.0)
    seat = Face(36, 12, wood, rng, rust=0.1)
    seat.ribs(3, vertical=False)
    face = m.face(seat.done())
    edge = plain(m, 36, 3, shade(wood, 0.8), rng)
    end = plain(m, 12, 3, shade(wood, 0.7), rng)
    m.box((0, 9, 1), (36, 3, 12), edge, end, face)
    back = Face(36, 10, wood, rng, rust=0.1)
    back.ribs(3, vertical=False)
    back.oval(0.44, 0.2, 0.58, 0.72, BLOOD[0], None)
    m.box((0, 14, -6), (36, 10, 2), m.face(back.done()), end, edge, tilt=-8.0)
    iron = plain(m, 3, 12, METAL[2], rng, rust=0.9)
    for x in (-15, 15):
        m.box((x, 0, 6), (3, 9, 3), iron)
        m.box((x, 0, -6), (3, 22, 3), iron)
    return m


def pallet_stack(rng, v):
    wood = [WOOD[0], WOOD[1], (132, 124, 96, 255)][v]
    m = Model(30.0)
    count = [3, 4, 2][v]
    for i in range(count):
        side = Face(30, 5, wood, rng, rust=0.1)
        for x in (0.12, 0.44, 0.76):
            side.rect(x, 0.3, x + 0.16, 0.82, INK, None)
        top = Face(30, 24, shade(wood, 1.12), rng, rust=0.15)
        top.ribs(6)
        if i == count - 1:
            top.oval(0.3, 0.3, 0.62, 0.66, [BLOOD[0], SLIME[0], GRIME[1]][v], None)
        face = m.face(side.done())
        m.box((rng.uniform(-1.5, 1.5), i * 5.2, rng.uniform(-1.5, 1.5)), (30, 5, 24), face, face, m.face(top.done()), yaw=rng.uniform(-7, 7))
    return m


def bathtub(rng, v):
    enamel = [(176, 180, 172, 255), (190, 170, 150, 255), (150, 166, 176, 255)][v]
    m = Model(44.0)
    side = Face(44, 15, enamel, rng, rust=0.7)
    side.line([(0.02, 0.16), (0.98, 0.16)], INK, 2)
    side.line([(0.62, 0.2), (0.66, 0.78)], BLOOD[0], 2)
    water = Face(44, 24, enamel, rng, rust=0.3)
    water.oval(0.07, 0.1, 0.93, 0.9, [GRIME[2], BLOOD[0], SLIME[0]][v])
    water.oval(0.2, 0.24, 0.36, 0.52, (230, 196, 60, 255))
    water.oval(0.31, 0.2, 0.4, 0.36, (230, 196, 60, 255))
    water.oval(0.55, 0.36, 0.74, 0.74, (170, 130, 112, 255))
    water.eyes(0.57, 0.42, 0.06)
    end = plain(m, 24, 15, shade(enamel, 0.88), rng, rust=0.7)
    m.box((0, 4, 0), (36, 15, 19), m.face(side.done()), end, m.face(water.done()), taper=(1.2, 1.25))
    leg = plain(m, 4, 4, METAL[2], rng)
    for x in (-14, 14):
        for z in (-7, 7):
            m.box((x, 0, z), (4, 4, 4), leg)
    tap = plain(m, 3, 8, METAL[1], rng)
    m.box((-20, 19, 0), (3, 7, 3), tap)
    m.box((-16.5, 24, 0), (8, 3, 3), tap)
    return m


def toilet(rng, v):
    china = [(204, 198, 180, 255), (180, 194, 196, 255), (200, 180, 160, 255)][v]
    m = Model(15.0)
    bowl = Face(34, 11, china, rng, rust=0.2, grime=0.8)
    bowl.eyes(0.16, 0.2, 0.09)
    cap = Face(15, 15, china, rng, border=False)
    cap.oval(0.0, 0.0, 1.0, 1.0, china)
    cap.oval(0.18, 0.18, 0.82, 0.82, GRIME[0])
    cap.oval(0.3, 0.36, 0.68, 0.7, [GRIME[2], SLIME[0], BLOOD[0]][v])
    m.cyl((0, 0, 3), 4.5, 11.0, m.face(bowl.done()), m.face(cap.done()), top_radius=7.0)
    tank = Face(14, 15, china, rng, rust=0.15, grime=0.6)
    tank.rect(0.62, 0.14, 0.82, 0.24, METAL[1])
    m.box((0, 5, -6), (14, 17, 6), m.face(tank.done()), plain(m, 6, 15, shade(china, 0.85), rng), plain(m, 14, 6, shade(china, 1.1), rng))
    return m


def mesh_face(rng, w, h, color, step=5):
    image = Image.new("RGBA", (int(w * PX), int(h * PX)), (0, 0, 0, 0))
    d = ImageDraw.Draw(image)
    for x in range(0, image.width, step):
        d.line([(x, 0), (x + rng.randint(-1, 1), image.height)], fill=color)
    for y in range(0, image.height, step):
        d.line([(0, y), (image.width, y + rng.randint(-1, 1))], fill=color)
    d.rectangle([0, 0, image.width - 1, image.height - 1], outline=color, width=2)
    d.rectangle([0, 0, image.width - 1, image.height - 1], outline=INK)
    for _ in range(int(w)):
        d.point((rng.randrange(image.width), rng.randrange(image.height)), fill=RUST[1])
    return image


def shopping_cart(rng, v):
    color = [METAL[1], (170, 90, 60, 255), (110, 140, 150, 255)][v]
    m = Model(26.0)
    side = m.face(mesh_face(rng, 24, 15, color))
    end = m.face(mesh_face(rng, 17, 15, color))
    floor = Face(24, 17, GRIME[0], rng)
    for _ in range(8):
        x, y = rng.random() * 0.7, rng.random() * 0.6
        floor.oval(x, y, x + 0.3, y + 0.4, rng.choice([BONE, BLOOD[0], SLIME[0], WOOD[2]]))
    m.box((0, 10, 0), (20, 15, 14), side, end, m.face(floor.done()), taper=(1.2, 1.2))
    iron = plain(m, 3, 10, color, rng, rust=0.8)
    for x in (-8, 8):
        for z in (-5, 5):
            m.box((x, 3, z), (2, 8, 2), iron)
            wheel(m, rng, (x, 3, z), 3, 2)
    handle = plain(m, 3, 18, (190, 50, 40, 255), rng)
    m.box((12.5, 24, 0), (2.5, 2.5, 18), handle)
    return m


def wheelbarrow(rng, v):
    color = [(96, 112, 96, 255), (150, 80, 48, 255), (84, 90, 120, 255)][v]
    m = Model(32.0)
    side = Face(24, 12, color, rng, rust=0.7)
    side.ribs(3)
    load = Face(24, 18, GRIME[2], rng, rust=0.5)
    for _ in range(9):
        x, y = rng.random() * 0.7, rng.random() * 0.6
        load.oval(x, y, x + 0.3, y + 0.4, rng.choice([GRIME[0], BONE, WOOD[2], BLOOD[0]]))
    m.box((0, 8, 0), (17, 12, 13), m.face(side.done()), plain(m, 14, 12, shade(color, 0.85), rng, rust=0.7), m.face(load.done()), taper=(1.5, 1.4))
    wheel(m, rng, (-12, 6, 0), 6, 5)
    rod = plain(m, 20, 3, METAL[2], rng, rust=0.8)
    for z in (-7, 7):
        m.box((13, 15, z), (18, 2, 2), rod)
        m.box((7, 0, z * 0.8), (2, 9, 2), rod)
    return m


def stroller(rng, v):
    cloth = [(150, 118, 98, 255), (96, 90, 116, 255), (112, 128, 92, 255)][v]
    m = Model(22.0)
    side = Face(19, 11, cloth, rng, grime=0.8)
    side.eyes(0.2, 0.25, 0.13)
    inside = Face(19, 13, INK, rng, rust=0.0, grime=0.2)
    inside.oval(0.2, 0.2, 0.55, 0.8, BONE)
    inside.eyes(0.24, 0.3, 0.09)
    m.box((0, 10, 0), (16, 11, 11), m.face(side.done()), plain(m, 13, 11, shade(cloth, 0.8), rng), m.face(inside.done()), taper=(1.2, 1.2))
    hood = Face(10, 12, shade(cloth, 1.1), rng, grime=0.6)
    hood.ribs(3)
    face = m.face(hood.done())
    m.box((-6, 21, 0), (9, 10, 13), face, face, face, taper=(0.6, 0.85))
    for x in (-7, 7):
        for z in (-7, 7):
            wheel(m, rng, (x, 5, z), 5, 2.5)
    m.box((13, 20, 0), (2, 2, 14), plain(m, 14, 3, METAL[2], rng))
    return m


def fence(rng, v):
    color = [METAL[1], (150, 120, 90, 255), METAL[0]][v]
    m = Model(40.0)
    m.panel((0, 3, 0), (36, 24), m.face(mesh_face(rng, 36, 24, color, 7)))
    iron = plain(m, 4, 30, METAL[2], rng, rust=0.8)
    for x in (-19, 19):
        m.box((x, 0, 0), (3.5, 30, 3.5), iron)
        m.box((x, 0, 0), (5, 2.5, 12), plain(m, 12, 5, RUBBER[1], rng))
    bar = plain(m, 40, 3, METAL[0], rng, rust=0.8)
    m.box((0, 26, 0), (40, 2.5, 2.5), bar)
    rag = plain(m, 8, 9, [BLOOD[0], SLIME[0], WOOD[2]][v], rng, grime=0.8)
    m.box((rng.uniform(-8, 8), 19, 0), (7, 9, 3), rag, tilt=0.0, taper=(1.0, 1.0))
    return m


def gravestone(rng, v):
    stone = [(112, 112, 122, 255), (96, 102, 100, 255), (124, 116, 108, 255)][v]
    soil = (66, 46, 34, 255)
    m = Model(30.0)
    mound = plain(m, 26, 16, soil, rng, rust=0.1, grime=0.9)
    m.box((0, 0, 6), (24, 3.5, 15), mound, mound, mound, taper=(0.62, 0.7))
    plinth = plain(m, 30, 5, shade(stone, 0.8), rng, grime=0.7)
    m.box((0, 0, -5), (30, 4.5, 12), plinth, plinth, plain(m, 30, 12, stone, rng, grime=0.8))
    front = Face(21, 25, stone, rng, rust=0.1, grime=0.6)
    front.line([(0.16, 0.08), (0.84, 0.08)], shade(stone, 0.55), 2)
    front.eyes(0.2, 0.17, 0.34)
    for row, wide in ((0.6, 0.62), (0.72, 0.44), (0.83, 0.52)):
        x = 0.5 - wide / 2
        while x < 0.5 + wide / 2:
            step = rng.uniform(0.05, 0.11)
            front.line([(x, row + rng.uniform(-0.02, 0.02)), (x + step * 0.7, row + rng.uniform(-0.03, 0.03))], INK, 2)
            front.line([(x, row + 0.035), (x + step * 0.7, row + 0.035)], shade(stone, 1.3), 1)
            x += step
    front.line([(0.74, 0.0), (0.62, 0.2), (0.7, 0.34), (0.58, 0.52)], INK, 1)
    for _ in range(5):
        x, y = rng.uniform(0.0, 0.8), rng.uniform(0.82, 0.96)
        front.oval(x, y, x + 0.2, y + 0.09, rng.choice(SLIME), None)
    side = plain(m, 6, 25, shade(stone, 0.72), rng, grime=0.7)
    face = m.face(front.done())
    lid = plain(m, 21, 6, shade(stone, 1.1), rng, grime=0.5)
    if v == 1:
        post = plain(m, 8, 30, stone, rng, grime=0.7)
        m.box((0, 4, -5), (7.5, 31, 6), post, side, lid)
        arm = plain(m, 22, 8, stone, rng, grime=0.7)
        m.box((0, 21, -5), (22, 7.5, 5.5), arm, side, lid)
        m.box((0, 4.5, -3), (12, 11, 6), face, side, lid)
    elif v == 2:
        m.box((0, 4, -5), (21, 21, 6.5), face, side, lid, taper=(0.92, 1.0), tilt=0.0)
        m.box((-5, 25, -5), (11, 8, 6.5), side, side, lid, taper=(0.45, 1.0))
        m.box((9, 3, 2), (9, 5, 6), side, side, lid, yaw=24.0)
    else:
        cap = Face(21, 21, stone, rng, rust=0.1, grime=0.6, border=False)
        cap.oval(0.0, 0.0, 1.0, 1.0, stone)
        m.box((0, 4, -5), (21, 21, 6.5), face, side, lid)
        m.cyl((0, 25, -5), 10.5, 6.5, side, m.face(cap.done()), axis="z")
    return m


BUILDERS = {f.__name__: f for f in [gravestone, car_wreck, container, crate, fridge, tv_wreck, dumpster, barrel_fire, drum_stack, bucket, tires, traffic_cone,
                                    sofa, mattress, bench, pallet_stack, bathtub, toilet, shopping_cart, wheelbarrow, stroller, fence]}


def clean(image):
    image = image.copy()
    pixels = image.load()
    changed = True
    while changed:
        lonely = []
        for y in range(image.height):
            for x in range(image.width):
                if pixels[x, y][3] == 0:
                    continue
                near = 0
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < image.width and 0 <= ny < image.height and pixels[nx, ny][3] > 0:
                        near += 1
                if near == 0:
                    lonely.append((x, y))
        for point in lonely:
            pixels[point] = (0, 0, 0, 0)
        changed = bool(lonely)
    box = image.getbbox()
    return image.crop(box) if box else image


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(STANDING, exist_ok=True)
    import props_3d_more
    for extra in props_3d_more.NEW + props_3d_more.SPECIAL + props_3d_more.DEBRIS:
        BUILDERS[extra.__name__] = extra
    models = {}
    for kind, builder in BUILDERS.items():
        for variant in range(VARIANTS):
            name = "%s_%d" % (kind, variant)
            models[name] = builder(random.Random(sum(ord(c) for c in name) * 31), variant).save(name)
    kinds = {"new": [extra.__name__ for extra in props_3d_more.NEW], "debris": [extra.__name__ for extra in props_3d_more.DEBRIS]}
    with open(os.path.join(ROOT, "assets", "hd", "props3d_new.json"), "w") as file:
        json.dump(kinds, file, indent=1)
    with open(os.path.join(ROOT, "assets", "hd", "props3d.json"), "w") as file:
        json.dump(models, file, indent=1)
    meta = json.load(open(META))
    trimmed = {}
    for name, info in meta.items():
        if info.get("flat"):
            continue
        base = name.rsplit("_", 1)[0] if name.rsplit("_", 1)[-1].isdigit() else name
        if base in BUILDERS:
            continue
        source = Image.open(os.path.join(SPRITES, name + ".png")).convert("RGBA")
        image = clean(source)
        image.save(os.path.join(STANDING, name + ".png"))
        trimmed[name] = {"scale": info["world_w"] / info["w"], "width": info["world_w"], "junk": bool(info.get("junk"))}
    with open(os.path.join(ROOT, "assets", "hd", "props_tilt.json"), "w") as file:
        json.dump(trimmed, file, indent=1)
    print(len(models), "models", len(trimmed), "trimmed")


if __name__ == "__main__":
    main()
