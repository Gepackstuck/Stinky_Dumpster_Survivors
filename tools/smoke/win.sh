#!/bin/bash
cd "${0%/*}/../.." || exit 1
GODOT="$HOME/Library/Application Support/Steam/steamapps/common/Godot Engine/Godot.app/Contents/MacOS/Godot"
DATA="$HOME/Library/Application Support/Godot/app_userdata/StinkyDumpsterSurvivors"
KEEP="$(mktemp -d)"
for f in settings.cfg display.cfg profile.cfg; do
	cp "$DATA/$f" "$KEEP/$f" 2>/dev/null
done
restore() {
	for f in settings.cfg display.cfg profile.cfg; do
		cp "$KEEP/$f" "$DATA/$f" 2>/dev/null
	done
	rm -rf "$KEEP"
}
trap restore EXIT
if pgrep -x steam_osx >/dev/null && ! pgrep -f 'MacOS/Godot -p' >/dev/null && ! pgrep -f 'MacOS/Godot ' >/dev/null; then
	open -g "steam://rungameid/404790"
	for _ in $(seq 30); do
		pgrep -f 'MacOS/Godot -p' >/dev/null && break
		perl -e 'select(undef, undef, undef, 1)'
	done
fi
"$GODOT" --screen "${SCREEN:-0}" --audio-driver Dummy --quit-after "${FRAMES:-40000}" "$@"
