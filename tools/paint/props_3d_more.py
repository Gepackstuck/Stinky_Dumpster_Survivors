import random

from PIL import Image, ImageDraw

from props_3d import BLOOD, BONE, GLASS, GRIME, INK, METAL, PX, RUBBER, RUST, SHINE, SLIME, WOOD, Face, Model, mesh_face, plain, shade, wheel

GOLD = (222, 178, 52, 255)
RED = (176, 44, 40, 255)
BLUE = (56, 96, 150, 255)
GREEN = (80, 124, 72, 255)
CREAM = (204, 196, 164, 255)
DARK = (52, 46, 58, 255)
PINK = (186, 98, 120, 255)
FLESH = (190, 140, 116, 255)
PURPLE = (108, 72, 124, 255)
ORANGE = (214, 116, 38, 255)
WHITE = (214, 214, 206, 255)


def pick(v, *colors):
    return colors[v % len(colors)]


def clear(rng, w, h):
    face = Face(w, h, (0, 0, 0, 0), rng, rust=0.0, grime=0.0, border=False)
    face.img = Image.new("RGBA", face.img.size, (0, 0, 0, 0))
    face.d = ImageDraw.Draw(face.img)
    return face


def solid(m, rng, at, size, color, front=None, top=None, side=None, rust=0.35, grime=0.35, **kw):
    w, h, d = size
    f = Face(w, h, color, rng, rust=rust, grime=grime)
    if front:
        front(f)
    s = Face(d, h, shade(color, 0.86), rng, rust=rust, grime=grime)
    if side:
        side(s)
    t = Face(w, d, shade(color, 1.12), rng, rust=rust, grime=grime)
    if top:
        top(t)
    m.box(at, size, m.face(f.done()), m.face(s.done()), m.face(t.done()), **kw)


def drum(m, rng, at, radius, height, color, side=None, cap=None, top_radius=None, axis="y", rust=0.35, **kw):
    s = Face(radius * 6.28, height, color, rng, rust=rust)
    if side:
        side(s)
    c = Face(radius * 2, radius * 2, shade(color, 1.08), rng, rust=rust, border=False)
    c.oval(0.0, 0.0, 1.0, 1.0, shade(color, 1.08))
    if cap:
        cap(c)
    m.cyl(at, radius, height, m.face(s.done()), m.face(c.done()), top_radius=top_radius, axis=axis, **kw)


def rod(m, rng, at, size, color, **kw):
    face = plain(m, max(size[0], 2), max(size[1], 2), color, rng, rust=0.6)
    m.box(at, size, face, **kw)


def sheet(m, rng, at, size, painter, yaw=0.0):
    f = clear(rng, size[0], size[1])
    painter(f)
    m.panel(at, size, m.face(f.done()), yaw=yaw)


def legs(m, rng, w, d, h, color, thick=2.5):
    for x in (-w / 2 + thick, w / 2 - thick):
        for z in (-d / 2 + thick, d / 2 - thick):
            rod(m, rng, (x, 0, z), (thick, h, thick), color)


def washing_machine(rng, v):
    color = pick(v, WHITE, CREAM, (150, 166, 178, 255))
    m = Model(20.0)

    def front(f):
        f.rect(0.05, 0.04, 0.95, 0.2, shade(color, 0.8))
        f.oval(0.2, 0.28, 0.8, 0.9, METAL[0])
        f.oval(0.28, 0.36, 0.72, 0.82, [GLASS, BLOOD[0], SLIME[0]][v % 3])
        f.eyes(0.36, 0.48, 0.12)
        f.oval(0.72, 0.07, 0.86, 0.17, RED)
    solid(m, rng, (0, 0, 0), (20, 24, 18), color, front, rust=0.6)
    return m


def gas_stove(rng, v):
    color = pick(v, CREAM, WHITE, (110, 104, 96, 255))
    m = Model(20.0)

    def front(f):
        f.rect(0.1, 0.28, 0.9, 0.78, DARK)
        f.rect(0.2, 0.36, 0.8, 0.68, INK)
        for x in (0.15, 0.38, 0.61):
            f.oval(x, 0.08, x + 0.13, 0.2, INK)

    def top(t):
        for x, y in ((0.12, 0.12), (0.56, 0.12), (0.12, 0.56), (0.56, 0.56)):
            t.oval(x, y, x + 0.3, y + 0.3, INK)
            t.oval(x + 0.1, y + 0.1, x + 0.2, y + 0.2, METAL[1])
    solid(m, rng, (0, 0, 0), (20, 20, 18), color, front, top, rust=0.6)
    solid(m, rng, (0, 20, -8), (20, 8, 2), color)
    drum(m, rng, (4, 20, 3), 4.5, 5, pick(v, RED, BLUE, METAL[1]), cap=lambda c: c.oval(0.15, 0.15, 0.85, 0.85, GRIME[2]))
    return m


def microwave(rng, v):
    color = pick(v, WHITE, DARK, (150, 90, 70, 255))
    m = Model(20.0)

    def front(f):
        f.rect(0.06, 0.12, 0.68, 0.88, (34, 44, 40, 255))
        f.eyes(0.2, 0.35, 0.14)
        f.rect(0.74, 0.14, 0.93, 0.3, SLIME[1])
        for y in (0.42, 0.57, 0.72):
            f.oval(0.77, y, 0.9, y + 0.1, METAL[1])
    solid(m, rng, (0, 0, 0), (20, 12, 13), color, front, rust=0.5)
    return m


def radiator(rng, v):
    color = pick(v, CREAM, METAL[0], (140, 110, 96, 255))
    m = Model(22.0)
    for i in range(6):
        drum(m, rng, (-9 + i * 3.6, 3, 0), 2.2, 16, color, rust=0.9)
    rod(m, rng, (0, 6, 0), (23, 2, 2), METAL[2])
    rod(m, rng, (0, 16, 0), (23, 2, 2), METAL[2])
    legs(m, rng, 22, 6, 3, METAL[2])
    return m


def crt_monitor(rng, v):
    color = pick(v, (186, 176, 142, 255), (130, 130, 124, 255), (90, 100, 110, 255))
    m = Model(18.0)

    def front(f):
        f.rect(0.08, 0.1, 0.92, 0.82, [(30, 70, 50, 255), (30, 40, 90, 255), (90, 30, 30, 255)][v % 3])
        f.eyes(0.26, 0.32, 0.15)
        f.line([(0.2, 0.66), (0.45, 0.58), (0.7, 0.72), (0.82, 0.6)], SLIME[1], 2)
    solid(m, rng, (0, 3, 2), (18, 15, 8), color, front, rust=0.3)
    solid(m, rng, (0, 5, -6), (12, 10, 9), shade(color, 0.85))
    solid(m, rng, (0, 0, 0), (10, 3, 8), shade(color, 0.7))
    return m


def pc_tower(rng, v):
    color = pick(v, (186, 176, 142, 255), DARK, (120, 128, 120, 255))
    m = Model(10.0)

    def front(f):
        for y in (0.08, 0.2):
            f.rect(0.12, y, 0.88, y + 0.08, DARK)
        f.oval(0.38, 0.44, 0.62, 0.52, SLIME[1])
        for y in (0.7, 0.77, 0.84):
            f.line([(0.2, y), (0.8, y)])
    solid(m, rng, (0, 0, 0), (9, 21, 18), color, front, rust=0.35)
    rod(m, rng, (7, 0, 5), (8, 1.5, 1.5), INK, yaw=30.0)
    return m


def arcade_cabinet(rng, v):
    color = pick(v, PURPLE, RED, BLUE)
    m = Model(20.0)

    def screen(f):
        f.rect(0.08, 0.08, 0.92, 0.92, INK)
        f.eyes(0.22, 0.22, 0.17)
        f.line([(0.18, 0.7), (0.34, 0.6), (0.5, 0.74), (0.66, 0.58), (0.82, 0.7)], SLIME[1], 2)

    def panel(t):
        t.oval(0.16, 0.3, 0.3, 0.7, RED)
        for x in (0.5, 0.66, 0.8):
            t.oval(x, 0.36, x + 0.1, 0.62, GOLD)

    def side(s):
        s.line([(0.1, 0.1), (0.9, 0.5), (0.2, 0.9)], GOLD, 3)
    solid(m, rng, (0, 0, 0), (18, 18, 16), color, side=side, rust=0.2)
    solid(m, rng, (0, 18, 3), (18, 3, 13), DARK, top=panel)
    solid(m, rng, (0, 21, -3), (18, 14, 10), color, screen, side=side, rust=0.2)
    solid(m, rng, (0, 35, -2), (19, 6, 12), GOLD, lambda f: f.line([(0.15, 0.5), (0.85, 0.5)], RED, 3))
    return m


def vending_machine(rng, v):
    color = pick(v, RED, BLUE, GREEN)
    m = Model(24.0)

    def front(f):
        f.rect(0.06, 0.06, 0.72, 0.72, (30, 52, 66, 255))
        for row in range(4):
            for col in range(3):
                x, y = 0.1 + col * 0.2, 0.1 + row * 0.15
                f.rect(x, y, x + 0.13, y + 0.11, rng.choice([GOLD, SLIME[1], BLOOD[1], BONE, PINK]))
        f.rect(0.78, 0.2, 0.92, 0.5, DARK)
        f.rect(0.14, 0.8, 0.66, 0.92, INK)
        f.line([(0.2, 0.1), (0.5, 0.5), (0.36, 0.7)], SHINE)
    solid(m, rng, (0, 0, 0), (24, 40, 18), color, front, rust=0.4)
    return m


