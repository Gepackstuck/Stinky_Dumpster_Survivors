#!/bin/sh
cd "$(dirname "$0")/../.." || exit 1
GODOT="$HOME/Library/Application Support/Steam/steamapps/common/Godot Engine/Godot.app/Contents/MacOS/Godot"
SETTINGS="$HOME/Library/Application Support/Godot/app_userdata/StinkyDumpsterSurvivors/settings.cfg"
KEEP="$(mktemp)"
cp "$SETTINGS" "$KEEP"
rm -rf tools/_preview/char3d
mkdir -p tools/_preview/char3d
SHOTS=1 "$GODOT" --path . --screen 1 --audio-driver Dummy --quit-after 40000 res://tools/char3d/char3d.tscn 2>&1 | grep -E -A3 "SCRIPT ERROR|SHADER|CAPTURED"
cp "$KEEP" "$SETTINGS"
tools/_venv/ml/bin/python -I - <<'PY'
import glob
from PIL import Image, ImageDraw
d = 'tools/_preview/char3d/'
cast = sorted({f.split(d)[1].rsplit('_turn_', 1)[0] for f in glob.glob(d + '*_turn_000.png')})
for who in cast:
    anims = sorted({f.split(who + '_')[1].rsplit('_', 1)[0] for f in glob.glob(d + who + '_*.png') if '_turn_' not in f})
    sheet = Image.new('RGB', (220 * 6, 200 * len(anims)))
    pen = ImageDraw.Draw(sheet)
    for y, anim in enumerate(anims):
        files = sorted(glob.glob(d + '%s_%s_*.png' % (who, anim)))
        for x in range(6):
            sheet.paste(Image.open(files[int((x + 0.5) * (len(files) - 1) / 6)]).convert('RGB'), (x * 220, y * 200))
        pen.text((3, y * 200 + 3), anim, fill=(255, 255, 120))
    sheet.save(d + 'sheet_%s.png' % who)
line = Image.new('RGB', (660 * len(cast), 600))
for i, who in enumerate(cast):
    line.paste(Image.open(d + who + '_turn_000.png').convert('RGB').resize((660, 600), Image.NEAREST), (i * 660, 0))
line.resize((min(1500, line.width), 600 * min(1500, line.width) // line.width), Image.LANCZOS).save(d + 'lineup.png')
PY
