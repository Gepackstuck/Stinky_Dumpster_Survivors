"""Герои Paint-стиля (кроме бомжа Васи, он в chars.py): один параметрический человечек (3 вида: бок влево, спина, фас) + голова, головной убор,
предмет на спине и в руке по описанию из docs/HERO_DETAILS.md. Герои нарисованы БОСЫМИ: ботинки покупаются в Ларьке и надеваются поверх."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from chars import B, Ln, Pl, R, sh
from sprites import (BLACK, BLUE, BROWN, CYAN, DGREEN, DGREY, DPINK, DPURPLE, GREEN, GREY, PINK, PURPLE, RED, SKIN, WHITE, YELLOW, eye, finish, new_img, paint, px,
                     shade, union)

W, H = 48, 56
CX = 24
FOOT = 51
DBROWN = (70, 38, 16)
ORANGE = (255, 122, 0)
DORANGE = (150, 60, 0)
FUR = (150, 150, 158)

SPECS = {
    "clerk": dict(coat=WHITE, coat_d=GREY, pants=DGREY, tie=RED, hat=None, hair=(60, 40, 30), glasses=True, back=None, hand="mug", head_r=9, tw=9),
    "janitor": dict(coat=ORANGE, coat_d=DORANGE, pants=DGREY, hat="cap", hat_c=GREY, stache=GREY, back="broom", hand=None, head_r=9, tw=10),
    "uncle_vitya": dict(coat=WHITE, coat_d=GREY, pants=BLUE, belly=True, hat=None, hair=GREY, nose=True, stache=DBROWN, hand="bottle", head_r=9, tw=13),
    "blogger": dict(coat=PURPLE, coat_d=DPURPLE, pants=DGREY, hat="halo", hair=PINK, skin=(150, 210, 140), hand="phone", head_r=9, tw=9),
    "granny": dict(coat=PINK, coat_d=DPINK, pants=DPINK, hat="babushka", hat_c=YELLOW, glasses=True, hand="cane", back="hump", head_r=9, tw=11),
    "courier": dict(coat=GREEN, coat_d=DGREEN, pants=DGREY, hat="cap", hat_c=GREEN, back="box", head_r=9, tw=9),
    "pigeon": dict(coat=FUR, coat_d=DGREY, pants=PINK, head="pigeon", skin=FUR, back="wings", head_r=9, tw=10),
    "punk": dict(coat=DGREY, coat_d=BLACK, pants=BLACK, head="rat", skin=FUR, hat="mohawk", hat_c=GREEN, back="tail", head_r=8, tw=8),
    "shawarma": dict(coat=WHITE, coat_d=GREY, pants=DGREY, hat="chef", stache=BLACK, hand="spit", nose=True, head_r=9, tw=11, belly=True),
    "guard": dict(coat=BLUE, coat_d=(12, 12, 150), pants=BLUE, hat="cap", hat_c=BLUE, stache=BLACK, hand="baton", head_r=9, tw=10),
    "student": dict(coat=PURPLE, coat_d=DPURPLE, pants=DGREY, hat=None, hair=BROWN, back="pack", hand="can", head_r=9, tw=8),
    "plumber": dict(coat=BLUE, coat_d=(12, 12, 150), pants=BLUE, hat="cap", hat_c=RED, stache=BLACK, hand="wrench", head_r=9, tw=11),
    "dacha": dict(coat=PINK, coat_d=DPINK, pants=WHITE, hat="straw", hat_c=YELLOW, hand="bucket", head_r=9, tw=10),
    "skater": dict(coat=YELLOW, coat_d=(190, 190, 0), pants=DGREY, hat="visor", hat_c=RED, hand="board", head_r=9, tw=8),
    "gopnik_jock": dict(coat=BLUE, coat_d=(12, 12, 150), pants=BLACK, hat="cap", hat_c=GREY, hand="kettle", head_r=7, tw=13, arms_big=True),
    "squid": dict(coat=BLUE, coat_d=(12, 12, 150), pants=BLACK, head="squid", skin=PINK, hat="cap", hat_c=RED, hand="cig", head_r=10, tw=9),
    "cat": dict(coat=FUR, coat_d=DGREY, pants=DGREY, head="cat", skin=FUR, back="tail", hand="fish", head_r=9, tw=9),
}


def _hat(spec, w, h, cx, hy, hr, view, hx, bob):
    """Головные уборы: список (маска, цвет, тень)."""
    st = spec.get("hat")
    c = spec.get("hat_c", GREY)
    L = []
    top = hy - hr
    if st in ("cap", "visor"):
        dome = sh(B(w, h, cx, top + 3, hr + 1, 4.5, 301, 0.5, 12), hx, bob)
        L.append((dome, c, True))
        if view == "front":
            L.append((sh(Pl(w, h, [(cx - hr, top + 5), (cx + hr, top + 5), (cx + hr - 1, top + 8), (cx - hr + 1, top + 8)]), hx, bob), c if st == "visor" else DGREY, False))
        elif view == "side":
            L.append((sh(Pl(w, h, [(cx - hr + 1, top + 5), (cx - hr - 6, top + 7), (cx - hr + 1, top + 9)]), hx, bob), DGREY, False))
    elif st == "ushanka":
        L.append((sh(B(w, h, cx, top + 3, hr + 2, 5, 302, 0.5, 12), hx, bob), GREY, True))
    elif st == "babushka":
        L.append((sh(B(w, h, cx, top + 4, hr + 2, 6, 303, 0.5, 12), hx, bob), c, True))
        L.append((sh(B(w, h, cx + (hr if view != "side" else hr - 1), top + 9, 2, 3, 304, 0.2, 8), hx, bob), c, False))
    elif st == "chef":
        L.append((sh(R(w, h, cx - hr + 1, top - 7, cx + hr - 1, top + 3), hx, bob), WHITE, True))
        L.append((sh(B(w, h, cx, top - 7, hr, 3, 305, 0.4, 10), hx, bob), WHITE, False))
    elif st == "mohawk":
        for k in range(5):
            x = cx - 4 + k * 2
            L.append((sh(Pl(w, h, [(x - 1, top + 3), (x + 2, top + 3), (x + 0.5, top - 6 + (k % 2) * 2)]), hx, bob), c, False))
    elif st == "straw":
        L.append((sh(B(w, h, cx, top + 3, hr + 7, 3, 306, 0.5, 14), hx, bob), c, True))
        L.append((sh(B(w, h, cx, top, hr, 4, 307, 0.4, 10), hx, bob), c, True))
        L.append((sh(B(w, h, cx + hr + 3, top + 2, 2, 2, 308, 0.2, 8), hx, bob), RED, False))
    elif st == "halo":
        L.append((sh(B(w, h, cx, top - 3, hr + 3, 2.2, 309, 0.2, 14), hx, bob), WHITE, False))
    if spec.get("hair") and st not in ("cap", "visor", "chef", "straw", "babushka"):
        L.append((sh(B(w, h, cx, top + 3, hr + 0.5, 4, 310, 0.8, 12), hx, bob), spec["hair"], True))
    return L


def _head(spec, w, h, cx, hy, hr, view, hx, bob, blink, mouth, look):
    img_layers = []
    skin = spec.get("skin", SKIN)
    kind = spec.get("head")
    hxp, hyp = cx + hx, hy + bob
    base = B(w, h, hxp, hyp, hr, hr + 1, 311, 0.7, 14)
    img_layers.append((base, skin, True))
    extra = []
    if kind == "cat":
        for sx in (-1, 1):
            extra.append((Pl(w, h, [(hxp + sx * (hr - 1), hyp - hr + 1), (hxp + sx * (hr + 3), hyp - hr - 6), (hxp + sx * 1, hyp - hr - 1)]), skin))
    elif kind == "rat":
        for sx in (-1, 1):
            extra.append((B(w, h, hxp + sx * (hr + 1), hyp - hr + 1, 3.5, 4, 312, 0.2, 10), PINK))
    elif kind == "squid":
        for k in range(5):
            extra.append((Ln(w, h, [(hxp - 8 + k * 4, hyp + hr - 1), (hxp - 8 + k * 4 + (1 if k % 2 else -1), hyp + hr + 7)], 2), DPINK))
    elif kind == "pigeon":
        extra.append((Pl(w, h, [(hxp - hr + 1, hyp), (hxp - hr - 5, hyp + 2), (hxp - hr + 1, hyp + 4)]) if view == "side" else Pl(w, h, [(hxp - 2, hyp + 1), (hxp + 2, hyp + 1), (hxp, hyp + 7)]), YELLOW))
    return img_layers, extra


def _item(kind, w, h, x, y, bob, view):
    """Предмет в руке (x, y - кисть). Возвращает список (маска, цвет)."""
    y += bob
    if kind == "mug":
        return [(R(w, h, x - 2, y - 6, x + 2, y - 1), WHITE), (R(w, h, x - 1, y - 6, x + 1, y - 5), GREEN)]
    if kind == "bottle":
        return [(R(w, h, x - 1, y - 8, x + 2, y - 1), CYAN), (R(w, h, x, y - 11, x + 1, y - 8), CYAN)]
    if kind == "phone":
        return [(R(w, h, x - 2, y - 9, x + 3, y - 2), BLACK), (R(w, h, x - 1, y - 8, x + 2, y - 3), PINK)]
    if kind == "cane":
        return [(Ln(w, h, [(x, y - 10), (x, y + 8)], 1), BROWN), (Ln(w, h, [(x, y - 10), (x + 3, y - 12)], 1), BROWN)]
    if kind == "spit":
        return [(R(w, h, x - 3, y - 14, x + 3, y - 2), BROWN), (Ln(w, h, [(x, y - 16), (x, y)], 1), GREY)]
    if kind == "baton":
        return [(Ln(w, h, [(x, y), (x + 1, y + 9)], 2), BLACK)]
    if kind == "can":
        return [(R(w, h, x - 2, y - 6, x + 2, y - 1), CYAN), (R(w, h, x - 2, y - 4, x + 2, y - 3), RED)]
    if kind == "wrench":
        return [(Ln(w, h, [(x, y - 10), (x, y + 2)], 2), GREY), (R(w, h, x - 2, y - 13, x + 2, y - 10), GREY)]
    if kind == "bucket":
        return [(R(w, h, x - 4, y, x + 4, y + 7), GREY), (R(w, h, x - 4, y, x + 4, y + 1), BROWN)]
    if kind == "board":
        return [(R(w, h, x - 1, y - 12, x + 2, y + 6), BROWN), (R(w, h, x - 1, y - 10, x + 2, y - 8), PINK)]
    if kind == "kettle":
        return [(B(w, h, x, y + 1, 4, 4, 321, 0.3, 8), BLACK), (R(w, h, x - 2, y - 4, x + 2, y - 3), GREY)]
    if kind == "cig":
        return []
    if kind == "fish":
        return [(Ln(w, h, [(x, y - 5), (x + 6, y - 5)], 1), WHITE), (Pl(w, h, [(x + 6, y - 7), (x + 9, y - 5), (x + 6, y - 3)]), WHITE)]
    return []


def _back(kind, w, h, cx, y0, bob, view, tw):
    """Предмет на спине / части тела сзади. Рисуется ПОД телом (кроме вида сзади - поверх)."""
    y0 += bob
    if kind == "box":
        return [(R(w, h, cx - tw - 1, y0 - 5, cx + tw + 1, y0 + 12), YELLOW), (R(w, h, cx - tw - 1, y0 - 1, cx + tw + 1, y0), PINK)]
    if kind == "pack":
        return [(R(w, h, cx - tw + 1, y0 - 2, cx + tw - 1, y0 + 13), RED)]
    if kind == "hump":
        return [(B(w, h, cx, y0 - 1, tw - 1, 6, 331, 0.5, 10), PINK)]
    if kind == "broom":
        return [(Ln(w, h, [(cx + tw, y0 - 8), (cx + tw + 2, y0 + 20)], 2), BROWN), (R(w, h, cx + tw - 1, y0 + 18, cx + tw + 5, y0 + 23), YELLOW)]
    if kind == "wings":
        return [(Pl(w, h, [(cx - tw, y0 + 1), (cx - tw - 6, y0 + 10), (cx - tw + 2, y0 + 12)]), DGREY), (Pl(w, h, [(cx + tw, y0 + 1), (cx + tw + 6, y0 + 10), (cx + tw - 2, y0 + 12)]), DGREY)]
    if kind == "tail":
        return [(Ln(w, h, [(cx + tw - 2, y0 + 12), (cx + tw + 6, y0 + 14), (cx + tw + 8, y0 + 6)], 2), PINK)]
    return []


def render(spec, view, pose):
    w, h = W, H
    cx = CX
    bob = pose.get("bob", 0)
    ll, lr = pose.get("ll", 0), pose.get("lr", 0)
    al, ar = pose.get("al", 0), pose.get("ar", 0)
    sa, sb = pose.get("sa", 0), pose.get("sb", 0)
    la, lb = pose.get("la", 0), pose.get("lb", 0)
    hx = pose.get("hx", 0)
    blink = pose.get("blink", False)
    mouth = pose.get("mouth", 0)
    look = pose.get("look", 0)
    tw = spec.get("tw", 9)
    hr = spec.get("head_r", 7)
    hy = 21
    img = new_img(w, h)
    layers = []   # (mask, color, shade?)
    side = view == "side"
    sw = (tw - 2) if side else tw
    # ноги (босые)
    if side:
        legs = [R(w, h, cx - 3 + sa, 44 - la, cx + 1 + sa, 50 - la), R(w, h, cx - 3 + sb, 44 - lb, cx + 1 + sb, 50 - lb)]
        feet = [R(w, h, cx - 6 + sa, 49 - la, cx + 1 + sa, 51 - la), R(w, h, cx - 6 + sb, 49 - lb, cx + 1 + sb, 51 - lb)]
        order = [(legs[1], feet[1]), (legs[0], feet[0])]
    else:
        legs = [R(w, h, cx - 6, 44 - ll, cx - 2, 50 - ll), R(w, h, cx + 2, 44 - lr, cx + 6, 50 - lr)]
        feet = [R(w, h, cx - 7, 49 - ll, cx - 1, 51 - ll), R(w, h, cx + 1, 49 - lr, cx + 7, 51 - lr)]
        order = [(legs[0], feet[0]), (legs[1], feet[1])]
    sil = new_img(w, h)
    sil_mask = None
    masks = []
    for lg, ft in order:
        layers.append((lg, spec["pants"], False))
        layers.append((ft, SKIN, False))
        masks += [lg, ft]
    bk = _back(spec.get("back"), w, h, cx, 30, bob, view, tw)
    if view != "back":
        for m, c in bk:
            layers.append((m, c, False)); masks.append(m)
    # торс
    y0 = 29
    belly = spec.get("belly")
    torso = sh(Pl(w, h, [(cx - sw, y0), (cx + sw, y0), (cx + sw + (3 if belly else 2), 45), (cx - sw - (3 if belly else 2), 45)]), 0, bob)
    layers.append((torso, spec["coat"], True)); masks.append(torso)
    if view == "front" and spec.get("tie"):
        t = sh(Pl(w, h, [(cx - 1, y0 + 1), (cx + 2, y0 + 1), (cx + 2, y0 + 12), (cx, y0 + 14), (cx - 1, y0 + 12)]), 0, bob)
        layers.append((t, spec["tie"], False))
    if view == "front":
        layers.append((sh(R(w, h, cx - sw, 41, cx + sw, 42), 0, bob), BROWN, False))
    # руки
    big = 6 if spec.get("arms_big") else 4
    if side:
        arm = sh(Ln(w, h, [(cx - 1, y0 + 2), (cx - 3 + pose.get("arm", 0), y0 + 13)], big), 0, bob)
        layers.append((arm, spec["coat"], False)); masks.append(arm)
        hand_pos = (cx - 3 + pose.get("arm", 0), y0 + 14)
        hand_m = sh(B(w, h, hand_pos[0], hand_pos[1], 2.5, 2.5, 341, 0.3, 8), 0, bob)
    else:
        a1 = sh(Ln(w, h, [(cx - sw, y0 + 2), (cx - sw - 4, y0 + 13 + al)], big), 0, bob)
        a2 = sh(Ln(w, h, [(cx + sw, y0 + 2), (cx + sw + 4, y0 + 13 + ar)], big), 0, bob)
        for a in (a1, a2):
            layers.append((a, spec["coat"], False)); masks.append(a)
        hand_pos = (cx + sw + 4 if view == "front" else cx - sw - 4, y0 + 14 + (ar if view == "front" else al))
        hand_m = sh(B(w, h, hand_pos[0], hand_pos[1], 2.5, 2.5, 342, 0.3, 8), 0, bob)
        h2 = sh(B(w, h, cx - sw - 4 if view == "front" else cx + sw + 4, y0 + 14 + (al if view == "front" else ar), 2.5, 2.5, 343, 0.3, 8), 0, bob)
        layers.append((h2, SKIN, False)); masks.append(h2)
    layers.append((hand_m, SKIN, False)); masks.append(hand_m)
    if view == "back":
        for m, c in bk:
            layers.append((m, c, False)); masks.append(m)
    elif spec.get("hand") and view != "back":
        for m, c in _item(spec["hand"], w, h, hand_pos[0], hand_pos[1], bob, view):
            layers.append((m, c, False)); masks.append(m)
    # голова
    hl, extra = _head(spec, w, h, cx, hy, hr, view, hx, bob, blink, mouth, look)
    for m, c in extra:
        layers.append((m, c, False)); masks.append(m)
    for m, c, s_ in hl:
        layers.append((m, c, s_)); masks.append(m)
    if view == "back":
        if spec.get("hair") or spec.get("hat") or spec.get("head"):
            pass
    else:
        if spec.get("stache"):
            layers.append((sh(B(w, h, cx - (2 if side else 0), hy + 4, 4 if not side else 3, 2, 351, 0.3, 8), hx, bob), spec["stache"], False))
        if spec.get("nose"):
            layers.append((sh(B(w, h, cx - (6 if side else 0), hy + 1, 2.5, 2.5, 352, 0.3, 8), hx, bob), RED, False))
    for m, c, s_ in _hat(spec, w, h, cx, hy, hr, view, hx, bob):
        layers.append((m, c, s_)); masks.append(m)
    sil_all = masks[0]
    for m in masks[1:]:
        sil_all = union(sil_all, m)
    for m, c, s_ in layers:
        paint(img, m, c)
        if s_:
            shade(img, m, tuple(max(0, int(v * 0.6)) for v in c), "checker", 1.0)
    # лицо
    if view != "back":
        fx = hx - (3 if side else 0)
        ex = [(-3, 4, 3)] if side else [(-4, 4, 3), (4, 3, 2)]
        if blink:
            for (dx, r, _) in ex:
                paint(img, sh(R(w, h, cx + dx - 2 + fx, hy, cx + dx + 2 + fx, hy), 0, bob), BLACK)
        else:
            for (dx, r, p) in ex:
                eye(img, cx + dx + fx, hy + bob - 1, r, p, 1 if dx < 0 else -1, 1, random.Random(360 + dx))
        if spec.get("glasses"):
            for dx in ([-3] if side else [-4, 4]):
                paint(img, sh(R(w, h, cx + dx - 3 + fx, hy - 3, cx + dx + 3 + fx, hy + 1), 0, bob), BLACK)
                eye(img, cx + dx + fx, hy + bob - 1, 2, 1, 0, 0, random.Random(370 + dx))
        paint(img, sh(R(w, h, cx - 3 + (fx if not side else fx - 1), hy + 6, cx + 3 + (fx if not side else fx - 1), hy + 6 + mouth), 0, bob), BLACK)
        if spec.get("hand") == "cig" and view != "back":
            paint(img, sh(Ln(w, h, [(cx - 5 + fx, hy + 6), (cx - 11 + fx, hy + 4)], 1), 0, bob), WHITE)
            px(img, cx - 12 + fx, hy + 4 + bob, YELLOW)
        if spec.get("head") == "pigeon":
            px(img, cx + fx, hy - 4 + bob, RED)
    return finish(img, sil_all)


def walk(spec, view, i, n=8):
    p = math.tau * i / n
    s = math.sin(p)
    c = math.cos(p)
    bob = -round(abs(s) * 1.4)
    if view == "side":
        return render(spec, "side", {"bob": bob, "sa": round(s * 4), "sb": -round(s * 4), "la": round(max(0, c) * 2), "lb": round(max(0, -c) * 2), "arm": round(s * 3), "hx": round(math.sin(p - 0.5) * 0.7)})
    return render(spec, view, {"bob": bob, "ll": round(max(0, s) * 3), "lr": round(max(0, -s) * 3), "al": round(s * 1.5), "ar": -round(s * 1.5), "hx": round(math.sin(p - 0.6) * 0.8)})


def idle(spec, view, i, n=8):
    breath = -1 if 2 <= i <= 4 else 0
    pose = {"bob": breath, "blink": i == 6, "mouth": 1 if i in (3, 4) else 0, "hx": 1 if (i in (3, 4) and view != "side") else 0, "arm": 1 if i in (3, 4, 5) else 0, "al": 1 if i in (3, 4, 5) else 0}
    return render(spec, view, pose)


# слизь Гриша: бесформенный комок с глазами на стебельках (одна форма на все виды)
def slime(view, pose):
    w, h = W, H
    bob = pose.get("bob", 0)
    sq = pose.get("sq", 0)
    img = new_img(w, h)
    body = B(w, h, 24, 38 + bob, 15 + sq, 12 - sq, 391, 1.2, 18)
    top = B(w, h, 24, 29 + bob, 10, 8, 392, 1.0, 14)
    st1 = Ln(w, h, [(19, 28 + bob), (17, 19 + bob - sq)], 2)
    st2 = Ln(w, h, [(29, 28 + bob), (32, 17 + bob - sq)], 2)
    tongue = Ln(w, h, [(24, 36 + bob), (25, 44 + bob + pose.get("tg", 0))], 2)
    sil = union(body, top, st1, st2, tongue)
    paint(img, body, GREEN)
    paint(img, top, GREEN)
    shade(img, union(body, top), DGREEN, "checker", 1.0)
    for (x, y, c) in ((18, 40, BROWN), (30, 38, GREY), (24, 43, YELLOW)):
        paint(img, B(w, h, x, y + bob, 2.5, 2.5, 393 + x, 0.4, 8), c)
    paint(img, union(st1, st2), DGREEN)
    paint(img, tongue, PINK)
    if view != "back":
        eye(img, 17, 18 + bob - sq, 4, 3, 1, 1, random.Random(394))
        eye(img, 32, 16 + bob - sq, 3, 2, -1, 1, random.Random(395))
        paint(img, Pl(w, h, [(19, 32 + bob), (29, 32 + bob), (28, 36 + bob), (20, 36 + bob)]), BLACK)
        for x in (21, 24, 27):
            px(img, x, 32 + bob, WHITE)
    return finish(img, sil)


def slime_walk(view, i, n=8):
    s = math.sin(math.tau * i / n)
    return slime(view, {"bob": -round(abs(s) * 2), "sq": round(s * 1.5), "tg": i % 2})


def slime_idle(view, i, n=8):
    return slime(view, {"bob": -1 if 2 <= i <= 4 else 0, "sq": 1 if i in (3, 4) else 0, "tg": 1 if i in (2, 3) else 0})
