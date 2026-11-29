import glob
import importlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "assets", "hd", "props")
META = os.path.join(ROOT, "assets", "hd", "props.json")
PAD = 2
DEFAULT_PX_PER_WORLD = 2.5


def trim(img):
    box = img.getbbox()
    if box is None:
        return img
    box = (max(box[0] - PAD, 0), max(box[1] - PAD, 0), min(box[2] + PAD, img.width), min(box[3] + PAD, img.height))
    return img.crop(box)


def build(only=""):
    meta = json.load(open(META, encoding="utf-8"))
    modules = sorted(glob.glob(os.path.join(os.path.dirname(__file__), "props_[a-z]*.py")))
    for path in modules:
        mod_name = os.path.splitext(os.path.basename(path))[0]
        if mod_name == "props_build":
            continue
        mod = importlib.import_module(mod_name)
        for name, spec in mod.PROPS.items():
            if only and name not in only.split(","):
                continue
            meta.pop(name, None)
            meta.pop("junk_" + name, None)
            ppw = float(spec.get("px_per_world", DEFAULT_PX_PER_WORLD))
            for v in range(int(spec.get("variants", 3))):
                img = trim(spec["draw"](v).convert("RGBA"))
                key = "%s_%d" % (name, v)
                img.save(os.path.join(OUT, key + ".png"))
                world_ws = spec.get("world_ws")
                world_w = float(world_ws[v % len(world_ws)]) if world_ws else round(img.width / ppw, 1)
                entry = {"w": img.width, "h": img.height, "world_w": world_w}
                if spec.get("flat"):
                    entry["flat"] = True
                if spec.get("zone"):
                    entry["zone"] = True
                if spec.get("junk"):
                    entry["junk"] = True
                if "light" in spec:
                    entry["light"] = spec["light"]
                meta[key] = entry
                print("ok", key, img.size, entry["world_w"])
    json.dump(meta, open(META, "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    build(os.environ.get("PROPS", ""))