def phone_booth(rng, v):
    color = pick(v, RED, (70, 104, 130, 255), (130, 110, 60, 255))
    m = Model(18.0)

    def glass(f):
        f.rect(0.14, 0.12, 0.86, 0.9, (40, 62, 76, 255))
        for y in (0.38, 0.64):
            f.line([(0.14, y), (0.86, y)], color, 3)
        f.line([(0.5, 0.12), (0.5, 0.9)], color, 3)
        f.line([(0.2, 0.5), (0.4, 0.2)], SHINE, 2)
        f.line([(0.6, 0.55), (0.72, 0.8)], BLOOD[1], 3)
    solid(m, rng, (0, 0, 0), (18, 40, 18), color, glass, side=glass, rust=0.35)
    solid(m, rng, (0, 40, 0), (20, 4, 20), shade(color, 0.8), lambda f: f.rect(0.2, 0.2, 0.8, 0.8, CREAM))
    return m


def safe(rng, v):
    color = pick(v, (86, 92, 104, 255), (96, 74, 60, 255), (60, 90, 80, 255))
    m = Model(17.0)

    def front(f):
        f.rect(0.1, 0.1, 0.9, 0.9, shade(color, 1.15))
        f.oval(0.34, 0.32, 0.66, 0.64, METAL[1])
        f.oval(0.46, 0.44, 0.54, 0.52, INK)
        f.rect(0.72, 0.36, 0.8, 0.66, GOLD)
    solid(m, rng, (0, 0, 0), (17, 18, 15), color, front, rust=0.5)
    return m


def piano(rng, v):
    color = pick(v, (70, 44, 34, 255), DARK, (112, 70, 44, 255))
    m = Model(36.0)

    def keys(t):
        t.rect(0.02, 0.1, 0.98, 0.9, BONE)
        for i in range(14):
            x = 0.03 + i * 0.068
            t.line([(x, 0.1), (x, 0.9)])
            if i % 7 not in (2, 6):
                t.rect(x + 0.03, 0.1, x + 0.065, 0.58, INK)
        t.oval(0.6, 0.3, 0.72, 0.8, BLOOD[0], None)

    def front(f):
        f.rect(0.06, 0.1, 0.94, 0.5, shade(color, 1.2))
        f.eyes(0.36, 0.2, 0.07)
    solid(m, rng, (0, 0, -3), (36, 28, 10), color, front, rust=0.15)
    solid(m, rng, (0, 13, 5), (36, 3.5, 7), color, top=keys)
    legs(m, rng, 36, 8, 13, shade(color, 0.7))
    return m


def wardrobe(rng, v):
    color = pick(v, WOOD[1], (112, 70, 50, 255), (118, 116, 90, 255))
    m = Model(24.0)

    def front(f):
        f.rect(0.05, 0.05, 0.48, 0.95, shade(color, 1.1))
        f.rect(0.52, 0.05, 0.95, 0.95, INK)
        f.eyes(0.62, 0.34, 0.11)
        f.line([(0.6, 0.6), (0.7, 0.72), (0.8, 0.58), (0.88, 0.7)], BONE, 2)
        for x in (0.42, 0.56):
            f.oval(x, 0.46, x + 0.05, 0.52, GOLD)
    solid(m, rng, (0, 2, 0), (24, 38, 13), color, front, rust=0.1)
    legs(m, rng, 24, 13, 2, shade(color, 0.6))
    return m


def armchair(rng, v):
    cloth = pick(v, (104, 120, 80, 255), (140, 66, 66, 255), (90, 82, 128, 255))
    m = Model(22.0)
    solid(m, rng, (0, 3, 1), (16, 8, 16), cloth, grime=0.7, rust=0.1)
    solid(m, rng, (0, 11, -6), (16, 14, 5), cloth, lambda f: f.eyes(0.2, 0.28, 0.17), grime=0.7, rust=0.1)
    for x in (-10, 10):
        solid(m, rng, (x, 3, 1), (4.5, 12, 18), shade(cloth, 1.1), grime=0.7, rust=0.1)
    legs(m, rng, 22, 16, 3, WOOD[1])
    return m


def office_chair(rng, v):
    cloth = pick(v, DARK, BLUE, RED)
    m = Model(14.0)
    for yaw in (0.0, 60.0, 120.0):
        rod(m, rng, (0, 1, 0), (14, 1.8, 2), METAL[2], yaw=yaw)
    rod(m, rng, (0, 2, 0), (2.5, 9, 2.5), METAL[1])
    solid(m, rng, (0, 11, 0), (12, 3, 12), cloth, grime=0.7)
    solid(m, rng, (0, 15, -6), (11, 13, 3), cloth, grime=0.7, tilt=-12.0)
    return m


def table(rng, v):
    wood = pick(v, WOOD[0], (96, 86, 70, 255), (150, 100, 66, 255))
    m = Model(28.0)

    def top(t):
        t.ribs(6)
        t.oval(0.18, 0.24, 0.42, 0.62, BLOOD[0], None)
        t.oval(0.62, 0.34, 0.8, 0.66, WHITE)
        t.oval(0.66, 0.42, 0.76, 0.58, SLIME[0])
    solid(m, rng, (0, 13, 0), (28, 2.5, 18), wood, top=top, rust=0.1)
    legs(m, rng, 28, 18, 13, shade(wood, 0.7))
    drum(m, rng, (-7, 15.5, 2), 2.2, 6, pick(v, GREEN, BLOOD[1], BLUE), top_radius=1.0)
    return m


def stool(rng, v):
    wood = pick(v, WOOD[2], RED, METAL[1])
    m = Model(10.0)
    drum(m, rng, (0, 10, 0), 5.5, 2.5, wood, cap=lambda c: c.oval(0.28, 0.28, 0.72, 0.72, shade(wood, 0.8)))
    legs(m, rng, 10, 10, 10, shade(wood, 0.65), 2.0)
    return m


def bed_frame(rng, v):
    iron = pick(v, METAL[0], (130, 90, 68, 255), (90, 108, 100, 255))
    m = Model(40.0)
    solid(m, rng, (0, 6, 0), (38, 5, 20), (156, 144, 124, 255), top=lambda t: (t.oval(0.3, 0.2, 0.7, 0.8, BLOOD[0], None), t.ribs(6)), grime=0.9)
    solid(m, rng, (-13, 11, 0), (9, 3, 14), WHITE, grime=0.8)
    for x, h in ((-20, 22), (20, 14)):
        for z in (-9, 9):
            rod(m, rng, (x, 0, z), (2, h, 2), iron)
        rod(m, rng, (x, h - 2, 0), (2, 2, 20), iron)
        rod(m, rng, (x, h - 8, 0), (2, 1.5, 20), iron)
    return m


def bookshelf(rng, v):
    wood = pick(v, WOOD[1], (86, 66, 58, 255), (130, 112, 84, 255))
    m = Model(24.0)

    def front(f):
        f.rect(0.05, 0.04, 0.95, 0.96, DARK)
        for shelf in range(4):
            y = 0.07 + shelf * 0.23
            x = 0.08
            while x < 0.86:
                wide = rng.uniform(0.05, 0.11)
                f.rect(x, y + rng.uniform(0.0, 0.05), x + wide, y + 0.18, rng.choice([RED, BLUE, GREEN, GOLD, CREAM, PURPLE]))
                x += wide + rng.choice([0.0, 0.0, 0.08])
            f.rect(0.05, y + 0.18, 0.95, y + 0.22, wood)
        f.eyes(0.4, 0.55, 0.1)
    solid(m, rng, (0, 0, 0), (24, 34, 9), wood, front, rust=0.1)
    return m


def grandfather_clock(rng, v):
    wood = pick(v, (104, 62, 40, 255), DARK, (90, 70, 54, 255))
    m = Model(14.0)

    def face_dial(f):
        f.oval(0.12, 0.1, 0.88, 0.9, BONE)
        f.line([(0.5, 0.5), (0.5, 0.2)], INK, 2)
        f.line([(0.5, 0.5), (0.72, 0.62)], BLOOD[1], 2)

    def body(f):
        f.rect(0.22, 0.12, 0.78, 0.88, INK)
        f.line([(0.5, 0.14), (0.62, 0.66)], GOLD, 2)
        f.oval(0.46, 0.6, 0.78, 0.82, GOLD)
    solid(m, rng, (0, 0, 0), (14, 4, 11), wood)
    solid(m, rng, (0, 4, 0), (10, 24, 8), wood, body, rust=0.1)
    solid(m, rng, (0, 28, 0), (14, 14, 10), wood, face_dial, rust=0.1)
    solid(m, rng, (0, 42, 0), (15, 4, 11), shade(wood, 1.2), taper=(0.5, 0.8))
    return m


