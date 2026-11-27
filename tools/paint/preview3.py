import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image
import enemies2, enemies3
from preview import strip
out = os.path.join(os.path.dirname(__file__), "..", "_preview", "paint")
rows = []
for name, (fn, kind, col, dk, rx, foot) in enemies3.ENEMIES.items():
    c = enemies2.cycles(fn, kind, col, dk, rx)
    fr = c["walk"] + c["attack"] + c["hurt"] + c["death"]
    rows.append(strip(fr[:13], 2)); rows.append(strip(fr[13:], 2))
W = max(r.width for r in rows)
o = Image.new("RGBA", (W, sum(r.height for r in rows)), (52, 33, 19, 255)); y = 0
for r in rows:
    o.alpha_composite(r, (0, y)); y += r.height
o.convert("RGB").save(os.path.join(out, "enemies3.png")); print(o.size)
