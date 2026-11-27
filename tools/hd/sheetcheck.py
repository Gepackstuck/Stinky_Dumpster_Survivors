import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image

import bible


def figures(path):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im).astype(float)
    edge = np.concatenate([a[:8].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)])
    bg = np.median(edge, 0)
    fg = np.abs(a - bg).sum(2) > 60
    col = fg[: int(a.shape[0] * 0.93)].sum(0)
    busy = col > max(2, int(0.01 * a.shape[0]))
    runs, start = [], None
    for x, b in enumerate(busy):
        if b and start is None:
            start = x
        if not b and start is not None:
            runs.append((start, x)); start = None
    if start is not None:
        runs.append((start, len(busy)))
    return [r for r in runs if r[1] - r[0] > 0.1 * a.shape[1]]


if __name__ == "__main__":
    bad = []
    for f in sorted(glob.glob("tools/_hd_raw/fx/hero_*_[0-9].png")):
        n = len(figures(f))
        if n != 3:
            bad.append((f, n))
    for f, n in bad:
        print(f, n)
