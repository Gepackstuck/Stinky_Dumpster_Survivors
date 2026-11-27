"""Paint-стиль «Кислотный Кринж»: эскиз (FLUX) -> маленький спрайт в общей палитре. Правила из ART_STYLE.md:
общая кислотная палитра, максимум 6 цветов на спрайт, плоские заливки, чёрная кривая обводка 1 px, дизеринг вместо градиентов.
python tools/paint/paintify.py <эскиз.png> <выход.png> [высота_px] [цветов]"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "hd"))
import rig as rig1

HEX = {
    "acid_green": "39FF14", "pink": "FF10F0", "brown": "6B3E1F", "yellow": "F7FF00", "red": "FF0033", "white": "E8E8E8",
    "blue": "1E1EFF", "cyan": "00F0FF", "black": "0A0A0A",
}
EXTRA = {"dark_green": "128A0B", "dark_pink": "9A0A94", "dark_brown": "3A210F", "light_brown": "A8672F", "dark_red": "8A001C", "grey": "8A8A92",
         "dark_blue": "10107A", "skin": "F2B089", "purple": "6A1FA0", "orange": "FF7A00", "olive": "7A8A10"}


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255.0


PALETTE = {k: rgb(v) for k, v in {**HEX, **EXTRA}.items()}
PALETTE["ink"] = rgb("1C1C24")
NAMES = [k for k in PALETTE]
PAL = np.stack([PALETTE[k] for k in NAMES])
BLACK = PALETTE["black"]


def boost(a, sat=1.35, val=1.05):
    mx = a.max(-1, keepdims=True)
    mn = a.min(-1, keepdims=True)
    grey = a.mean(-1, keepdims=True)
    out = grey + (a - grey) * sat
    return np.clip(out * val, 0.0, 1.0)


def quantize(img, n):
    m = img[..., 3] > 0.5
    px = boost(img[..., :3])
    d = ((px[..., None, :] - PAL[None, None]) ** 2).sum(-1)
    idx = d.argmin(-1)
    use = np.bincount(idx[m], minlength=len(PAL))
    keep = np.argsort(-use)[:n]
    sub = PAL[keep]
    d2 = ((px[..., None, :] - sub[None, None]) ** 2).sum(-1)
    lab = d2.argmin(-1)
    for _ in range(2):
        pad = np.pad(lab, 1, mode="edge")
        stack = np.stack([pad[dy:dy + lab.shape[0], dx:dx + lab.shape[1]] for dy in range(3) for dx in range(3)])
        votes = np.stack([(stack == k).sum(0) for k in range(len(sub))])
        mode = votes.argmax(0)
        lonely = votes[lab, np.arange(lab.shape[0])[:, None], np.arange(lab.shape[1])[None, :]] <= 2
        lab = np.where(lonely & m, mode, lab)
    return sub[lab], m


def paintify(src, height, n=6, seed=1):
    cut = rig1.cutout(src, 768, 0.02)
    ys, xs = np.where(cut[..., 3] > 0.4)
    cut = cut[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h0, w0 = cut.shape[:2]
    width = max(4, int(round(w0 * height / h0)))
    pm = np.concatenate([cut[..., :3] * cut[..., 3:], cut[..., 3:]], -1)
    chans = [np.asarray(Image.fromarray(pm[..., c].astype(np.float32), "F").resize((width, height), Image.BOX)) for c in range(4)]
    a = np.stack(chans, -1)
    al = a[..., 3:4]
    rgbv = np.where(al > 1e-4, a[..., :3] / np.maximum(al, 1e-4), 0.0)
    img = np.concatenate([np.clip(rgbv, 0, 1), al], -1)
    q, mask = quantize(img, n)
    lab, cnt = ndimage.label(mask)
    if cnt > 1:
        sizes = ndimage.sum(mask, lab, range(1, cnt + 1))
        mask = lab == 1 + int(np.argmax(sizes))
    mask = ndimage.binary_closing(mask, iterations=1) | mask
    ring = ndimage.binary_dilation(mask, structure=np.ones((3, 3), bool)) & ~mask
    rng = np.random.default_rng(seed)
    wob = rng.random(ring.shape) < 0.07
    ring = ring & ~wob
    out = np.zeros((height + 2, width + 2, 4), np.uint8)
    body = np.zeros((height + 2, width + 2, 4), np.float32)
    body[1:-1, 1:-1, :3] = q
    body[1:-1, 1:-1, 3] = mask
    ring_p = np.zeros((height + 2, width + 2), bool)
    ring_p[1:-1, 1:-1] = ring
    mask_p = np.zeros((height + 2, width + 2), bool)
    mask_p[1:-1, 1:-1] = mask
    full_ring = ndimage.binary_dilation(mask_p, structure=np.ones((3, 3), bool)) & ~mask_p
    full_ring &= ~(rng.random(full_ring.shape) < 0.06)
    out[..., :3] = (body[..., :3] * 255).astype(np.uint8)
    out[..., 3] = (mask_p * 255).astype(np.uint8)
    out[full_ring] = [10, 10, 10, 255]
    for y, x in zip(*np.where(mask_p)):
        pass
    return out


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    h = int(sys.argv[3]) if len(sys.argv) > 3 else 32
    n = int(sys.argv[4]) if len(sys.argv) > 4 else 6
    Image.fromarray(paintify(src, h, n)).save(dst)
    print("ok", dst)