def mirror_stand(rng, v):
    frame = pick(v, GOLD, WOOD[1], METAL[1])
    m = Model(16.0)

    def glass(f):
        f.rect(0.1, 0.06, 0.9, 0.94, (96, 134, 150, 255))
        f.line([(0.2, 0.7), (0.5, 0.1)], WHITE, 3)
        f.line([(0.55, 0.44), (0.2, 0.2), (0.55, 0.44), (0.86, 0.3), (0.55, 0.44), (0.7, 0.88)], INK)
        f.eyes(0.35, 0.5, 0.12)
    solid(m, rng, (0, 5, 0), (15, 28, 2.5), frame, glass, tilt=-6.0, rust=0.2)
    for x in (-7, 7):
        rod(m, rng, (x, 0, 0), (2.5, 8, 11), shade(frame, 0.7))
    return m


def gas_cylinder(rng, v):
    color = pick(v, RED, BLUE, GREEN)
    m = Model(11.0)

    def side(f):
        f.rect(0.0, 0.34, 1.0, 0.5, BONE, None)
        f.eyes(0.1, 0.55, 0.08)
    drum(m, rng, (0, 0, 0), 5, 24, color, side)
    drum(m, rng, (0, 24, 0), 5, 4, color, top_radius=2)
    drum(m, rng, (0, 28, 0), 2, 3, METAL[1])
    return m


def propane_tank(rng, v):
    color = pick(v, WHITE, ORANGE, METAL[0])
    m = Model(30.0)

    def side(f):
        for x in (0.2, 0.8):
            f.rect(x, 0.0, x + 0.05, 1.0, shade(color, 0.7))
        f.eyes(0.42, 0.3, 0.06)
    for x in (-8, 8):
        solid(m, rng, (x, 0, 0), (4, 5, 12), METAL[2])
    drum(m, rng, (0, 11, 0), 8, 26, color, side, axis="z", yaw=90.0, rust=0.6)
    rod(m, rng, (0, 19, 0), (3, 4, 3), RED)
    return m


def water_tank(rng, v):
    color = pick(v, (104, 120, 136, 255), (140, 96, 64, 255), (96, 116, 90, 255))
    m = Model(30.0)

    def side(f):
        f.ribs(16)
        for y in (0.15, 0.8):
            f.rect(0.0, y, 1.0, y + 0.08, shade(color, 0.6))
        f.line([(0.3, 0.2), (0.31, 0.9)], SLIME[0], 4)
    legs(m, rng, 22, 22, 14, METAL[2], 3)
    drum(m, rng, (0, 14, 0), 13, 20, color, side, rust=0.8)
    drum(m, rng, (0, 34, 0), 14, 6, shade(color, 0.8), top_radius=2)
    return m


def pipe_stack(rng, v):
    color = pick(v, (150, 90, 54, 255), (110, 118, 122, 255), (90, 106, 80, 255))
    m = Model(32.0)

    def cap(c):
        c.oval(0.2, 0.2, 0.8, 0.8, INK)
    for x, y in ((-9, 5), (1, 5), (11, 5), (-4, 14), (6, 14), (1, 23)):
        drum(m, rng, (x, y, rng.uniform(-2, 2)), 5, 26, color, cap=cap, axis="z", rust=0.9)
    return m


def brick_pile(rng, v):
    brick = pick(v, (156, 70, 48, 255), (170, 126, 84, 255), (118, 108, 104, 255))
    m = Model(26.0)
    for row, count in enumerate((4, 3, 2, 1)):
        for i in range(count):
            solid(m, rng, (-9 + i * 6.4 + row * 3.2, row * 3.6, rng.uniform(-2, 2)), (6, 3.5, 10), brick, yaw=rng.uniform(-14, 14))
    for _ in range(3):
        solid(m, rng, (rng.uniform(-13, 13), 0, rng.uniform(8, 12)), (5, 3, 6), brick, yaw=rng.uniform(0, 90))
    return m


def concrete_block(rng, v):
    stone = pick(v, (128, 126, 122, 255), (112, 118, 130, 255), (134, 120, 104, 255))
    m = Model(24.0)

    def front(f):
        f.line([(0.1, 0.1), (0.35, 0.45), (0.28, 0.7), (0.45, 0.95)], INK)
        if v == 1:
            f.eyes(0.52, 0.34, 0.14)
    solid(m, rng, (0, 0, 0), (22, 14, 14), stone, front, rust=0.15, grime=0.7)
    for x in (-7, 2, 8):
        rod(m, rng, (x, 14, rng.uniform(-4, 4)), (1.2, rng.uniform(5, 10), 1.2), RUST[0], tilt=rng.uniform(-30, 30))
    return m


def road_barrier(rng, v):
    paint = pick(v, RED, ORANGE, GOLD)
    m = Model(34.0)

    def stripes(f):
        for i in range(6):
            x = i * 0.2 - 0.1
            f.poly([(x, 1.0), (x + 0.12, 0.0), (x + 0.22, 0.0), (x + 0.1, 1.0)], WHITE, None)
    solid(m, rng, (0, 10, 0), (34, 9, 4), paint, stripes, rust=0.2)
    for x in (-13, 13):
        solid(m, rng, (x, 0, 0), (4, 12, 12), METAL[2], taper=(0.8, 0.25))
    drum(m, rng, (-13, 19, 0), 2.5, 4, (255, 190, 60, 255))
    return m


def sandbags(rng, v):
    cloth = pick(v, (150, 130, 90, 255), (110, 116, 84, 255), (130, 108, 100, 255))
    m = Model(34.0)
    for row, count in enumerate((3, 2, 1)):
        for i in range(count):
            solid(m, rng, (-11 + i * 11.2 + row * 5.6, row * 5.5, rng.uniform(-1, 1)), (11, 6, 11), cloth, lambda f: f.line([(0.08, 0.5), (0.92, 0.45)]), taper=(0.78, 0.8), yaw=rng.uniform(-9, 9), grime=0.8)
    return m


def jerrycan(rng, v):
    color = pick(v, GREEN, RED, (150, 124, 50, 255))
    m = Model(12.0)

    def front(f):
        f.line([(0.12, 0.12), (0.88, 0.88)], shade(color, 0.6), 3)
        f.line([(0.88, 0.12), (0.12, 0.88)], shade(color, 0.6), 3)
    solid(m, rng, (0, 0, 0), (12, 15, 7), color, front, rust=0.6)
    rod(m, rng, (-1, 15, 0), (7, 2.5, 2), shade(color, 0.7))
    drum(m, rng, (4.5, 15, 0), 1.6, 3.5, METAL[0])
    return m


def paint_cans(rng, v):
    m = Model(18.0)
    colors = [RED, BLUE, GREEN, GOLD, PINK, PURPLE]
    for i, (x, y, z) in enumerate(((-5, 0, 1), (5, 0, -2), (0, 9, 0))):
        color = colors[(v * 2 + i) % len(colors)]
        drum(m, rng, (x, y, z), 4.5, 9, METAL[1], lambda f, c=color: (f.rect(0.0, 0.25, 1.0, 0.75, c, None), f.poly([(0.1, 0.0), (0.3, 0.0), (0.24, 0.62), (0.17, 0.62)], c, None)), lambda cap, c=color: cap.oval(0.14, 0.14, 0.86, 0.86, c))
    return m


def cable_spool(rng, v):
    wood = pick(v, WOOD[2], WOOD[0], (128, 120, 98, 255))
    m = Model(26.0)

    def cap(c):
        c.line([(0.5, 0.05), (0.5, 0.95)])
        c.line([(0.05, 0.5), (0.95, 0.5)])
        c.oval(0.4, 0.4, 0.6, 0.6, INK)
    drum(m, rng, (0, 0, 0), 13, 3, wood, cap=cap)
    drum(m, rng, (0, 3, 0), 6, 11, pick(v, DARK, RED, BLUE), lambda f: f.ribs(5, vertical=False))
    drum(m, rng, (0, 14, 0), 13, 3, wood, cap=cap)
    return m


def anvil(rng, v):
    iron = pick(v, (84, 86, 98, 255), (104, 84, 72, 255), (70, 76, 84, 255))
    m = Model(18.0)
    solid(m, rng, (0, 0, 0), (12, 4, 10), iron)
    solid(m, rng, (0, 4, 0), (7, 6, 6), iron)
    solid(m, rng, (0, 10, 0), (16, 5, 9), iron, top=lambda t: t.oval(0.4, 0.2, 0.7, 0.8, BLOOD[0], None))
    drum(m, rng, (11, 12.5, 0), 2.5, 7, iron, top_radius=0.5, axis="z", yaw=90.0)
    return m


def engine_block(rng, v):
    iron = pick(v, (96, 100, 108, 255), (118, 90, 72, 255), (86, 100, 94, 255))
    m = Model(24.0)

    def front(f):
        for x in (0.16, 0.44, 0.72):
            f.oval(x, 0.3, x + 0.18, 0.66, DARK)
    solid(m, rng, (0, 0, 0), (22, 11, 14), iron, front, rust=0.9, grime=0.9)
    for x in (-7, 0, 7):
        drum(m, rng, (x, 11, 0), 3, 6, METAL[1], rust=0.8)
    drum(m, rng, (-13, 6, 2), 4.5, 3, RUBBER[1], axis="z", yaw=90.0)
    rod(m, rng, (6, 15, 6), (12, 1.5, 1.5), RUBBER[0], tilt=20.0, yaw=24.0)
    return m


