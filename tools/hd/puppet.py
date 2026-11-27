"""Кукла из жёстких деталей: верх тела и две ноги режутся из одной картинки героя, ноги качаются вокруг бедра и отрываются от земли, верх дышит и качается. Кожа не тянется, поэтому ноги не рвутся."""
import math

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

LEG_FRAC = {"side": 0.36, "front": 0.36, "back": 0.36}
OVERLAP = 0.035
SWING_DEG = {"side": 11.0, "front": 5.0, "back": 5.0}
LIFT = {"side": 0.05, "front": 0.045, "back": 0.045}


class Puppet:
    def __init__(self, img, view, erase=(), limb=None, gamma=1.0):
        self.view = view
        self.img = img.astype(np.float32)
        for x0, y0, x1, y1 in erase:
            self.img[y0:y1, x0:x1] = 0
        if gamma != 1.0:
            rgb = np.clip(self.img[..., :3], 0.0, 1.0) ** gamma
            grey = rgb.mean(-1, keepdims=True)
            self.img[..., :3] = np.clip(grey + (rgb - grey) * 1.12, 0.0, 1.0)
        self.size = img.shape[0]
        ys, xs = np.where(self.img[..., 3] > 0.3)
        self.x0, self.x1, self.y0, self.y1 = int(xs.min()), int(xs.max()) + 1, int(ys.min()), int(ys.max()) + 1
        height = self.y1 - self.y0
        self.cut = int(self.y1 - LEG_FRAC[view] * height)
        self.ov = int(OVERLAP * height)
        shoe_top = int(self.y1 - 0.14 * height)
        shoe_rows = self.img[shoe_top:self.y1, :, 3].sum(0)
        occupied = np.where(shoe_rows > 1.0)[0]
        sx0, sx1 = int(occupied.min()), int(occupied.max()) + 1
        coords = np.where(self.img[shoe_top:self.y1, :, 3] > 0.3)[1].astype(float)
        lo_c, hi_c = float(sx0), float(sx1)
        for _ in range(12):
            cut_x = (lo_c + hi_c) / 2.0
            left, right = coords[coords < cut_x], coords[coords >= cut_x]
            if len(left) == 0 or len(right) == 0:
                break
            lo_c, hi_c = float(left.mean()), float(right.mean())
        self.mid = int((lo_c + hi_c) / 2.0)
        band_lo = max(int(shoe_top - 0.14 * height), self.cut)
        ankle = self.img[band_lo:shoe_top, :, 3] > 0.3
        ankle_x = np.where(ankle)[1].astype(float)
        self.left_mask = None
        if len(ankle_x) > 20:
            a_lo, a_hi = float(ankle_x.min()), float(ankle_x.max())
            for _ in range(12):
                mid_a = (a_lo + a_hi) / 2.0
                lft, rgt = ankle_x[ankle_x < mid_a], ankle_x[ankle_x >= mid_a]
                if len(lft) == 0 or len(rgt) == 0:
                    break
                a_lo, a_hi = float(lft.mean()), float(rgt.mean())
            mid_a = int((a_lo + a_hi) / 2.0)
            seed_l = np.zeros(self.img.shape[:2], bool)
            seed_r = np.zeros(self.img.shape[:2], bool)
            seed_l[band_lo:shoe_top, :mid_a] = ankle[:, :mid_a]
            seed_r[band_lo:shoe_top, mid_a:] = ankle[:, mid_a:]
            if seed_l.any() and seed_r.any():
                dist_l = ndimage.distance_transform_edt(~seed_l)
                dist_r = ndimage.distance_transform_edt(~seed_r)
                self.left_mask = dist_l <= dist_r
                self.mid = mid_a
        solid = np.zeros(self.img.shape[:2], bool)
        solid[self.cut:] = self.img[self.cut:, :, 3] > 0.3
        lab, n = ndimage.label(ndimage.binary_dilation(solid, iterations=2) & (self.img[..., 3] > 0.05))
        feet = np.unique(lab[shoe_top:self.y1][self.img[shoe_top:self.y1, :, 3] > 0.3])
        leg_mask = np.isin(lab, feet[feet > 0])
        cols = np.where(leg_mask.any(0))[0]
        leg_cols = np.zeros(self.size, bool)
        leg_cols[int(cols.min()):int(cols.max()) + 1] = True
        legs_img = self.img.copy()
        legs_img[:self.cut - self.ov] = 0
        legs_img[self.cut - self.ov:self.cut, ~leg_cols] = 0
        legs_img[self.cut:][~leg_mask[self.cut:]] = 0
        upper_img = self.img.copy()
        upper_img[self.cut:][leg_mask[self.cut:]] = 0
        self.upper = self._to_pil(upper_img)
        self.limb = limb
        if limb:
            x0, y0, x1, y1 = limb["box"]
            hand = np.zeros_like(upper_img)
            hand[y0:y1, x0:x1] = upper_img[y0:y1, x0:x1]
            bare = upper_img.copy()
            bare[y0:y1, x0:x1] = 0
            for ex0, ey0, ex1, ey1 in limb.get("erase", ()):
                bare[ey0:ey1, ex0:ex1] = 0
            self.hand = self._to_pil(hand)
            self.upper_bare = self._to_pil(bare)
            self.over = self._to_pil(self._over_mask(bare, limb["over"])) if "over" in limb else None
        if self.left_mask is not None:
            lm = self.left_mask[..., None]
            self.leg_l = self._to_pil(self._tidy(legs_img * lm))
            self.leg_r = self._to_pil(self._tidy(legs_img * ~lm))
        else:
            self.leg_l = self._to_pil(self._tidy(self._part(legs_img, 0, self.mid)))
            self.leg_r = self._to_pil(self._tidy(self._part(legs_img, self.mid, self.size)))
        self.x0, self.x1 = sx0, sx1
        self.hip_y = self.cut - self.ov
        self.hip_l = (self.x0 + self.mid) / 2.0
        self.hip_r = (self.mid + self.x1) / 2.0

    @staticmethod
    def _part(img, xa, xb):
        out = np.zeros_like(img)
        out[:, xa:xb] = img[:, xa:xb]
        return out

    @staticmethod
    def _tidy(img):
        solid = img[..., 3] > 0.3
        core = ndimage.binary_opening(solid, iterations=3)
        lab, n = ndimage.label(core)
        if n == 0:
            return img
        sizes = ndimage.sum(core, lab, range(1, n + 1))
        keep = np.isin(lab, [i + 1 for i in range(n) if sizes[i] >= 400])
        keep = ndimage.binary_dilation(keep, iterations=3) & solid
        out = img.copy()
        out[~keep] = 0
        return out

    @staticmethod
    def _to_pil(img):
        return Image.fromarray((img * 255).astype(np.uint8), "RGBA")

    def _place(self, canvas, layer, pivot, angle, dx, dy, sy=1.0):
        inv = np.linalg.inv(self._matrix(pivot, angle, dx, dy, sy))
        moved = layer.transform(canvas.size, Image.AFFINE, tuple(inv[:2].ravel()), resample=Image.BICUBIC)
        canvas.alpha_composite(moved)

    def _matrix(self, pivot, angle, dx, dy, sy=1.0):
        px, py = pivot
        t = math.radians(angle)
        c, sn = math.cos(t), math.sin(t)
        to = np.array([[1, 0, -px], [0, 1, -py], [0, 0, 1]], float)
        back = np.array([[1, 0, px + dx], [0, 1, py + dy], [0, 0, 1]], float)
        rot = np.array([[c, -sn, 0], [sn, c, 0], [0, 0, 1]], float)
        return back @ rot @ np.diag([1.0, sy, 1.0]) @ to

    def named_point(self, name):
        ys, xs = np.where(self.img[..., 3] > 0.3)
        y0, y1 = int(ys.min()), int(ys.max())
        h = float(y1 - y0)
        top = xs[ys < y0 + 0.08 * h]
        cx = float(np.mean(xs[(ys > y0 + 0.3 * h) & (ys < y0 + 0.6 * h)])) if len(xs) else self.size / 2.0
        table = {
            "head": (float(top.mean()) if len(top) else cx, y0 + 0.08 * h),
            "face": (float(top.mean()) if len(top) else cx, y0 + 0.17 * h),
            "chest": (cx, y0 + 0.38 * h),
            "belly": (cx, y0 + 0.5 * h),
            "hip": (cx, y0 + 0.58 * h),
        }
        return table[name]

    def upper_point(self, pt, pose, pad):
        ang, dx, dy, sy = pose["upper"]
        off = int(pad * self.size)
        m = self._matrix((self.size / 2.0, float(self.cut)), ang, off + dx, off + dy, sy)
        v = m @ np.array([pt[0], pt[1], 1.0])
        return float(v[0]), float(v[1])

    def pose_walk(self, i, n):
        s = self.size
        p = i / n * math.tau
        sn, cs = math.sin(p), math.cos(p)
        ll, lr = max(sn, 0.0) ** 0.7, max(-sn, 0.0) ** 0.7
        a = SWING_DEG[self.view]
        lift = LIFT[self.view] * s
        bob = -0.014 * s * abs(cs)
        sway = -2.2 * sn if self.view != "side" else -1.5 * abs(cs)
        return {
            "legs": ((a * sn, 0.0, -lift * ll + bob * 0.5), (-a * sn, 0.0, -lift * lr + bob * 0.5)),
            "upper": (sway, 0.006 * s * sn, bob, 1.0 + 0.018 * math.sin(2 * p)),
        }

    def pose_idle(self, i, n):
        s = self.size
        p = i / n * math.tau
        return {"legs": ((0.0, 0.0, 0.0), (0.0, 0.0, 0.0)), "upper": (0.4 * math.sin(p), 0.002 * s * math.sin(p), -0.004 * s * (1 - math.cos(p)) * 0.5, 1.0 + 0.012 * math.sin(p - 0.6))}

    @staticmethod
    def _over_mask(img, spec):
        x0, y0, x1, y1 = spec["box"]
        r, g, b = img[..., 0], img[..., 1], img[..., 2]
        tone = (b > g + spec["blue"]) & (r > g + spec["red"]) & (img[..., 3] > 0.3)
        keep = np.zeros(img.shape[:2], bool)
        keep[y0:y1, x0:x1] = tone[y0:y1, x0:x1]
        keep = ndimage.binary_dilation(ndimage.binary_closing(keep, iterations=2), iterations=1) & (img[..., 3] > 0.3)
        out = np.zeros_like(img)
        out[keep] = img[keep]
        return out

    def _elbow(self, shoulder, wrist, l1, l2):
        sx, sy = shoulder
        wx, wy = wrist
        d = min(math.hypot(wx - sx, wy - sy), l1 + l2 - 0.5)
        ang = math.atan2(wy - sy, wx - sx)
        cos_a = (l1 * l1 + d * d - l2 * l2) / (2.0 * l1 * d)
        a = math.acos(max(-1.0, min(1.0, cos_a)))
        cands = [(sx + l1 * math.cos(ang + a), sy + l1 * math.sin(ang + a)), (sx + l1 * math.cos(ang - a), sy + l1 * math.sin(ang - a))]
        elbow = max(cands, key=lambda c: c[1])
        reach = math.hypot(wx - sx, wy - sy)
        if reach > l1 + l2 - 0.5:
            k = (l1 + l2 - 0.5) / reach
            wrist = (sx + (wx - sx) * k, sy + (wy - sy) * k)
        return elbow, wrist

    def _arm_layer(self, grip, theta):
        lm = self.limb
        gx0, gy0 = lm["grip"]
        t = math.radians(theta)
        c, sn = math.cos(t), math.sin(t)
        wv = lm["wrist"]
        wrist = (grip[0] + wv[0] * c - wv[1] * sn, grip[1] + wv[0] * sn + wv[1] * c)
        elbow, wrist = self._elbow(lm["shoulder"], wrist, lm["l1"], lm["l2"])
        layer = Image.new("RGBA", (self.size, self.size), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        pts = [tuple(lm["shoulder"]), elbow, wrist]
        w = lm["width"]
        edge = tuple(lm.get("edge", (6, 6, 10))) + (255,)
        fill = tuple(lm.get("fill", (30, 30, 40))) + (255,)
        d.line(pts, fill=edge, width=w + 8, joint="curve")
        for p in pts:
            d.ellipse((p[0] - (w + 8) / 2, p[1] - (w + 8) / 2, p[0] + (w + 8) / 2, p[1] + (w + 8) / 2), fill=edge)
        d.line(pts, fill=fill, width=w, joint="curve")
        for p in pts:
            d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=fill)
        segs = [(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]), (pts[2][0] - pts[1][0], pts[2][1] - pts[1][1])]
        norms = []
        for dx, dy in segs:
            ln = math.hypot(dx, dy) or 1.0
            norms.append((-dy / ln, dx / ln))
        mx, my = norms[0][0] + norms[1][0], norms[0][1] + norms[1][1]
        ml = math.hypot(mx, my) or 1.0
        mid_n = (mx / ml, my / ml)
        end_dx, end_dy = segs[1]
        end_len = math.hypot(end_dx, end_dy) or 1.0
        stop = (pts[2][0] - end_dx / end_len * 14, pts[2][1] - end_dy / end_len * 14)
        for side in (-0.2, 0.2) if lm.get("stripe", True) else ():
            o = side * w
            line = [(pts[0][0] + norms[0][0] * o, pts[0][1] + norms[0][1] * o), (pts[1][0] + mid_n[0] * o, pts[1][1] + mid_n[1] * o), (stop[0] + norms[1][0] * o, stop[1] + norms[1][1] * o)]
            d.line(line, fill=(228, 228, 236, 255), width=5, joint="curve")
        ex, ey = pts[1][0] - pts[2][0], pts[1][1] - pts[2][1]
        ln = math.hypot(ex, ey) or 1.0
        cuff = (wrist[0] + ex / ln * 16, wrist[1] + ey / ln * 16)
        cuff_color = tuple(lm.get("cuff", (14, 14, 18))) + (255,)
        d.line((wrist, cuff), fill=cuff_color, width=w + 6)
        d.line((wrist[0] + ex / ln * 7, wrist[1] + ey / ln * 7, wrist[0] + ex / ln * 9, wrist[1] + ey / ln * 9), fill=tuple(min(255, c + 50) for c in cuff_color[:3]) + (255,), width=w + 4)
        m = self._matrix((gx0, gy0), theta, grip[0] - gx0, grip[1] - gy0)
        inv = np.linalg.inv(m)
        hand = self.hand.transform(layer.size, Image.AFFINE, tuple(inv[:2].ravel()), resample=Image.BICUBIC)
        return layer, hand

    def draw(self, pose, pad):
        s = self.size
        hi = int(s * (1.0 + 2.0 * pad))
        off = int(pad * s)
        canvas = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
        for layer, hx, (ang, dx, dy) in ((self.leg_l, self.hip_l, pose["legs"][0]), (self.leg_r, self.hip_r, pose["legs"][1])):
            self._place(canvas, layer, (hx, self.hip_y), ang, off + dx, off + dy)
        ang, dx, dy, sy = pose["upper"]
        pivot = (self.size / 2.0, float(self.cut))
        if "limb" in pose and self.limb:
            grip, theta, in_front = pose["limb"]
            sleeve, hand = self._arm_layer(grip, theta)
            order = (self.upper_bare, sleeve, hand) if in_front else (sleeve, self.upper_bare, hand)
            if in_front and self.over is not None:
                order = order + (self.over,)
            for part in order:
                self._place(canvas, part, pivot, ang, off + dx, off + dy, sy)
        else:
            self._place(canvas, self.upper, pivot, ang, off + dx, off + dy, sy)
        return np.asarray(canvas).astype(np.float32) / 255.0

    def render(self, i, n, pad):
        return self.draw(self.pose_walk(i, n), pad)
