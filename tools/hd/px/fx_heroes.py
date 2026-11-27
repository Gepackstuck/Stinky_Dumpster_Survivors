"""Герои из листов FLUX (tools/_hd_raw/fx/hero_<id>_<n>.png: один персонаж с трёх сторон). Лист режется на фигуры (sheet.split),
из каждой собирается ряд ходьбы: side (смотрит ВЛЕВО, игра зеркалит), back, front - по 8 кадров, скелет по силуэту.
PICK: id -> (номер листа, порядок видов слева направо буквами s/f/b, рост в мировых единицах, отразить бок)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np

import auto
import bake
import details
import hero_actions
import player_hobo as ph
import rig as rig1
import puppet
import rig2
import sheet

P = "tools/_hd_raw/fx/"
TMP = P + "_cells/"
N = 8
DEFAULT = (1, "sfb", 46, False)
PICKIDX = {"gopnik_jock": [0, 2, 0], "skater": [(442, 725), (256, 442), (893, 1103)]}
FLIP = {}
TEXEL = float(os.environ.get("HD_TEXEL", "0.3333"))     # мировых единиц на пиксель спрайта: меньше - детальнее
F = int(round(56.0 / TEXEL / 8.0)) * 8                 # кадр героя 56 мировых единиц
PICK = {
    "gopnik_jock": (5, "sbf", 46, False),
    "guard": (6, "fsb", 46, False),
    "shawarma": (5, "fsb", 46, False),
    "hobo": (4, "fsb", 46, False), "squid": (3, "sfb", 46, False), "clerk": (3, "fsb", 46, False), "janitor": (3, "fsb", 46, False),
    "uncle_vitya": (3, "fsb", 46, False), "blogger": (3, "fsb", 46, False), "granny": (5, "fsb", 44, False), "courier": (3, "sfb", 46, False),
    "pigeon": (5, "sfb", 34, False), "punk": (3, "fsb", 40, False), "student": (3, "fsb", 44, True), "plumber": (3, "sfb", 46, False),
    "dacha": (3, "fsb", 44, False), "skater": (5, "sfb", 44, True), "cat": (3, "sfb", 34, False), "slime": (3, "sfb", 40, False),
}
SMALL = {"cat": 34, "pigeon": 34, "punk": 38, "slime": 40}


def cells(hero):
    n, order, size, flip = PICK.get(hero, DEFAULT)
    os.makedirs(TMP, exist_ok=True)
    out = {}
    for img, v in zip(sheet.split("%shero_%s_%d.png" % (P, hero, n), 3, PICKIDX.get(hero)), order):
        name = {"s": "side", "f": "front", "b": "back"}[v]
        if name == "side" and flip:
            img = img.transpose(0)          # FLIP_LEFT_RIGHT
        path = "%s%s_%s.png" % (TMP, hero, name)
        img.save(path)
        out[name] = path
    return out, SMALL.get(hero, size)


def build(path):
    cut = rig1.cutout(path, 768, 0.04)
    img, _ = ph.recrop(cut)
    warps = auto.detect_warps(img)
    r = rig2.Rig2(img)
    for name, (x, y, rad) in warps.items():
        r.warp(name, (x, y), rad)
    return r, warps


def pose_for(view, warps, i):
    p = i / N * math.tau
    sn, cs = math.sin(p), math.cos(p)
    ll, lr = max(sn, 0.0) ** 0.7, max(-sn, 0.0) ** 0.7
    pose = {}
    if view == "side":                                         # шаг ножницами вдоль экрана
        if "footL" in warps:
            pose["~footL"] = (0.10 * sn, -0.10 * ll, 1.0, 14 * sn)
            pose["~footR"] = (-0.10 * sn, -0.10 * lr, 1.0, -14 * sn)
        if "armL" in warps:
            pose["~armL"] = (-0.06 * sn, 0.0, 1.0, 20 * sn)
            pose["~armR"] = (0.06 * sn, 0.0, 1.0, -20 * sn)
    else:
        if "footL" in warps:
            pose["~footL"] = (0.0, -0.12 * ll, 1.0 + 0.12 * ll)
            pose["~footR"] = (0.0, -0.12 * lr, 1.0 + 0.12 * lr)
        if "armL" in warps:
            pose["~armL"] = (0.0, -0.04 * lr, 1.0, 18 * sn)
            pose["~armR"] = (0.0, -0.04 * ll, 1.0, 18 * sn)
    for kk in range(3):
        if "wave%d" % kk in warps:
            pose["~wave%d" % kk] = (0.012 * math.sin(p + kk * 1.4), 0.004 * math.cos(2 * p + kk), 1.0, 5 * math.sin(p + kk * 1.4 + 0.8))
    if "torso" in warps:
        pose["~torso"] = (0.012 * sn, 0.0, 1.0 + 0.045 * math.sin(2 * p), 3 * sn)
    if "head" in warps:
        pose["~head"] = (0.010 * sn, 0.010 * abs(cs), 1.0, 5 * sn)
    root = {"dx": -0.014 * sn if view != "side" else 0.0, "dy": -0.04 * abs(cs), "rot": -3.5 * sn if view != "side" else -4.0, "pivot": (0.5, 0.9)}
    return pose, root


def run(hero):
    paths, size = cells(hero)
    pad = ((1 + 2 * ph.PAD) * 44.0 / size - 1.0) / 2.0
    rigs = {v: build(paths[v]) for v in ("side", "back", "front")}
    big = np.concatenate([rigs[v][0].render({}, {}, F, pad) for v in rigs], 0)
    pal = rig2.grade_palette(rig2.make_palette(big, F * 3, 34), 1.12, 1.0)
    rows = {}
    for v, (r, warps) in rigs.items():
        rows[v] = [rig2.pixelize(r.render(*pose_for(v, warps, i), F, pad), F, pal) for i in range(N)]
    bake.emit("sprites/player_%s.png" % hero, rows, size, 12, "герой_" + hero, texel=TEXEL)


def anchor(pup, pt, pose, pad):
    hi = pup.size * (1.0 + 2.0 * pad)
    x, y = pup.upper_point(pt, pose, pad)
    return x * F / hi, y * F / hi


def decorate(frame, spec, pup, pose, pad, phase, act):
    if spec is None or ("tip" not in spec and "fx" not in spec and not (act and act["puff"] > 0.0)):
        return frame
    out = frame.copy()
    if act and act["puff"] > 0.0 and "tip" not in spec:
        mx, my = anchor(pup, pup.named_point("face"), pose, pad)
        details.puff(out, mx, my + 3.0, act["puff"], color=(150, 200, 60))
    if "tip" in spec:
        tx, ty = anchor(pup, spec["tip"], pose, pad)
        power = act["smoke"] if act else 1.0
        details.smoke(out, tx, ty - 1.0, phase, power=power)
        details.ember(out, int(round(tx)), int(round(ty)), phase, act["ember"] if act else 1.0)
        if act and act["puff"] > 0.0:
            mx, my = anchor(pup, spec["mouth"], pose, pad)
            details.puff(out, mx, my, act["puff"])
    for e in spec.get("fx", ()):
        pt = pup.named_point(e["pt"]) if isinstance(e["pt"], str) else tuple(e["pt"])
        if "off" in e:
            pt = (pt[0] + e["off"][0], pt[1] + e["off"][1])
        x, y = anchor(pup, pt, pose, pad)
        kind = e["type"]
        opts = {k: v for k, v in e.items() if k not in ("type", "pt", "off")}
        if kind == "flies":
            details.flies(out, x, y, phase, **opts)
        elif kind == "drip":
            details.drip(out, int(round(x)), int(round(y)), phase, **opts)
        elif kind == "glow":
            details.glow(out, int(round(x)), int(round(y)), phase, **opts)
        elif kind == "sparkle":
            details.sparkle(out, int(round(x)), int(round(y)), phase, **opts)
        elif kind == "smoke":
            details.smoke(out, x, y, phase, **opts)
    return out


TARGET_LUM = 0.42


def lift_gamma(imgs):
    px = np.concatenate([i[i[..., 3] > 0.5][:, :3] for i in imgs.values()])
    lum = float(np.mean(px @ np.array([0.299, 0.587, 0.114])))
    if lum >= TARGET_LUM:
        return 1.0
    return float(np.log(TARGET_LUM) / np.log(max(lum, 0.05)))


def run_puppet(hero):
    paths, size = cells(hero)
    pad = ((1 + 2 * ph.PAD) * 44.0 / size - 1.0) / 2.0
    spec = hero_actions.merged().get(hero, {})
    imgs = {v: build(paths[v])[0].img for v in ("side", "back", "front")}
    gamma = lift_gamma(imgs)
    pups = {v: puppet.Puppet(imgs[v], v, spec.get(v, {}).get("erase", ()), spec.get(v, {}).get("limb"), gamma) for v in imgs}
    big = np.concatenate([pups[v].render(0, N, pad) for v in pups], 0)
    pal = rig2.grade_palette(rig2.make_palette(big, F * 3, 34), 1.12, 1.0)
    rows = {}
    extra = {}
    for v, pup in pups.items():
        vs = spec.get(v)
        walk, idle = [], []
        for i in range(N):
            pose = pup.pose_walk(i, N)
            walk.append(decorate(rig2.pixelize(pup.draw(pose, pad), F, pal), vs, pup, pose, pad, i / N, None))
            pose = pup.pose_idle(i, N)
            idle.append(decorate(rig2.pixelize(pup.draw(pose, pad), F, pal), vs, pup, pose, pad, i / N, None))
        rows[v] = walk
        extra["idle_" + v] = idle
    for name, act in hero_actions.generic_acts(hero).items():
        pup, n = pups[act["view"]], act["frames"]
        frames = []
        for i in range(n):
            pose = pup.pose_idle(i * N // n, N)
            fx = act["fn"](i, n)
            pose = {"legs": pose["legs"], "upper": fx["upper"]}
            if "limb" in fx:
                pose["limb"] = fx["limb"]
            frames.append(decorate(rig2.pixelize(pup.draw(pose, pad), F, pal), spec.get(act["view"]), pup, pose, pad, i / n, fx))
        extra["act_%s_%s" % (act["view"], name)] = frames
    rows.update(extra)
    bake.emit("sprites/player_%s.png" % hero, rows, size, 12, "герой_" + hero, texel=TEXEL)


if __name__ == "__main__":
    import bible_names
    mode = run_puppet if "--puppet" in sys.argv else run
    for h in ([a for a in sys.argv[1:] if not a.startswith("--")] or bible_names.HEROES):
        mode(h)
