# Тест-план Ы3б

Исполнитель: deepseek-flash. Ничего не чинить, менять только `docs/plans/Y3b_test_report.md`. Не коммитить. Godot: `$HOME/Library/Application Support/Steam/steamapps/common/Godot Engine/Godot.app/Contents/MacOS/Godot`, окна `--screen 0 --audio-driver Dummy`. Отчёт таблицей: пункт, команда, сырой вывод (до 10 строк), ПРОШЛО / НЕ ПРОШЛО.

1. `tools/check_stage.sh docs/plans/Y3b_allowed.txt` - ПРОШЛО.
2. `godot --headless --quit` - нет `ERROR`, `SCRIPT ERROR`, `Parse Error`.
3. `grep -n "ROOM_PROPS_LAYER\|ROOM_PROPS_MARGIN\|ROOM_LAMP_SWING_DEG\|ROOM_LAMP_PERIOD" scripts/autoload/balance.gd` - четыре константы.
4. `grep -n "set_console_state\|class_name RoomProps" scripts/ui/room_props.gd` - есть оба.
5. `ls assets/hd/ui/cassettes | wc -l` - не меньше 59 (19x3 + blank + scrap); `ls assets/hd/ui/room` содержит console, crate, lamp, lamp_glow, remote, jar, slipper, flies.
6. Python (`tools/_venv/py/bin/python -I`): каждый PNG из пунктов 5 открывается, имеет альфа-канал и размер не больше заявленного (console кадр до 72x64, cassette 64x42 по мировым единицам при плотности d64: допуск писать числами, ничего не оценивать).
7. `godot --screen 0 --audio-driver Dummy res://tools/smoke/room_shots.tscn` - `ROOM DONE`, `props_visible` для 3440x970 = true, для 1280x720 = false; нет `ERROR`; перечислить файлы `tools/_preview/room/*.png` и размеры.
8. `grep -rn " as " scripts/ui/room_props.gd` - пусто; `grep -n "#" scripts/ui/room_props.gd` - нет комментариев.
9. Регрессия: `tools/smoke/aspect_shots.tscn` - `ASPECT DONE`, без `ERROR`.
10. Регрессия: `tools/smoke/crt_shots.tscn` - без `ERROR`.
11. `perf_crowd` с `ENEMIES=120`: записать `fps_avg`, `tex_mb`, `vram_mb`.
