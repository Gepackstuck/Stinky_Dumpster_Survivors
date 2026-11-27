"""Эскизы для Paint-стиля: промпт просит сразу плоскую кислотную мультяшную рисовку (не детальную). Запуск:
tools/_venv/flux/bin/python tools/paint/bible_paint.py <группа> -> tools/_hd_raw/paint/jobs_<группа>.json; потом tools/hd/flux_gen.py <json>"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "hd"))
import bible

PRE = ("Crude childish MS Paint drawing of a game character, flat solid colors with NO shading and NO gradients, very thick wobbly black outline, "
       "simple chunky shapes, only 4 to 6 flat colors, loud clashing acid neon colors (toxic green, hot pink, acid yellow, blood red, cyan, brown), "
       "grotesque and disgusting but silly, two huge googly eyes of different sizes, big crooked mouth with teeth. "
       "Full body, front view, centered, on a plain pure white background, no shadow, no text. ")


def short(d):
    return d.split(".")[0].split(":")[0][:150]


def jobs(group):
    out, root = [], "tools/_hd_raw/paint/"
    if group in ("enemies", "all"):
        for i, (name, d) in enumerate(bible.ENEMIES.items()):
            for s in (1, 2, 3):
                out.append({"out": "%senemy_%s_%d.png" % (root, name, s), "seed": 2100 + i * 3 + s, "w": 512, "h": 512, "prompt": PRE + "The character: " + d})
    if group in ("heroes", "all"):
        for i, (name, d) in enumerate(bible.HEROES.items()):
            for s in (1, 2, 3):
                out.append({"out": "%shero_%s_%d.png" % (root, name, s), "seed": 3100 + i * 3 + s, "w": 512, "h": 512, "prompt": PRE + "The character: " + d})
    return out


if __name__ == "__main__":
    g = sys.argv[1]
    os.makedirs("tools/_hd_raw/paint", exist_ok=True)
    j = jobs(g)
    if len(sys.argv) > 2:
        keep = sys.argv[2].split(",")
        j = [x for x in j if any(("_%s_" % k) in x["out"] for k in keep)]
    json.dump(j, open("tools/_hd_raw/paint/jobs_%s.json" % g, "w"), indent=1, ensure_ascii=False)
    print(len(j), "jobs")
