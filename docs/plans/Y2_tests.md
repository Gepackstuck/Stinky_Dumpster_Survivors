# Тест-план Ы2

Исполнитель: deepseek-flash. Ничего не чинить и не менять файлы кроме `docs/plans/Y2_test_report.md`. Не коммитить. Godot: `$HOME/Library/Application Support/Steam/steamapps/common/Godot Engine/Godot.app/Contents/MacOS/Godot`. Окно: `--screen 0 --audio-driver Dummy`, без `--windowed`.

Отчёт таблицей: пункт, команда, сырой вывод (до 10 строк), ПРОШЛО / НЕ ПРОШЛО. Вопросы координатору через `ask`.

1. `tools/check_stage.sh docs/plans/Y2_allowed.txt` - ожидается ПРОШЛО по всем строкам.
2. `godot --headless --quit` из корня проекта - нет `ERROR`, `SCRIPT ERROR`, `Parse Error` (строка «resources still in use at exit» допустима).
3. `grep -n "prewarm_enemies" -r scripts tools` - пусто (старая функция заменена).
4. `grep -n "prewarm_wave\|PREWARM_WAVES_AHEAD\|enemy_pool\|sheet_suffix" -r scripts` - есть определения и вызовы во всех пяти файлах из спецификации.
5. `tools/_venv/py/bin/python -c "import json;m=json.load(open('assets/hd/manifest.json'));print(len(m))"` - число не меньше 613 + 10.
6. Для каждого из 10 листов `assets/hd/sprites/{player_hobo,enemy_cockroach,enemy_microbe,enemy_spitter,enemy_boss_minion}_{d64,d96}.png`: существует, и ширина листа равна `h * ширина_кадра` из записи манифеста (проверить питоном: размер PNG, `h`, `v`; ширина делится на `h` нацело, высота на `v` нацело).
7. `git diff assets/hd/manifest.json | grep '^-' | grep -v '^---' | wc -l` - 0 (ничего не удалено и не изменено, только добавлено; допустима строка закрытия JSON).
8. Для каждой новой записи манифеста: `body_w` и `foot` отличаются от записи без суффикса не более чем на 5%.
9. `DENSITY= `, `DENSITY=d64`, `DENSITY=d96`: `DENSITY=<значение> godot --screen 0 --audio-driver Dummy res://tools/smoke/density_shots.tscn` - в выводе `DENSITY DONE`, файлы `tools/_preview/density/combat_base.png`, `combat_d64.png`, `combat_d96.png` созданы и не пустые; нет `ERROR`.
10. `tools/smoke/crt_shots.tscn` по-прежнему отрабатывает без `ERROR` (регрессия).
11. Стенд `tools/smoke/perf_crowd.tscn` (как в `docs/plans/Y1_report.md`): записать `tex_mb` и `vram_mb` в отчёт (сравнение с 212/405 для 120 врагов делает координатор).
