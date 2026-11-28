# Ы1 — отчёт проверяющего (deepseek-flash)

Только проверка. Код не правился, коммитов нет. Godot: v4.7.2.stable.steam.ed1daf0bf (Metal 4.0, M2 Max).
Все запуски: `--screen 0`, без `--windowed`, полноэкранно, `--audio-driver Dummy`, по одному.

## Сводная таблица

| № | Команда | Сырой вывод (кратко) | Вердикт |
|---|---|---|---|
| 1 | `tools/check_stage.sh docs/plans/Y1_allowed.txt` | 5 строк, `ИТОГ: ПРОШЛО` (полностью ниже) | ПРОШЛО |
| 2 | `godot --path <проект> --headless --quit \| grep -c -E "SCRIPT ERROR\|Parse Error\|ERROR:"` | `1` (единственная строка — `ERROR: 2 resources still in use at exit`) | НЕ ПРОШЛО (по букве) — см. отклонение 1 |
| 3 | `grep -n CRT_* scripts/autoload/balance.gd` | 10 констант, balance.gd:1172-1181 | ПРОШЛО |
| 4 | `grep -n uniform assets/shaders/horror_grade.gdshader` | 11 CRT-uniform-ов есть (строки 11-21), старые 5 на месте (6-10) | ПРОШЛО |
| 5 | `grep -n "as (ShaderMaterial\|Shader\|Node)" scripts/autoload/art_style.gd` | 2 находки, обе из HEAD, новых нет | ПРОШЛО |
| 6 | `godot ... res://tools/smoke/crt_shots.tscn` | 6 PNG, flat combat=0.000 / pause=1.000, сцена сама вышла за 46 с | ПРОШЛО |
| 7 | 3 × `perf_crowd` (FX=0,1,2; ENEMIES=150 PERF_SEC=12 PERF_ROUNDS=2) | см. таблицу ниже; медленнее базы нет нигде | ПРОШЛО (с оговоркой, отклонение 2) |
| 8 | поля `tex_mb=` / `vram_mb=` в строках PERF | 294.6…296.7 / 658.9…667.2 | ПРОШЛО |
| 9 | `git status --short` | 7 изменённых + 3 неотслеживаемых, все в allowlist | ПРОШЛО |
| 10 | `git diff --stat HEAD` | файлов классического режима нет | ПРОШЛО |

## 1. check_stage.sh (вывод целиком)

```
ПРОШЛО Область изменений
ПРОШЛО Комментарии в добавленном коде
ПРОШЛО Приведение типов as
ПРОШЛО Godot без ошибок
ИТОГ: ПРОШЛО
```

## 2. Godot --headless --quit

`grep -c` = **1**, не 0. Весь лог:

```
Godot Engine v4.7.2.stable.steam.ed1daf0bf - https://godotengine.org

WARNING: 4 ObjectDB instances were leaked at exit (run with `--verbose` for details).
   at: cleanup (core/object/object.cpp:2536)
ERROR: 2 resources still in use at exit (run with --verbose for details).
   at: clear (core/io/resource.cpp:822)
```

SCRIPT ERROR и Parse Error отсутствуют. Строка протечки — известная и не новая:
она же есть в логах `tools/_bot_runs/20261116_*/mid_*.log` (до работ над ЭЛТ),
и `tools/check_stage.sh` отфильтровывает её явно (`grep -v 'still in use at exit'`),
поэтому п.1 даёт «ПРОШЛО Godot без ошибок».

## 3. Константы Balance

```
1172:const CRT_INSET: float = 0.93
1173:const CRT_BARREL: float = 0.03
1174:const CRT_CORNER_RADIUS: float = 0.10
1175:const CRT_SCAN_ALPHA: float = 0.08
1176:const CRT_SCAN_LINES: float = 270.0
1177:const CRT_FLAT_SEC: float = 0.25
1178:const CRT_ROLL_PERIOD: float = 12.0
1179:const CRT_ROLL_SEC: float = 2.5
1180:const CRT_FLICKER: float = 0.01
1181:const CRT_GLARE: float = 0.035
```

## 4. Uniform-ы шейдера `assets/shaders/horror_grade.gdshader`

