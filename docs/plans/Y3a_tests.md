# Тест-план Ы3а

Исполнитель: deepseek-flash. Ничего не чинить, менять только `docs/plans/Y3a_test_report.md`. Не коммитить. Godot: `$HOME/Library/Application Support/Steam/steamapps/common/Godot Engine/Godot.app/Contents/MacOS/Godot`, окна на `--screen 0 --audio-driver Dummy`.

Отчёт таблицей: пункт, команда, сырой вывод (до 10 строк), ПРОШЛО / НЕ ПРОШЛО. Вопросы через `ask`.

1. `tools/check_stage.sh docs/plans/Y3a_allowed.txt` - ПРОШЛО по всем строкам (допустимо только то, что изменили `docs/BLOCK_Y.md` и `docs/plans/PROGRESS.md`; они в списке).
2. `godot --headless --quit` из корня - нет `ERROR`, `SCRIPT ERROR`, `Parse Error`.
3. `grep -n "WIDE_ASPECT_EPS\|SAFE_BASE_SIZE\|CRT_BEZEL" scripts/autoload/balance.gd` - три определения.
4. `grep -n "content_scale_aspect" -r scripts` - есть установка EXPAND и KEEP в `art_style.gd`.
5. `grep -rn "SafeFrame.attach" scripts | wc -l` - не меньше 8; перечислить файлы.
6. `grep -n "uniform float wide\|uniform sampler2D room_tex" assets/shaders/horror_grade.gdshader` - оба есть.
7. `tools/_venv/py/bin/python -c "from PIL import Image;i=Image.open('assets/hd/ui/room.png');print(i.size)"` - `(3840, 1080)`.
8. `godot --screen 0 --audio-driver Dummy res://tools/smoke/aspect_shots.tscn` - вывод содержит `ASPECT DONE` и четыре строки `viewport=... aspect=... wide=...`; для 1280x720 и 1280x800 `wide=1`, для 3440x1440 `wide` около 1.34, для 3440x970 около 2.0; нет `ERROR`. Перечислить файлы `tools/_preview/aspect/*.png` и размеры (не 0 байт).
9. `tools/smoke/crt_shots.tscn` - по-прежнему без `ERROR` (регрессия).
10. `tools/smoke/density_shots.tscn` с `DENSITY=d64` - `DENSITY DONE`, без `ERROR` (регрессия).
11. Стенд `tools/smoke/perf_crowd.tscn`, `ENEMIES=120`: записать `fps_avg`, `tex_mb`, `vram_mb` (сравнение с Ы2: 213 и 562 делает координатор).
