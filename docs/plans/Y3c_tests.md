# Тест-план Ы3в

Исполнитель: deepseek-flash. Ничего не чинить, менять только `docs/plans/Y3c_test_report.md`. Не коммитить. Godot: `$HOME/Library/Application Support/Steam/steamapps/common/Godot Engine/Godot.app/Contents/MacOS/Godot`, окна `--screen 0 --audio-driver Dummy`. Отчёт таблицей: пункт, команда, сырой вывод (до 10 строк), ПРОШЛО / НЕ ПРОШЛО.

1. `tools/check_stage.sh docs/plans/Y3c_allowed.txt` - ПРОШЛО (допустимы чужие строки только про файлы Flash смоука, они в списке).
2. `godot --headless --quit` - нет `ERROR`, `SCRIPT ERROR`, `Parse Error`.
3. `grep -rn "_enter_from_top\|ENTER_SEC" scripts` - пусто.
4. `grep -n "TV_POWER_ON_SEC\|RUN_START_SEC\|TV_POWER_FLASH_AT" scripts/autoload/balance.gd` - три определения.
5. `grep -n "func play_power_on\|func power" scripts/autoload/art_style.gd` - оба есть.
6. `grep -n "uniform float power" assets/shaders/horror_grade.gdshader` - `power` и `power_noise`.
7. `grep -n " as " scripts/levels/main_level.gd` - перечислить строки (допустимы только строки, существовавшие в `git show HEAD:scripts/levels/main_level.gd`); `grep -n "#" scripts/levels/main_level.gd | head` без новых комментариев в `_start_run` и `_spawn_flash`.
8. `tools/smoke/power_on_shots.tscn` - `POWER DONE`; в строках `POWER` `power` растёт от около 0.1 до 1.000, `physics=false` до t=0.95 включительно (на втором окне допустимо до 1.30 из-за медленного кадра), `physics=true` на t=2.00, герой `(700.0, 700.0)` во всех строках; 18 PNG и 2 контактных листа, не пустые.
9. Регрессия: `tools/smoke/aspect_shots.tscn` - `ASPECT DONE`, без `ERROR`.
10. Регрессия: `tools/smoke/room_shots.tscn` - `ROOM DONE`, без `ERROR`.
11. Регрессия: `tools/smoke/crt_shots.tscn` - без `ERROR`.
12. `perf_crowd` с `ENEMIES=120`: записать `fps_avg`, `tex_mb`, `vram_mb`.
