# Ы1: план тестирования

Исполнитель: deepseek-flash, только проверяет и докладывает, НИЧЕГО не правит. Заказчик: Claude. Не коммитить, не пушить. Godot: `$HOME/Library/Application Support/Steam/steamapps/common/Godot Engine/Godot.app/Contents/MacOS/Godot`. Все запуски игры идут на БОЛЬШОМ ВНЕШНЕМ МОНИТОРЕ (Mi 3440x1440): `--screen 0`, без `--windowed`, полноэкранно, звук выключен `--audio-driver Dummy`, как в базовом замере `docs/plans/Y1_baseline.txt`. Тяжёлые прогоны по одному.

## Что проверить
1. `tools/check_stage.sh docs/plans/Y1_allowed.txt` (без `--no-godot`): итог ПРОШЛО. Приведи вывод целиком.
2. `"<Godot>" --path <корень проекта> --headless --quit 2>&1 | grep -c -E "SCRIPT ERROR|Parse Error|ERROR:"` равно 0.
3. Наличие в `scripts/autoload/balance.gd` констант: `CRT_INSET`, `CRT_BARREL`, `CRT_CORNER_RADIUS`, `CRT_SCAN_ALPHA`, `CRT_SCAN_LINES`, `CRT_FLAT_SEC`, `CRT_ROLL_PERIOD`, `CRT_ROLL_SEC`, `CRT_FLICKER`, `CRT_GLARE` (по одной строке `grep -n` на каждую).
4. В `assets/shaders/horror_grade.gdshader` есть uniform-ы: `crt_flat`, `inset`, `barrel`, `corner_radius`, `scan`, `scan_lines`, `roll`, `roll_period`, `roll_sec`, `flicker`, `glare` (по одной строке `grep -n` на каждый) и по-прежнему `aberration`, `saturation`, `darken`, `tint`, `glitch`.
5. `grep -n "as \(ShaderMaterial\|Shader\|Node\)" scripts/autoload/art_style.gd`: перечисли находки и отметь, какие из них новые (сравни с `git diff -U0 HEAD -- scripts/autoload/art_style.gd`, новыми считаются только строки с `+`). Новых быть не должно.
6. Запусти `res://tools/smoke/crt_shots.tscn` (на экране 0, полноэкранно). Ожидается 6 файлов: `tools/_preview/crt/combat_fx0.png`, `combat_fx1.png`, `combat_fx2.png`, `pause_fx0.png`, `pause_fx1.png`, `pause_fx2.png`. Для каждого: размер файла, размеры в пикселях (`sips -g pixelWidth -g pixelHeight`), и строка `CRT_SHOT` из stdout со значением `flat`. Ожидание: для `combat_*` flat не больше 0.05, для `pause_*` не меньше 0.95. Сцена должна сама завершиться за 90 секунд. Для каждого PNG сделай уменьшенную копию для просмотра: `sips --resampleWidth 1600 <файл> --out <файл без .png>_small.png` и перечисли имена копий.
7. Базовый файл `docs/plans/Y1_baseline.txt` существует. Запусти три прогона `perf_crowd` на экране 0 для `PERF_FX` равного 0, 1, 2 с `ENEMIES=150 PERF_SEC=12 PERF_ROUNDS=2` (команда как в базовом замере) и приведи сырые строки `PERF`. Сравни `fps_avg` и `p1` с базой по каждому FX и посчитай разницу в мс кадра (`1000/fps_new - 1000/fps_old`). Отметь, где разница больше 0.5 мс.
8. В строках `PERF` есть поля `tex_mb=` и `vram_mb=`; приведи значения.
9. `git status --short`: изменены только файлы из `docs/plans/Y1_allowed.txt` (плюс `tools/check_stage.sh`, если не закоммичен); перечисли все.
10. Классический режим не затронут: `git diff --stat HEAD` не содержит файлов классического режима (поиск по `pixel`-путям не нужен, достаточно перечислить изменённые файлы).

## Отчёт (формат)
Таблица: номер пункта, команда, сырой вывод (коротко), ПРОШЛО или НЕ ПРОШЛО. В конце итог одной строкой и список отклонений. Ничего не править.
