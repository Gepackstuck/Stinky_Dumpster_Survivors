import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw
import chars

def strip(frames, K=5, bg=(52, 33, 19, 255)):
    w, h = frames[0].size
    o = Image.new("RGBA", (len(frames) * (w * K + 4), h * K), bg)
    for i, f in enumerate(frames):
        o.alpha_composite(f.resize((w * K, h * K), Image.NEAREST), (i * (w * K + 4), 0))
    return o

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "..", "_preview", "paint")
    os.makedirs(out, exist_ok=True)
    rows = []
    for v in ("front", "back", "side"):
        rows.append(strip([chars.hero_walk(v, i) for i in range(8)], 3))
    rows.append(strip([chars.hero_idle("front", i) for i in range(8)], 3))
    W = max(r.width for r in rows)
    o = Image.new("RGBA", (W, sum(r.height for r in rows)), (52, 33, 19, 255))
    y = 0
    for r in rows:
        o.alpha_composite(r, (0, y)); y += r.height
    o.convert("RGB").save(os.path.join(out, "hero_cycles.png")); print(o.size)
