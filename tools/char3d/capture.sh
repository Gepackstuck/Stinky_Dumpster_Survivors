#!/bin/sh
cd "$(dirname "$0")/../.." || exit 1
GODOT="$HOME/Library/Application Support/Steam/steamapps/common/Godot Engine/Godot.app/Contents/MacOS/Godot"
SETTINGS="$HOME/Library/Application Support/Godot/app_userdata/StinkyDumpsterSurvivors/settings.cfg"
KEEP="$(mktemp)"
cp "$SETTINGS" "$KEEP"
WHO="${1:-1}"
[ "$WHO" = 1 ] && rm -rf tools/_preview/char3d
mkdir -p tools/_preview/char3d
for one in $(echo "$WHO" | tr "," " "); do rm -f tools/_preview/char3d/"$one"_*.png; done
SHOTS="$WHO" "$GODOT" --path . --screen 1 --audio-driver Dummy --quit-after 60000 res://tools/char3d/char3d.tscn 2>&1 | grep -E -A3 "SCRIPT ERROR|SHADER|CAPTURED|BROKEN"
cp "$KEEP" "$SETTINGS"
WHO="$WHO" tools/_venv/ml/bin/python -I tools/char3d/sheets.py
