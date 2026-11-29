"""Чистка одиночных пиксельных артефактов на листах героев и врагов:
маленькие компоненты, отдельно висящие от тела кадра, становятся прозрачными.
python tools/paint/clean_strays.py [--dry] [--max-area N] файл.png ..."""
import json
import os
import shutil
import sys
from collections import deque

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MANIFEST = os.path.join(ROOT, "assets", "hd", "manifest.json")
BACKUP = os.path.join(ROOT, "tools", "_preview", "clean_backup")
DEFAULT_MAX_AREA = 3
ALPHA_MIN = 40
REACH = 2
DEFAULT_COLS = 8
DEFAULT_ROWS = 4


def parse_args(argv):
    dry = False
    max_area = DEFAULT_MAX_AREA
    files = []
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--dry":
            dry = True
        elif arg == "--max-area":
            i += 1
            max_area = int(argv[i])
        else:
            files.append(arg)
        i += 1
    return dry, max_area, files


def load_grid(manifest, path):
    entry = manifest.get("sprites/" + os.path.basename(path), {})
    return entry.get("h", DEFAULT_COLS), entry.get("v", DEFAULT_ROWS)


def find_components(mask, cw, ch):
    seen = set()
    comps = []
    for y in range(ch):
        for x in range(cw):
            if not mask[y][x] or (x, y) in seen:
                continue
            seen.add((x, y))
            queue = deque([(x, y)])
            comp = []
            while queue:
                px, py = queue.popleft()
                comp.append((px, py))
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        if dx == 0 and dy == 0:
                            continue
                        nx = px + dx
                        ny = py + dy
                        if nx < 0 or ny < 0 or nx >= cw or ny >= ch:
                            continue
                        if not mask[ny][nx] or (nx, ny) in seen:
                            continue
                        seen.add((nx, ny))
                        queue.append((nx, ny))
            comps.append(comp)
    return comps


def is_near(comp, main_set):
    for px, py in comp:
        for dx in range(-REACH, REACH + 1):
            for dy in range(-REACH, REACH + 1):
                if (px + dx, py + dy) in main_set:
                    return True
    return False


def clean_frame(pixels, ox, oy, cw, ch, max_area):
    mask = [[pixels[ox + x, oy + y][3] > ALPHA_MIN for x in range(cw)] for y in range(ch)]
    comps = find_components(mask, cw, ch)
    if not comps:
        return 0, 0
    comps.sort(key=len, reverse=True)
    main_set = set(comps[0])
    removed = 0
    cleared = 0
    for comp in comps[1:]:
        if len(comp) > max_area or is_near(comp, main_set):
            continue
        for px, py in comp:
            pixels[ox + px, oy + py] = (0, 0, 0, 0)
        removed += 1
        cleared += len(comp)
    return removed, cleared


def clean_file(path, manifest, max_area, dry):
    name = os.path.basename(path)
    img = Image.open(path).convert("RGBA")
    cols, rows = load_grid(manifest, path)
    cw = img.width // cols
    ch = img.height // rows
    pixels = img.load()
    removed = 0
    cleared = 0
    for fy in range(rows):
        for fx in range(cols):
            frame_removed, frame_cleared = clean_frame(pixels, fx * cw, fy * ch, cw, ch, max_area)
            removed += frame_removed
            cleared += frame_cleared
    print("%s: удалено компонент %d, пикселей %d" % (name, removed, cleared))
    if dry or cleared == 0:
        return
    os.makedirs(BACKUP, exist_ok=True)
    backup = os.path.join(BACKUP, name)
    if not os.path.exists(backup):
        shutil.copy2(path, backup)
    img.save(path)


def main(argv):
    dry, max_area, files = parse_args(argv)
    if not files:
        return 0
    with open(MANIFEST, "r", encoding="utf-8") as fh:
        manifest = json.load(fh)
    for path in files:
        clean_file(path, manifest, max_area, dry)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