def car_door(rng, v):
    paint = pick(v, RED, (64, 108, 112, 255), GOLD)
    m = Model(24.0)

    def door(f):
        f.poly([(0.0, 1.0), (0.0, 0.3), (0.28, 0.02), (0.96, 0.02), (1.0, 1.0)], paint)
        f.poly([(0.12, 0.44), (0.32, 0.12), (0.9, 0.12), (0.9, 0.44)], GLASS)
        f.line([(0.3, 0.2), (0.5, 0.4), (0.62, 0.16)], BONE)
        f.rect(0.7, 0.56, 0.86, 0.62, METAL[1])
        f.oval(0.2, 0.62, 0.36, 0.8, RUST[0], None)
        f.line([(0.4, 0.5), (0.44, 0.82)], BLOOD[1], 2)
    sheet(m, rng, (0, 0, 0), (24, 24), door)
    sheet(m, rng, (0, 0, -1.6), (24, 24), door)
    return m


def car_seat(rng, v):
    cloth = pick(v, DARK, (120, 80, 60, 255), (96, 90, 120, 255))
    m = Model(16.0)
    solid(m, rng, (0, 0, 0), (14, 6, 15), cloth, grime=0.8)
    solid(m, rng, (0, 6, -6), (14, 18, 4), cloth, lambda f: (f.ribs(3), f.oval(0.3, 0.4, 0.62, 0.66, INK)), tilt=-14.0, grime=0.8)
    solid(m, rng, (0, 24, -11), (8, 5, 4), cloth, tilt=-14.0)
    return m


def wheel_rim(rng, v):
    m = Model(20.0)
    for i, (x, z) in enumerate(((-4, 0), (6, -4))):
        def cap(c, tint=pick(v + i, METAL[1], GOLD, METAL[0])):
            c.oval(0.1, 0.1, 0.9, 0.9, tint)
            for a in ((0.5, 0.14), (0.86, 0.42), (0.72, 0.84), (0.28, 0.84), (0.14, 0.42)):
                c.line([(0.5, 0.5), a], INK, 3)
            c.oval(0.4, 0.4, 0.6, 0.6, DARK)
        drum(m, rng, (x, 7.5, z), 7.5, 4, RUBBER[1], cap=cap, axis="z", yaw=rng.uniform(-30, 30))
    return m


def motorcycle_wreck(rng, v):
    paint = pick(v, RED, GREEN, PURPLE)
    m = Model(36.0)
    wheel(m, rng, (-13, 8, 0), 8, 4)
    wheel(m, rng, (14, 8, 0), 8, 4)
    solid(m, rng, (0, 8, 0), (18, 7, 8), (84, 84, 94, 255), rust=0.9)
    solid(m, rng, (2, 15, 0), (13, 7, 9), paint, lambda f: f.eyes(0.4, 0.2, 0.13), taper=(0.75, 0.7), rust=0.6)
    solid(m, rng, (-9, 14, 0), (12, 3, 7), DARK)
    rod(m, rng, (11, 12, 0), (2.5, 16, 2.5), METAL[1], tilt=-4.0)
    rod(m, rng, (11, 27, 0), (2, 2, 17), DARK)
    drum(m, rng, (13, 22, 4), 3, 3, (238, 214, 120, 255), axis="z")
    return m


def bicycle(rng, v):
    paint = pick(v, BLUE, RED, GREEN)
    m = Model(32.0)

    def side(f):
        for x in (0.2, 0.8):
            f.d.ellipse(f.area(x - 0.19, 0.38, x + 0.19, 1.0), outline=INK, width=4)
            f.d.ellipse(f.area(x - 0.16, 0.43, x + 0.16, 0.95), outline=METAL[1], width=1)
            for a in ((x, 0.4), (x + 0.15, 0.55), (x - 0.15, 0.85)):
                f.line([(x, 0.69), a], METAL[0])
        for line in (((0.2, 0.69), (0.4, 0.34)), ((0.4, 0.34), (0.7, 0.3)), ((0.7, 0.3), (0.8, 0.69)), ((0.4, 0.34), (0.5, 0.74)), ((0.5, 0.74), (0.7, 0.3)), ((0.2, 0.69), (0.5, 0.74))):
            f.line(list(line), paint, 3)
        f.line([(0.34, 0.24), (0.46, 0.24)], INK, 4)
        f.line([(0.7, 0.3), (0.68, 0.1), (0.8, 0.12)], METAL[1], 2)
    sheet(m, rng, (0, 0, 0), (32, 21), side)
    sheet(m, rng, (0, 0, -1.4), (32, 21), side)
    return m


def boat_hull(rng, v):
    paint = pick(v, (72, 112, 130, 255), (146, 74, 52, 255), (110, 110, 92, 255))
    m = Model(48.0)

    def front(f):
        f.rect(0.0, 0.62, 1.0, 0.78, BONE, None)
        f.eyes(0.7, 0.18, 0.07)
        f.oval(0.24, 0.3, 0.34, 0.62, INK)

    def top(t):
        t.rect(0.06, 0.12, 0.94, 0.88, GRIME[0])
        for x in (0.3, 0.6):
            t.rect(x, 0.12, x + 0.1, 0.88, WOOD[1])
    solid(m, rng, (0, 0, 0), (36, 11, 15), paint, front, top, taper=(1.3, 1.35), rust=0.8)
    rod(m, rng, (4, 11, 2), (2, 22, 2), WOOD[1], tilt=22.0, yaw=30.0)
    return m


def doghouse(rng, v):
    paint = pick(v, RED, (110, 104, 130, 255), WOOD[2])
    m = Model(22.0)

    def front(f):
        f.ribs(5)
        f.oval(0.26, 0.28, 0.74, 1.3, INK)
        f.eyes(0.36, 0.52, 0.12)
        f.rect(0.34, 0.1, 0.66, 0.2, BONE)
    solid(m, rng, (0, 0, 0), (20, 16, 18), paint, front, rust=0.2)
    solid(m, rng, (0, 16, 0), (24, 10, 20), DARK, lambda f: f.ribs(4, vertical=False), taper=(0.08, 1.0))
    drum(m, rng, (13, 0, 11), 4, 2.5, METAL[1], cap=lambda c: c.oval(0.2, 0.2, 0.8, 0.8, BLOOD[0]))
    return m


def outhouse(rng, v):
    wood = pick(v, WOOD[1], (110, 100, 78, 255), (96, 106, 112, 255))
    m = Model(22.0)

    def front(f):
        f.ribs(6)
        f.rect(0.18, 0.1, 0.82, 0.98, shade(wood, 0.85))
        f.oval(0.36, 0.2, 0.64, 0.36, INK)
        f.oval(0.45, 0.2, 0.66, 0.32, shade(wood, 0.85), None)
        f.eyes(0.36, 0.44, 0.11)
        f.rect(0.68, 0.56, 0.76, 0.62, METAL[1])
    solid(m, rng, (0, 0, 0), (20, 38, 19), wood, front, side=lambda s: s.ribs(6), rust=0.15)
    solid(m, rng, (0, 38, 1), (23, 4, 23), DARK, tilt=7.0)
    return m


def kiosk(rng, v):
    paint = pick(v, BLUE, GREEN, PINK)
    m = Model(40.0)

    def front(f):
        f.rect(0.1, 0.26, 0.9, 0.66, (34, 50, 60, 255))
        for x in (0.3, 0.5, 0.7):
            f.line([(x, 0.26), (x, 0.66)], paint, 3)
        f.eyes(0.52, 0.36, 0.07)
        for x in (0.14, 0.22, 0.76):
            f.rect(x, 0.48, x + 0.06, 0.65, rng.choice([GOLD, SLIME[0], BLOOD[0]]))
        f.rect(0.2, 0.06, 0.8, 0.18, BONE)
        f.line([(0.26, 0.12), (0.74, 0.12)], RED, 3)
    solid(m, rng, (0, 0, 0), (40, 34, 24), paint, front, rust=0.4)
    solid(m, rng, (0, 12, 14), (32, 2.5, 6), WOOD[0])

    def awning(f):
        for i in range(8):
            if i % 2 == 0:
                f.rect(i / 8, 0.0, (i + 1) / 8, 1.0, RED, None)
    solid(m, rng, (0, 30, 15), (42, 2.5, 9), WHITE, top=awning, tilt=18.0)
    solid(m, rng, (0, 34, 0), (43, 3, 27), DARK)
    return m


def coffin(rng, v):
    wood = pick(v, (92, 56, 40, 255), DARK, (104, 90, 68, 255))
    m = Model(34.0)

    def top(t):
        t.ribs(3, vertical=False)
        t.rect(0.44, 0.18, 0.54, 0.82, GOLD)
        t.rect(0.3, 0.42, 0.7, 0.58, GOLD)
    solid(m, rng, (0, 0, 0), (34, 8, 15), wood, top=top, rust=0.1)
    solid(m, rng, (5, 8, -3), (30, 2, 14), shade(wood, 1.15), top=top, yaw=9.0, tilt=-9.0)
    rod(m, rng, (-14, 5, 9), (9, 2, 2), BONE, yaw=30.0)
    return m


def cross_grave(rng, v):
    wood = pick(v, WOOD[1], METAL[0], (150, 140, 120, 255))
    m = Model(16.0)
    solid(m, rng, (0, 0, 0), (18, 3, 12), GRIME[0], grime=1.0)
    rod(m, rng, (0, 2, -2), (3.5, 24, 3.5), wood, tilt=rng.uniform(-8, 8))
    rod(m, rng, (0, 17, -1.4), (15, 3.5, 3.5), wood, yaw=rng.uniform(-8, 8))
    solid(m, rng, (4, 3, 3), (5, 4, 5), BONE, lambda f: (f.oval(0.12, 0.3, 0.4, 0.66, INK), f.oval(0.6, 0.3, 0.88, 0.66, INK)))
    return m


