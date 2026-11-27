import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image
import heroes
from preview import strip
out = os.path.join(os.path.dirname(__file__), "..", "_preview", "paint")
names = list(heroes.SPECS) + ["slime"]
rows = []
for n in names:
    if n == "slime":
        fr = [heroes.slime_walk(v, 1) for v in ("front", "back", "side")] + [heroes.slime_walk("side", 3)]
    else:
        sp = heroes.SPECS[n]
        fr = [heroes.walk(sp, v, 1) for v in ("front", "back", "side")] + [heroes.walk(sp, "side", 3)]
    rows.append(strip(fr, 3))
cols = 6
cw = rows[0].width
o = Image.new("RGBA", (cols * (cw + 6), ((len(rows) + cols - 1) // cols) * rows[0].height), (52, 33, 19, 255))
for i, r in enumerate(rows):
    o.alpha_composite(r, ((i % cols) * (cw + 6), (i // cols) * r.height))
o.convert("RGB").save(os.path.join(out, "heroes_all.png")); print(o.size, names)
