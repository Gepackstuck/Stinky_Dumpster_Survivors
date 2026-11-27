import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image
import chars
from preview import strip

out = os.path.join(os.path.dirname(__file__), "..", "_preview", "paint")
rows = []
for name, (walk, att, hurt, death) in (("microbe", (chars.microbe_walk, chars.microbe_attack, chars.microbe_hurt, chars.microbe_death)),
                                       ("squid", (chars.squid_walk, chars.squid_attack, chars.squid_hurt, chars.squid_death)),
                                       ("fly", (chars.fly_walk, chars.fly_attack, chars.fly_hurt, chars.fly_death))):
    fr = [walk(i) for i in range(8)] + [att(i) for i in range(6)] + [hurt(i) for i in range(3)] + [death(i) for i in range(8)]
    rows.append(strip(fr[:13], 3)); rows.append(strip(fr[13:], 3))
W = max(r.width for r in rows)
o = Image.new("RGBA", (W, sum(r.height for r in rows)), (52, 33, 19, 255)); y = 0
for r in rows:
    o.alpha_composite(r, (0, y)); y += r.height
o.convert("RGB").save(os.path.join(out, "enemy_cycles.png")); print(o.size)