def skull_totem(rng, v):
    wood = pick(v, (96, 66, 50, 255), (80, 74, 86, 255), (110, 52, 46, 255))
    m = Model(18.0)
    rod(m, rng, (0, 0, 0), (4, 30, 4), wood)

    def skull(f, size=0.2):
        f.eyes(0.16, 0.26, size)
        for x in (0.24, 0.4, 0.56, 0.72):
            f.rect(x, 0.72, x + 0.09, 0.95, INK, None)
    solid(m, rng, (0, 11, 0), (11, 9, 9), BONE, skull, rust=0.1, grime=0.7)
    solid(m, rng, (0, 25, 0), (13, 11, 10), pick(v, BONE, CREAM, FLESH), skull, rust=0.1, grime=0.7, yaw=rng.uniform(-14, 14))
    rod(m, rng, (0, 22, 0), (20, 2.5, 2.5), wood)
    for x in (-8, 8):
        sheet(m, rng, (x, 11, 0), (5, 11), lambda f: (f.line([(0.5, 0.0), (0.5, 0.5)], INK), f.poly([(0.1, 0.5), (0.9, 0.45), (0.6, 1.0)], pick(v, BLOOD[0], PURPLE, GREEN))))
    for x in (-5, 5):
        rod(m, rng, (x, 34, 0), (2.5, 7, 2.5), BONE, tilt=0.0, yaw=0.0)
    return m


def candle_cluster(rng, v):
    wax = pick(v, CREAM, (170, 60, 56, 255), (130, 108, 150, 255))
    m = Model(14.0)
    for x, z, h in ((-4, 1, 9), (1, -3, 13), (4, 3, 6), (-1, 4, 4)):
        drum(m, rng, (x, 0, z), 1.9, h, wax, lambda f: f.line([(0.3, 0.0), (0.34, 0.6)], shade(wax, 1.3), 3), rust=0.05)
    m.fires = [(-4, 9, 1, 2.6), (1, 13, -3, 3.0), (4, 6, 3, 2.2), (-1, 4, 4, 2.0)]
    return m


def tiki_torch(rng, v):
    wood = pick(v, WOOD[1], (90, 70, 66, 255), METAL[2])
    m = Model(8.0)
    rod(m, rng, (0, 0, 0), (2.5, 26, 2.5), wood)
    drum(m, rng, (0, 26, 0), 2.5, 6, pick(v, (150, 100, 50, 255), METAL[0], DARK), top_radius=4)
    m.fires = [(0, 32, 0, 6.0)]
    return m


def generator(rng, v):
    paint = pick(v, GOLD, RED, GREEN)
    m = Model(28.0)

    def front(f):
        for y in (0.3, 0.44, 0.58, 0.72):
            f.line([(0.08, y), (0.4, y)])
        f.oval(0.56, 0.3, 0.7, 0.55, WHITE)
        f.oval(0.76, 0.3, 0.9, 0.55, INK)
        f.oval(0.6, 0.66, 0.68, 0.8, SLIME[1])
    solid(m, rng, (0, 3, 0), (26, 15, 15), paint, front, rust=0.6)
    drum(m, rng, (-6, 18, 0), 3, 7, METAL[2])
    for x in (-13, 13):
        rod(m, rng, (x, 0, 7.5), (2, 22, 2), METAL[2])
        rod(m, rng, (x, 0, -7.5), (2, 22, 2), METAL[2])
        rod(m, rng, (x, 21, 0), (2, 2, 17), METAL[2])
    return m


def transformer_box(rng, v):
    paint = pick(v, (128, 132, 120, 255), (96, 108, 130, 255), (140, 112, 90, 255))
    m = Model(24.0)

    def front(f):
        f.poly([(0.5, 0.16), (0.74, 0.58), (0.26, 0.58)], GOLD)
        f.line([(0.54, 0.26), (0.45, 0.42), (0.55, 0.42), (0.46, 0.54)], INK, 2)
        f.line([(0.5, 0.64), (0.5, 0.96)])
    solid(m, rng, (0, 0, 0), (24, 26, 15), paint, front, rust=0.6)
    for x in (-7, 0, 7):
        drum(m, rng, (x, 26, 0), 2, 6, (160, 100, 70, 255), lambda f: f.ribs(3, vertical=False))
    return m


def hydrant(rng, v):
    paint = pick(v, RED, GOLD, BLUE)
    m = Model(12.0)
    drum(m, rng, (0, 0, 0), 5.5, 2.5, paint)
    drum(m, rng, (0, 2.5, 0), 4, 13, paint, lambda f: f.eyes(0.1, 0.3, 0.09), rust=0.7)
    drum(m, rng, (0, 15.5, 0), 5, 2, paint)
    drum(m, rng, (0, 17.5, 0), 4, 4, paint, top_radius=1)
    drum(m, rng, (0, 10, 0), 2.2, 13, METAL[1], axis="z", yaw=90.0)
    return m


def bollard(rng, v):
    paint = pick(v, GOLD, WHITE, DARK)
    m = Model(8.0)

    def side(f):
        for y in (0.18, 0.5):
            f.rect(0.0, y, 1.0, y + 0.16, pick(v, INK, RED, WHITE), None)
    drum(m, rng, (0, 0, 0), 3.5, 17, paint, side, rust=0.5)
    drum(m, rng, (0, 17, 0), 4, 3, METAL[1], top_radius=1)
    return m


def cauldron(rng, v):
    iron = pick(v, (62, 60, 72, 255), (84, 62, 52, 255), (60, 76, 70, 255))
    brew = pick(v, SLIME[1], BLOOD[1], (170, 80, 200, 255))
    m = Model(22.0)
    legs(m, rng, 16, 16, 4, INK, 3)

    def cap(c):
        c.oval(0.1, 0.1, 0.9, 0.9, brew)
        c.oval(0.28, 0.34, 0.46, 0.52, shade(brew, 1.4))
        c.oval(0.56, 0.5, 0.74, 0.68, BONE)
    drum(m, rng, (0, 4, 0), 7.5, 5, iron, top_radius=11)
    drum(m, rng, (0, 9, 0), 11, 7, iron, lambda f: f.eyes(0.1, 0.18, 0.06), cap, top_radius=9.5)
    rod(m, rng, (5, 14, 0), (2, 15, 2), WOOD[1], tilt=0.0, yaw=0.0)
    m.fires = [(0, 0, 9, 4.0)]
    return m


def meat_rack(rng, v):
    iron = pick(v, METAL[2], WOOD[1], (96, 60, 52, 255))
    m = Model(30.0)
    for x in (-14, 14):
        rod(m, rng, (x, 0, 0), (3, 30, 3), iron)
        rod(m, rng, (x, 0, 0), (4, 2, 14), iron)
    rod(m, rng, (0, 28, 0), (31, 2.5, 2.5), iron)

    def meat(f):
        f.line([(0.5, 0.0), (0.5, 0.2)], METAL[1], 2)
        f.poly([(0.3, 0.2), (0.75, 0.3), (0.9, 0.65), (0.6, 0.98), (0.2, 0.8), (0.12, 0.45)], (160, 56, 62, 255))
        f.line([(0.34, 0.36), (0.68, 0.7)], BONE, 3)
        f.oval(0.3, 0.6, 0.45, 0.74, BONE, None)
    for x in (-8, 1, 9):
        sheet(m, rng, (x, 10 + rng.uniform(-2, 2), 0), (8, 19), meat, yaw=rng.uniform(-30, 30))
    return m


def cage(rng, v):
    iron = pick(v, METAL[0], (150, 90, 60, 255), (96, 100, 130, 255))
    m = Model(22.0)

    def bars(f):
        for i in range(7):
            f.rect(i / 6.4, 0.0, i / 6.4 + 0.05, 1.0, iron)
        f.rect(0.0, 0.0, 1.0, 0.08, iron)
        f.rect(0.0, 0.9, 1.0, 1.0, iron)
    for yaw, at in ((0.0, (0, 2, 9)), (0.0, (0, 2, -9)), (90.0, (10, 2, 0)), (90.0, (-10, 2, 0))):
        sheet(m, rng, at, (20 if yaw == 0.0 else 18, 22), bars, yaw)
    solid(m, rng, (0, 0, 0), (22, 3, 20), DARK)
    solid(m, rng, (0, 23, 0), (22, 3, 20), DARK)
    solid(m, rng, (0, 3, 0), (9, 8, 8), pick(v, BONE, FLESH, GREEN), lambda f: f.eyes(0.16, 0.24, 0.22))
    return m


def rocking_horse(rng, v):
    paint = pick(v, (150, 100, 66, 255), WHITE, PINK)
    m = Model(26.0)
    for z in (-5, 5):
        rod(m, rng, (0, 0, z), (26, 2.5, 2), RED)
        for x in (-6, 6):
            rod(m, rng, (x, 2, z), (2.5, 8, 2.5), paint)
    solid(m, rng, (0, 9, 0), (18, 8, 10), paint, lambda f: f.oval(0.3, 0.2, 0.6, 0.8, BLOOD[0], None))
    solid(m, rng, (9, 15, 0), (5, 12, 6), paint, tilt=0.0)
    solid(m, rng, (13, 24, 0), (11, 7, 7), paint, lambda f: f.eyes(0.2, 0.14, 0.2))
    rod(m, rng, (7, 24, 0), (2, 6, 7), DARK)
    return m


