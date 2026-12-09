#!/usr/bin/env python3
"""Ротация парных A/B: за вызов проверяет следующую порцию предметов и оружия (по кругу), результаты копятся в tools/bot/ab_effects.json."""
import argparse, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
STATE = os.path.join(HERE, "ab_state.json")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", type=int, default=12); ap.add_argument("--pairs", type=int, default=6); ap.add_argument("--jobs", type=int, default=11)
    a = ap.parse_args()
    meta = json.load(open(os.path.join(HERE, "meta.json")))
    ids = [f"item:{i}" for i in meta["items"]] + [f"weapon:{w}" for w in meta["weapons"]]
    i = json.load(open(STATE))["i"] if os.path.exists(STATE) else 0
    batch = [ids[(i + k) % len(ids)] for k in range(a.batch)]
    subprocess.run([sys.executable, "-u", os.path.join(HERE, "ab.py"), "--ids", ",".join(batch), "--pairs", str(a.pairs), "--jobs", str(a.jobs), "--seed0", str(500 + (i // a.batch) * 17)], cwd=ROOT)
    json.dump({"i": (i + a.batch) % len(ids)}, open(STATE, "w"))


if __name__ == "__main__":
    main()