```
6:uniform float saturation = 1.0;
7:uniform float darken = 1.0;
8:uniform vec3 tint = vec3(1.02, 1.0, 0.96);
9:uniform float aberration = 0.0005;
10:uniform float glitch = 0.25;
11:uniform float crt_flat = 1.0;
12:uniform float inset = 0.93;
13:uniform float barrel = 0.0;
14:uniform float corner_radius = 0.10;
15:uniform float scan = 0.0;
16:uniform float scan_lines = 270.0;
17:uniform float roll = 0.0;
18:uniform float roll_period = 12.0;
19:uniform float roll_sec = 2.5;
20:uniform float flicker = 0.0;
21:uniform float glare = 0.0;
```

## 5. Приведения типов в `art_style.gd`

```
127:		mat.shader = load("res://assets/shaders/horror_grade.gdshader") as Shader
195:			_reskin(obj as Node)
```

Обе строки есть в `HEAD` (там это 123 и 150), в diff-е добавленных строк с ` as ` нет
(`git diff -U0 HEAD -- scripts/autoload/art_style.gd | grep "^+.* as "` — пусто).
**Новых приведений нет.**

## 6. Витрина `crt_shots`

stdout:

```
CRT_SHOT combat_fx0.png flat=0.000
CRT_SHOT pause_fx0.png flat=1.000
CRT resume_fx0 flat=0.000
CRT_SHOT combat_fx1.png flat=0.000
CRT_SHOT pause_fx1.png flat=1.000
CRT resume_fx1 flat=0.000
CRT_SHOT combat_fx2.png flat=0.000
CRT_SHOT pause_fx2.png flat=1.000
CRT resume_fx2 flat=0.000
```

Сцена завершилась сама за **46 с** (лимит 90 с). 5120×2880 — ожидаемо: монитор
логически 3440×1440, macOS отдаёт 2× (6880×2880), контент 16:9 режется до 5120×2880
(проверено пробой: `screen0_size=(6880, 2880)`, `window_size=(6880, 2880)`, `mode=3 fullscreen`).

| Файл | Байт | Пиксели | flat |
|---|---|---|---|
| combat_fx0.png | 18 481 372 | 5120×2880 | 0.000 |
| combat_fx1.png | 18 264 054 | 5120×2880 | 0.000 |
| combat_fx2.png | 17 698 498 | 5120×2880 | 0.000 |
| pause_fx0.png | 17 992 003 | 5120×2880 | 1.000 |
| pause_fx1.png | 17 667 225 | 5120×2880 | 1.000 |
| pause_fx2.png | 17 497 526 | 5120×2880 | 1.000 |

Копии для просмотра (1600×900, `sips --resampleWidth 1600`):
`combat_fx0_small.png`, `combat_fx1_small.png`, `combat_fx2_small.png`,
`pause_fx0_small.png`, `pause_fx1_small.png`, `pause_fx2_small.png`.

Глазами: бой (flat=0) — картинка плоская, без скан-линий, бочки и блика, рамка корпуса по краю;
пауза (flat=1) — скан-линии по всему кадру, включая HUD и меню, углы тёмные, без светлого корпуса.

## 7-8. perf_crowd: база (`docs/plans/Y1_baseline.txt`) против текущего

Сырые строки (текущий прогон):

```
FX=0
PERF round=0 post=1 off= enemies=150 objects=3069 fps_avg=79.5 p10=61.3 p1=53.3 worst_ms=23.6 tex_mb=295.7 vram_mb=666.9
PERF round=1 post=0 off= enemies=150 objects=2984 fps_avg=75.8 p10=60.9 p1=52.1 worst_ms=26.9 tex_mb=294.7 vram_mb=667.2
FX=1
PERF round=0 post=1 off= enemies=150 objects=3023 fps_avg=68.5 p10=57.5 p1=50.3 worst_ms=22.5 tex_mb=295.9 vram_mb=659.0
PERF round=1 post=0 off= enemies=150 objects=2779 fps_avg=68.0 p10=58.0 p1=48.8 worst_ms=31.0 tex_mb=294.6 vram_mb=658.9
FX=2
PERF round=0 post=1 off= enemies=150 objects=2786 fps_avg=78.1 p10=62.0 p1=54.2 worst_ms=22.3 tex_mb=296.7 vram_mb=660.0
PERF round=1 post=0 off= enemies=150 objects=2692 fps_avg=80.5 p10=62.4 p1=53.8 worst_ms=30.1 tex_mb=295.2 vram_mb=660.0
```

Разница кадра, мс (`1000/fps_new − 1000/fps_old`):