def teddy_giant(rng, v):
    fur = pick(v, (150, 104, 66, 255), PINK, (110, 110, 130, 255))
    m = Model(24.0)
    solid(m, rng, (0, 3, 0), (15, 15, 11), fur, lambda f: (f.line([(0.5, 0.1), (0.46, 0.9)]), f.oval(0.6, 0.4, 0.84, 0.72, CREAM)), grime=0.8, rust=0.05)

    def face(f):
        f.oval(0.16, 0.24, 0.42, 0.52, INK)
        f.d.line([f.w * 0.6, f.h * 0.26, f.w * 0.82, f.h * 0.48], fill=INK, width=2)
        f.d.line([f.w * 0.82, f.h * 0.26, f.w * 0.6, f.h * 0.48], fill=INK, width=2)
        f.oval(0.3, 0.52, 0.72, 0.9, CREAM)
        f.line([(0.36, 0.76), (0.66, 0.74)], BLOOD[1], 2)
    solid(m, rng, (0, 18, 0), (14, 12, 11), fur, face, grime=0.7, rust=0.05)
    for x in (-6, 6):
        solid(m, rng, (x, 30, 0), (5, 5, 3), fur)
        solid(m, rng, (x * 1.2, 0, 7), (7, 5, 10), fur, lambda f: f.oval(0.2, 0.2, 0.8, 0.8, CREAM), yaw=x * 3)
        solid(m, rng, (x * 1.7, 7, 1), (5, 11, 6), fur, tilt=0.0)
    return m


def mannequin_torso(rng, v):
    skin = pick(v, FLESH, BONE, (140, 150, 160, 255))
    m = Model(14.0)
    drum(m, rng, (0, 0, 0), 6, 2, METAL[2])
    rod(m, rng, (0, 2, 0), (2, 12, 2), METAL[1])
    solid(m, rng, (0, 14, 0), (8, 8, 6), skin, taper=(1.4, 1.1), rust=0.05, grime=0.6)
    solid(m, rng, (0, 22, 0), (12, 8, 7), skin, lambda f: (f.line([(0.5, 0.0), (0.5, 1.0)]), f.oval(0.56, 0.3, 0.8, 0.7, BLOOD[0])), taper=(0.7, 0.9), rust=0.05, grime=0.6)
    drum(m, rng, (0, 30, 0), 1.8, 3, shade(skin, 0.8))
    return m


def aquarium(rng, v):
    water = pick(v, (70, 130, 90, 255), (70, 104, 150, 255), (120, 110, 60, 255))
    m = Model(28.0)

    def glass(f):
        f.rect(0.04, 0.12, 0.96, 0.94, water)
        f.poly([(0.52, 0.4), (0.74, 0.3), (0.86, 0.46), (0.74, 0.6)], pick(v, ORANGE, BONE, PINK))
        f.oval(0.74, 0.38, 0.79, 0.46, INK)
        f.eyes(0.14, 0.45, 0.08)
        f.line([(0.3, 0.94), (0.34, 0.6), (0.28, 0.4)], SLIME[1], 3)
        f.line([(0.1, 0.8), (0.26, 0.2)], SHINE, 2)
    solid(m, rng, (0, 0, 0), (28, 9, 14), DARK)
    solid(m, rng, (0, 9, 0), (26, 15, 12), shade(water, 1.2), glass, side=glass, rust=0.0, grime=0.1)
    solid(m, rng, (0, 24, 0), (28, 2.5, 14), METAL[2])
    return m


def server_rack(rng, v):
    color = pick(v, DARK, (70, 78, 96, 255), (96, 92, 88, 255))
    m = Model(17.0)

    def front(f):
        for i in range(8):
            y = 0.05 + i * 0.115
            f.rect(0.08, y, 0.92, y + 0.09, shade(color, 1.3))
            for x in (0.14, 0.24):
                f.oval(x, y + 0.02, x + 0.06, y + 0.07, rng.choice([SLIME[1], BLOOD[1], GOLD]), None)
        for _ in range(5):
            x = rng.uniform(0.35, 0.9)
            f.line([(x, rng.uniform(0.1, 0.5)), (x + rng.uniform(-0.2, 0.1), rng.uniform(0.6, 1.0))], rng.choice([RED, BLUE, GOLD]), 2)
    solid(m, rng, (0, 0, 0), (17, 38, 14), color, front, rust=0.3)
    return m


def satellite_dish(rng, v):
    plate = pick(v, WHITE, METAL[1], (170, 120, 90, 255))
    m = Model(26.0)
    solid(m, rng, (0, 0, -4), (12, 3, 10), DARK)
    rod(m, rng, (0, 3, -4), (3, 12, 3), METAL[2])

    def dish(f):
        f.oval(0.02, 0.02, 0.98, 0.98, plate)
        f.oval(0.16, 0.16, 0.84, 0.84, shade(plate, 0.82))
        f.eyes(0.28, 0.32, 0.13)
        f.oval(0.2, 0.62, 0.4, 0.8, RUST[0], None)
    sheet(m, rng, (0, 9, 0), (26, 24), dish, yaw=rng.uniform(-30, 30))
    rod(m, rng, (0, 19, 6), (1.5, 1.5, 12), METAL[0])
    drum(m, rng, (0, 19.5, 12), 2, 3, RED, axis="z")
    return m


def floor_fan(rng, v):
    color = pick(v, METAL[1], BLUE, CREAM)
    m = Model(14.0)
    drum(m, rng, (0, 0, 0), 6, 2, color)
    rod(m, rng, (0, 2, 0), (2, 16, 2), METAL[0])

    def guard(f):
        f.d.ellipse(f.area(0.02, 0.02, 0.98, 0.98), outline=INK, width=3)
        for a in ((0.5, 0.05), (0.95, 0.5), (0.5, 0.95), (0.05, 0.5), (0.82, 0.18), (0.18, 0.82)):
            f.line([(0.5, 0.5), a], METAL[0])
        for blade in (((0.5, 0.5), (0.3, 0.16), (0.6, 0.18)), ((0.5, 0.5), (0.84, 0.56), (0.68, 0.82)), ((0.5, 0.5), (0.16, 0.7), (0.18, 0.4))):
            f.poly(list(blade), color)
        f.oval(0.4, 0.4, 0.6, 0.6, DARK)
    sheet(m, rng, (0, 14, 2), (14, 14), guard)
    drum(m, rng, (0, 21, -1), 3, 5, color, axis="z")
    return m


def sink(rng, v):
    china = pick(v, WHITE, CREAM, (170, 190, 190, 255))
    m = Model(16.0)
    drum(m, rng, (0, 0, -2), 3.5, 15, china, top_radius=2.5)

    def top(t):
        t.oval(0.1, 0.18, 0.9, 0.94, shade(china, 0.8))
        t.oval(0.3, 0.4, 0.7, 0.8, [BLOOD[0], SLIME[0], GRIME[2]][v % 3])
    solid(m, rng, (0, 15, 0), (17, 5, 13), china, top=top, taper=(1.0, 1.0), grime=0.9)
    rod(m, rng, (0, 20, -5), (2, 7, 2), METAL[1])
    rod(m, rng, (0, 26, -3), (2, 2, 6), METAL[1])
    return m


def basket_stack(rng, v):
    color = pick(v, RED, BLUE, GREEN)
    m = Model(18.0)
    for i in range(4):
        side = m.face(mesh_face(rng, 16, 6, color, 5))
        m.box((rng.uniform(-1.5, 1.5), i * 4.4, rng.uniform(-1, 1)), (14, 6, 11), side, side, plain(m, 14, 11, shade(color, 0.6), rng), taper=(1.2, 1.2), yaw=rng.uniform(-10, 10))
    return m


def suitcase_stack(rng, v):
    colors = [(140, 80, 50, 255), (70, 100, 110, 255), (130, 60, 80, 255), (120, 116, 80, 255)]
    m = Model(24.0)
    y = 0.0
    for i, (w, h) in enumerate(((24, 8), (19, 7), (15, 6))):
        color = colors[(v + i) % len(colors)]

        def front(f):
            for x in (0.22, 0.72):
                f.rect(x, 0.0, x + 0.07, 1.0, shade(color, 0.65))
            f.rect(0.4, 0.14, 0.6, 0.34, GOLD)
        solid(m, rng, (rng.uniform(-2, 2), y, 0), (w, h, 13 - i * 2), color, front, yaw=rng.uniform(-12, 12), rust=0.1)
        y += h
    rod(m, rng, (0, y, 0), (7, 2.5, 2), INK)
    return m


