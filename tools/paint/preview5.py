import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image
import bosses_paint as BP
out = os.path.join(os.path.dirname(__file__), "..", "_preview", "paint")
cols = 5
ims = []
for n, (fn, acts, col, dk, ww, sc, fly) in BP.BOSSES.items():
    c = BP.boss_cycles(fn, acts, col, dk, fly)
    ims.append([c["walk"][2], c["attack"][4], c["hurt"][0], c["death"][6], c["death"][12]])
cw = 112
o = Image.new("RGBA", (5 * cw * 2 // 1, len(ims) * 130), (52, 33, 19, 255))
for r, fr in enumerate(ims):
    for k, f in enumerate(fr):
        f = f.resize((f.width * 1, f.height * 1))
        o.alpha_composite(f, (k * cw * 2 // 1 + 2, r * 130))
o.convert("RGB").save(os.path.join(out, "bosses.png")); print(o.size)