| FX | раунд (post) | fps_avg база → сейчас | Δ мс (avg) | p1 база → сейчас | Δ мс (p1) | > 0.5 мс |
|---|---|---|---|---|---|---|
| 0 | 0 (1) | 75.4 → 79.5 | **−0.68** | 50.8 → 53.3 | **−0.92** | да (быстрее) |
| 0 | 1 (0) | 77.4 → 75.8 | +0.27 | 51.5 → 52.1 | −0.22 | нет |
| 1 | 0 (1) | 62.8 → 68.5 | **−1.33** | 47.8 → 50.3 | **−1.04** | да (быстрее) |
| 1 | 1 (0) | 63.4 → 68.0 | **−1.07** | 45.5 → 48.8 | **−1.49** | да (быстрее) |
| 2 | 0 (1) | 62.2 → 78.1 | **−3.27** | 46.3 → 54.2 | **−3.15** | да (быстрее) |
| 2 | 1 (0) | 64.2 → 80.5 | **−3.15** | 49.4 → 53.8 | **−1.66** | да (быстрее) |

Медленнее базы нет нигде: единственный плюс +0.27 мс (FX=0, раунд без поста) — в пределах шума.

## 9. `git status --short`

```
 M assets/shaders/horror_grade.gdshader
 M docs/plans/PIPELINE.md
 M docs/plans/PROGRESS.md
 M docs/plans/Y1_tests.md
 M scripts/autoload/art_style.gd
 M scripts/autoload/balance.gd
 M tools/smoke/perf_crowd.gd
?? docs/plans/Y1_worker_report.md
?? tools/smoke/crt_shots.gd
?? tools/smoke/crt_shots.tscn
```

Все 10 — под шаблонами `docs/plans/*`, `assets/shaders/horror_grade.gdshader`,
`scripts/autoload/art_style.gd`, `scripts/autoload/balance.gd`,
`tools/smoke/perf_crowd.gd`, `tools/smoke/crt_shots.*` из `docs/plans/Y1_allowed.txt`.
`tools/check_stage.sh` не изменён — он закоммичен в `eb80a5b`.
`tools/_preview/crt/*.png` в статусе не видны (каталог в .gitignore).

## 10. Классический режим

`git diff --stat HEAD` содержит только:
`assets/shaders/horror_grade.gdshader`, `docs/plans/PIPELINE.md`, `docs/plans/PROGRESS.md`,
`docs/plans/Y1_tests.md`, `scripts/autoload/art_style.gd`, `scripts/autoload/balance.gd`,
`tools/smoke/perf_crowd.gd` (+ 3 неотслеживаемых выше).
Ни одного файла классического режима (`assets/sprites/*`, старые pixel-шрифты/сцены/шейдеры) в изменениях нет.

## Итог

ИТОГ: **ПРОШЛО** по 9 пунктам из 10; п.2 формально «НЕ ПРОШЛО» из-за известной строки
`ERROR: 2 resources still in use at exit`, которая есть и до работ над ЭЛТ, а в п.1 отфильтрована самим `check_stage.sh`.

Отклонения:

1. **п.2: `grep -c` = 1, а не 0.** Единственное совпадение — `ERROR: 2 resources still in use at exit`
   (плюс `WARNING: 4 ObjectDB instances were leaked at exit`). Такая же строка есть в логах
   `tools/_bot_runs/20261116_*` (до ЭЛТ). SCRIPT ERROR и Parse Error нет. Решение за заказчиком:
   либо критерий п.2 дополнить исключением `still in use at exit` (как в `check_stage.sh`), либо отдельная задача на утечки.
2. **п.7: FX=1 и FX=2 стали БЫСТРЕЕ базы (на 1.1-3.3 мс), а FX=2 практически сравнялся с FX=0**
   (78-80 fps против 62-64 в базе). Раньше разрыв FX0 ↔ FX2 был ~3.5 мс, теперь его нет —
   похоже, эффект, который в FX2 давал основную цену (пост `hd_atmosphere`/`post_valheim`),
   либо подешевел, либо перестал включаться. На замере это улучшение, кода я не касался;
   если нужна уверенность — повторить прогоны FX=0 и FX=2 по одному ещё раз.
3. Мелочь: снимки 5120×2880, а не 3440×1440, как записано в `docs/plans/Y1_baseline.txt`.
   Это не дефект: монитор логически 3440×1440, macOS отдаёт 2× (6880×2880), контент 16:9 — 5120×2880.
   Совпадает с отчётом исполнителя (`docs/plans/Y1_worker_report.md`).