def toxic_barrel(rng, v):
    color = pick(v, GOLD, (90, 140, 60, 255), (120, 80, 150, 255))
    glow = pick(v, SLIME[1], (200, 240, 80, 255), (210, 110, 230, 255))
    m = Model(18.0)

    def side(f):
        for y in (0.1, 0.86):
            f.rect(0.0, y, 1.0, y + 0.07, INK, None)
        f.poly([(0.2, 0.34), (0.3, 0.64), (0.1, 0.64)], INK)
        f.oval(0.17, 0.47, 0.23, 0.55, color)
        for x in (0.42, 0.5, 0.7):
            f.poly([(x, 0.0), (x + 0.08, 0.0), (x + 0.05, rng.uniform(0.4, 0.9)), (x + 0.02, 0.5)], glow, None)
    drum(m, rng, (0, 0, 0), 8, 20, color, side, lambda c: c.oval(0.16, 0.16, 0.84, 0.84, glow), rust=0.5)
    drum(m, rng, (4, 0, 8), 8, 0.8, glow, top_radius=5, rust=0.0)
    m.glow = (0, 21, 0, glow)
    return m


def gas_pump(rng, v):
    paint = pick(v, RED, GREEN, ORANGE)
    m = Model(18.0)

    def front(f):
        f.rect(0.14, 0.1, 0.86, 0.38, CREAM)
        f.line([(0.22, 0.24), (0.76, 0.24)], INK, 3)
        f.eyes(0.28, 0.5, 0.17)
    solid(m, rng, (0, 0, 0), (19, 3, 13), DARK)
    solid(m, rng, (0, 3, 0), (14, 30, 10), paint, front, rust=0.7)
    drum(m, rng, (0, 38, 0), 6, 4, CREAM, axis="z", cap=lambda c: c.oval(0.22, 0.22, 0.78, 0.78, paint))
    rod(m, rng, (9, 10, 3), (2, 18, 2), INK, tilt=0.0)
    rod(m, rng, (10, 27, 3), (5, 3, 3), METAL[1])
    return m


def scarecrow(rng, v):
    shirt = pick(v, (120, 70, 60, 255), (80, 96, 76, 255), (90, 76, 110, 255))
    m = Model(26.0)
    rod(m, rng, (0, 0, 0), (2.5, 18, 2.5), WOOD[1])
    solid(m, rng, (0, 15, 0), (12, 14, 6), shirt, lambda f: (f.ribs(3), f.oval(0.18, 0.36, 0.44, 0.62, BLOOD[0])), taper=(0.9, 1.0), grime=0.8)
    for x in (-10, 10):
        rod(m, rng, (x, 24, 0), (11, 3.5, 3.5), shirt)
        sheet(m, rng, (x * 1.65, 20, 0), (5, 8), lambda f: [f.line([(0.5, 0.4), (rng.random(), 1.0)], (198, 172, 84, 255), 2) for _ in range(6)])

    def face(f):
        f.eyes(0.18, 0.28, 0.2)
        f.line([(0.22, 0.74), (0.36, 0.68), (0.5, 0.78), (0.64, 0.68), (0.78, 0.74)], INK, 2)
    solid(m, rng, (0, 29, 0), (11, 11, 9), (170, 140, 90, 255), face, rust=0.05)
    drum(m, rng, (0, 40, 0), 9, 1.5, DARK)
    drum(m, rng, (0, 41.5, 0), 5, 6, DARK, top_radius=3)
    return m


def well(rng, v):
    stone = pick(v, (122, 118, 120, 255), (140, 100, 82, 255), (98, 112, 100, 255))
    m = Model(28.0)

    def side(f):
        for y in (0.33, 0.66):
            f.line([(0.0, y), (1.0, y)])
        for row in range(3):
            for i in range(9):
                x = (i + row * 0.5) / 9
                f.line([(x, row / 3), (x, (row + 1) / 3)])

    def cap(c):
        c.oval(0.16, 0.16, 0.84, 0.84, INK)
        c.oval(0.36, 0.4, 0.5, 0.52, BLOOD[1], None)
        c.oval(0.56, 0.4, 0.7, 0.52, BLOOD[1], None)
    drum(m, rng, (0, 0, 0), 13, 12, stone, side, cap, rust=0.2)
    for x in (-12, 12):
        rod(m, rng, (x, 0, 0), (3, 32, 3), WOOD[1])
    rod(m, rng, (0, 26, 0), (24, 2, 2), METAL[2])
    solid(m, rng, (0, 31, 0), (30, 9, 18), WOOD[2], lambda f: f.ribs(8), taper=(1.0, 0.1))
    return m


def trash_bags(rng, v):
    m = Model(28.0)
    colors = [DARK, (52, 70, 56, 255), (70, 58, 92, 255), (96, 84, 70, 255)]
    for i, (x, z, w) in enumerate(((-8, 0, 13), (6, -3, 15), (2, 7, 11), (-2, -1, 10))):
        color = colors[(v + i) % len(colors)]
        y = 8 if i == 3 else 0

        def front(f, c=color):
            f.line([(0.2, 0.1), (0.4, 0.5), (0.3, 0.86)], shade(c, 1.6), 3)
            if i == 1:
                f.eyes(0.4, 0.34, 0.15)
        solid(m, rng, (x, y, z), (w, w * 0.62, w * 0.8), color, front, taper=(0.62, 0.62), rust=0.05, grime=0.2, yaw=rng.uniform(-30, 30))
        solid(m, rng, (x, y + w * 0.62, z), (3, 3.5, 3), shade(color, 1.4), taper=(1.7, 1.7))
    return m


def egg_clutch(rng, v):
    shell = pick(v, (186, 196, 140, 255), FLESH, (160, 140, 186, 255))
    m = Model(24.0)
    solid(m, rng, (0, 0, 0), (24, 2, 20), SLIME[0], rust=0.0, grime=0.9)
    for x, z, r in ((-7, 0, 5), (3, -4, 6.5), (6, 6, 4), (-2, 6, 3.5)):
        drum(m, rng, (x, 1, z), r * 0.8, r, shell, lambda f: f.line([(0.1, 0.9), (0.16, 0.4), (0.24, 0.6)], BLOOD[0], 2), top_radius=r, rust=0.05)
        drum(m, rng, (x, 1 + r, z), r, r * 0.9, shell, lambda f: f.oval(0.1, 0.2, 0.2, 0.6, shade(shell, 1.25), None), top_radius=r * 0.25, rust=0.05)
    m.glow = (0, 8, 0, SLIME[1])
    return m


def street_lamp_bent(rng, v):
    iron = pick(v, METAL[2], (86, 104, 96, 255), (110, 82, 70, 255))
    m = Model(20.0)
    drum(m, rng, (-6, 0, 0), 4, 3, iron)
    drum(m, rng, (-6, 3, 0), 1.8, 34, iron, rust=0.8)
    rod(m, rng, (0, 36, 0), (14, 2.5, 2.5), iron)
    solid(m, rng, (7, 31, 0), (7, 5, 7), (238, 220, 140, 255), taper=(0.55, 0.55), rust=0.1)
    m.glow = (7, 33, 0, (255, 214, 120, 255))
    return m


def junk_throne(rng, v):
    wood = pick(v, (110, 60, 54, 255), GOLD, PURPLE)
    m = Model(26.0)
    solid(m, rng, (0, 0, 0), (20, 12, 16), METAL[2], rust=0.9)
    solid(m, rng, (0, 12, -6), (18, 22, 4), wood, lambda f: (f.eyes(0.24, 0.18, 0.17), f.ribs(4)))
    for x in (-11, 11):
        solid(m, rng, (x, 8, 0), (4, 12, 16), wood)
        rod(m, rng, (x * 0.75, 34, -6), (2.5, 9, 2.5), METAL[1])
        solid(m, rng, (x, 20, 7), (5, 5, 5), BONE, lambda f: (f.oval(0.12, 0.3, 0.42, 0.66, INK), f.oval(0.58, 0.3, 0.88, 0.66, INK)))
    return m


def junk_totem(rng, v):
    m = Model(22.0)
    y = 0.0
    for i, (w, h) in enumerate(((20, 11), (15, 12), (18, 9), (11, 10))):
        color = rng.choice([RED, BLUE, GREEN, CREAM, METAL[1], WOOD[0]])

        def front(f, level=i):
            if level % 2 == 0:
                f.eyes(0.22, 0.26, 0.17)
            else:
                f.rect(0.15, 0.2, 0.85, 0.8, INK)
                f.line([(0.24, 0.5), (0.4, 0.34), (0.56, 0.66), (0.74, 0.4)], SLIME[1], 2)
        solid(m, rng, (rng.uniform(-2, 2), y, 0), (w, h, w * 0.7), color, front, yaw=rng.uniform(-18, 18), rust=0.6)
        y += h
    rod(m, rng, (0, y, 0), (1.5, 11, 1.5), METAL[1])
    sheet(m, rng, (4, y + 4, 0), (8, 7), lambda f: f.poly([(0.0, 0.0), (1.0, 0.35), (0.0, 0.8)], BLOOD[1]))
    return m


def trash_bin(rng, v):
    paint = pick(v, (76, 132, 78, 255), (66, 104, 150, 255), (156, 108, 44, 255))
    m = Model(28.0)

    def side(f):
        f.ribs(14)
        for y in (0.1, 0.84):
            f.rect(0.0, y, 1.0, y + 0.08, shade(paint, 0.62), None)
        f.eyes(0.08, 0.28, 0.07)
        f.poly([(0.1, 0.62), (0.3, 0.6), (0.28, 0.76), (0.12, 0.77)], INK)
        for x in (0.12, 0.18, 0.24):
            f.poly([(x, 0.61), (x + 0.03, 0.61), (x + 0.015, 0.68)], BONE)

    def cap(c):
        c.oval(0.1, 0.1, 0.9, 0.9, GRIME[0])
        for _ in range(12):
            x, y = rng.uniform(0.14, 0.66), rng.uniform(0.14, 0.66)
            c.oval(x, y, x + 0.2, y + 0.2, rng.choice([BONE, SLIME[1], BLOOD[1], CREAM, (150, 150, 170, 255)]))
    drum(m, rng, (0, 0, 0), 11, 24, paint, side, cap, top_radius=13, rust=0.6)
    drum(m, rng, (0, 23, 0), 13.5, 2.5, METAL[1], cap=cap)
    solid(m, rng, (0, 25, -1), (11, 6, 9), SLIME[0], rust=0.0, grime=0.9, yaw=20.0, taper=(0.5, 0.5))
    solid(m, rng, (7, 25, 4), (6, 5, 6), CREAM, yaw=-30.0, tilt=18.0)
    solid(m, rng, (-15, 4, 6), (3, 22, 17), METAL[0], tilt=0.0, yaw=24.0)
    return m


def stash(rng, v):
    paint = (150, 104, 36, 255)
    m = Model(40.0)

    def front(f):
        f.ribs(5)
        for x in (0.06, 0.88):
            f.rect(x, 0.0, x + 0.06, 1.0, GOLD)
        f.rect(0.4, 0.2, 0.6, 0.56, GOLD)
        f.oval(0.47, 0.3, 0.53, 0.42, INK)
        f.eyes(0.16, 0.24, 0.09)
    solid(m, rng, (0, 5, 0), (36, 20, 23), paint, front, taper=(1.12, 1.12), rust=0.45)
    for x in (-14, 14):
        for z in (-9, 9):
            wheel(m, rng, (x, 3.5, z), 3.5, 3)

    def lid(t):
        t.ribs(5)
        t.rect(0.0, 0.8, 1.0, 1.0, GOLD)
    if v == 0:
        solid(m, rng, (0, 25, 0), (42, 5, 28), shade(paint, 1.1), top=lid, taper=(0.9, 0.7))
    else:
        solid(m, rng, (0, 29, -17), (42, 3, 26), shade(paint, 1.1), top=lid, tilt=-72.0)

        def gold(t):
            for _ in range(40):
                x, y = rng.uniform(0.02, 0.86), rng.uniform(0.02, 0.8)
                t.oval(x, y, x + 0.12, y + 0.18, rng.choice([GOLD, (255, 222, 90, 255), (150, 96, 36, 255)]))
        solid(m, rng, (0, 22, 0), (36, 5, 22), GOLD, top=gold, taper=(0.8, 0.8))
        m.glow = (0, 30, 0, (255, 214, 80, 255))
    return m


def poop_pile(rng, v):
    base = pick(v, (122, 70, 32, 255), (146, 92, 38, 255), (110, 62, 40, 255))
    m = Model(34.0)
    y = 0.0
    for i, (r, h) in enumerate(((17, 7), (13, 6.5), (9.5, 6), (6, 5.5))):
        def side(f, level=i):
            f.line([(0.0, 0.7), (0.3, 0.45), (0.65, 0.75), (1.0, 0.5)], shade(base, 0.62), 3)
            f.line([(0.05, 0.2), (0.2, 0.16)], shade(base, 1.6), 3)
            if level == 1:
                f.eyes(0.1, 0.2, 0.08)
        drum(m, rng, (rng.uniform(-1.2, 1.2), y, rng.uniform(-1.2, 1.2)), r, h, base, side, top_radius=r * 0.82, rust=0.0)
        y += h * 0.94
    drum(m, rng, (1.5, y, 0), 3.6, 6, shade(base, 1.1), top_radius=0.4, rust=0.0)
    return m


NEW = [washing_machine, gas_stove, microwave, radiator, crt_monitor, pc_tower, arcade_cabinet, vending_machine, phone_booth, safe, piano,
       wardrobe, armchair, office_chair, table, stool, bed_frame, bookshelf, grandfather_clock, mirror_stand, gas_cylinder, propane_tank,
       water_tank, pipe_stack, brick_pile, concrete_block, road_barrier, sandbags, jerrycan, paint_cans, cable_spool, anvil, engine_block,
       car_door, car_seat, wheel_rim, motorcycle_wreck, bicycle, boat_hull, doghouse, outhouse, kiosk, coffin, cross_grave, skull_totem,
       candle_cluster, tiki_torch, generator, transformer_box, hydrant, bollard, cauldron, meat_rack, cage, rocking_horse, teddy_giant,
       mannequin_torso, aquarium, server_rack, satellite_dish, floor_fan, sink, basket_stack, suitcase_stack, toxic_barrel, gas_pump,
       scarecrow, well, trash_bags, egg_clutch, street_lamp_bent, junk_throne, junk_totem]

SPECIAL = [trash_bin, stash, poop_pile]


def slab_debris(rng, v):
    stone = pick(v, (112, 108, 112, 255), (96, 100, 116, 255), (118, 104, 92, 255))
    m = Model(24.0)
    for i in range(1 + v):
        solid(m, rng, (rng.uniform(-6, 6), 0, rng.uniform(-6, 6)), (rng.uniform(9, 16), rng.uniform(1.2, 2.6), rng.uniform(7, 13)), stone, top=lambda t: t.line([(0.1, rng.random()), (0.5, 0.5), (0.9, rng.random())]), yaw=rng.uniform(0, 90), tilt=rng.uniform(-6, 6), rust=0.1, grime=0.8)
    return m


def rubble_debris(rng, v):
    stone = pick(v, (104, 100, 110, 255), (128, 86, 70, 255), (92, 96, 90, 255))
    m = Model(18.0)
    for _ in range(7):
        s = rng.uniform(1.6, 4.4)
        solid(m, rng, (rng.uniform(-8, 8), 0, rng.uniform(-6, 6)), (s, s * rng.uniform(0.5, 0.9), s), shade(stone, rng.uniform(0.8, 1.2)), taper=(0.6, 0.6), yaw=rng.uniform(0, 90), rust=0.05)
    return m


def plank_debris(rng, v):
    wood = pick(v, WOOD[0], WOOD[1], (110, 100, 82, 255))
    m = Model(24.0)
    for _ in range(2 + v % 2):
        solid(m, rng, (rng.uniform(-3, 3), rng.uniform(0, 1), rng.uniform(-5, 5)), (rng.uniform(14, 22), 1.4, 3.2), wood, top=lambda t: t.ribs(3, vertical=False), yaw=rng.uniform(-50, 50), rust=0.05)
    return m


def can_debris(rng, v):
    m = Model(12.0)
    for _ in range(3):
        color = rng.choice([RED, METAL[1], BLUE, GREEN, GOLD])
        drum(m, rng, (rng.uniform(-5, 5), 1.8, rng.uniform(-4, 4)), 1.8, 4.5, color, axis="z", yaw=rng.uniform(0, 180))
    return m


def bottle_debris(rng, v):
    m = Model(12.0)
    glass = pick(v, (70, 130, 80, 255), (130, 90, 50, 255), (110, 150, 170, 255))
    for i in range(2):
        x, z = rng.uniform(-4, 4), rng.uniform(-3, 3)
        if i == 0:
            drum(m, rng, (x, 0, z), 1.7, 5.5, glass, rust=0.0)
            drum(m, rng, (x, 5.5, z), 0.8, 2.6, glass, rust=0.0)
        else:
            drum(m, rng, (x, 1.7, z + 3), 1.7, 6, glass, axis="z", yaw=rng.uniform(0, 180), rust=0.0)
    return m


def manhole_debris(rng, v):
    iron = pick(v, (84, 78, 86, 255), (110, 76, 56, 255), (76, 88, 92, 255))
    m = Model(24.0)

    def cap(c):
        c.oval(0.08, 0.08, 0.92, 0.92, shade(iron, 1.15))
        for t in (0.3, 0.5, 0.7):
            c.line([(0.2, t), (0.8, t)], INK, 2)
        if v == 2:
            c.eyes(0.28, 0.36, 0.16)
    drum(m, rng, (0, 0, 0), 12, 1.6, iron, cap=cap, rust=0.8)
    return m


def cardboard_debris(rng, v):
    paper = pick(v, (150, 118, 80, 255), (132, 108, 86, 255), (160, 134, 96, 255))
    m = Model(20.0)
    solid(m, rng, (0, 0, 0), (17, 1.0, 12), paper, top=lambda t: (t.line([(0.5, 0.0), (0.5, 1.0)]), t.rect(0.12, 0.3, 0.34, 0.5, RED)), yaw=rng.uniform(-40, 40), grime=0.8)
    solid(m, rng, (7, 0, 5), (8, 5, 7), paper, yaw=rng.uniform(-40, 40), tilt=14.0, grime=0.8)
    return m


def curb_debris(rng, v):
    stone = pick(v, (122, 120, 116, 255), (140, 112, 52, 255), (108, 110, 126, 255))
    m = Model(30.0)
    for i in range(3):
        solid(m, rng, (-10 + i * 10.4, 0, rng.uniform(-1.4, 1.4)), (9.6, 3.4, 4.6), stone if i % 2 == 0 else shade(stone, 0.8), yaw=rng.uniform(-9, 9), grime=0.7)
    return m


DEBRIS = [slab_debris, rubble_debris, plank_debris, can_debris, bottle_debris, manhole_debris, cardboard_debris, curb_debris]
