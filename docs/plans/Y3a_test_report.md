# Ы3а — отчёт по тест-плану (deepseek-flash)

Дата: 28.11.2026. Проект: `/Users/zhuchkov_n/Documents/StinkyDumpsterSurvivors`.
Godot: `$HOME/Library/Application Support/Steam/steamapps/common/Godot Engine/Godot.app/Contents/MacOS/Godot`
(`4.7.2.stable.steam.ed1daf0bf`, Metal, Apple M2 Max), окна на `--screen 0 --audio-driver Dummy`.
Python: `tools/_venv/py/bin/python` (Pillow).
Ничего не чинил и не менял, кроме этого отчёта; не коммитил. Ветка `main`, рабочее дерево до и после тестов одинаковое:
17 изменённых файлов + 11 новых (все из `Y3a_allowed.txt`), превью-PNG в `tools/_preview/` в git не попадают.

## Сводка

| № | Пункт | Команда | Сырой вывод (до 10 строк) | Итог |
|---|---|---|---|---|
| 1 | Область изменений | `tools/check_stage.sh docs/plans/Y3a_allowed.txt` | `ПРОШЛО Область изменений`<br>`ПРОШЛО Комментарии в добавленном коде`<br>`ПРОШЛО Приведение типов as`<br>`ПРОШЛО Godot без ошибок`<br>`ИТОГ: ПРОШЛО` | **ПРОШЛО** |
| 2 | Godot без ошибок | `godot --headless --quit` | `rc=0`<br>`WARNING: 4 ObjectDB instances were leaked at exit`<br>`ERROR: 2 resources still in use at exit (run with --verbose for details).` | **ПРОШЛО** (единственный `ERROR` — известная разрешённая строка) |
| 3 | Константы в `Balance` | `grep -n "WIDE_ASPECT_EPS\|SAFE_BASE_SIZE\|CRT_BEZEL" scripts/autoload/balance.gd` | `1183:const CRT_BEZEL: float = 0.012`<br>`1184:const SAFE_BASE_SIZE: Vector2 = Vector2(480.0, 270.0)`<br>`1185:const WIDE_ASPECT_EPS: float = 0.02` | **ПРОШЛО** |
| 4 | EXPAND и KEEP | `grep -n "content_scale_aspect" -r scripts`<br>`grep -n "EXPAND\|KEEP" scripts/autoload/art_style.gd` | `scripts/autoload/art_style.gd:194: if win.content_scale_aspect != mode:`<br>`scripts/autoload/art_style.gd:195: win.content_scale_aspect = mode`<br>`193: var mode: int = Window.CONTENT_SCALE_ASPECT_EXPAND if expand else Window.CONTENT_SCALE_ASPECT_KEEP` | **ПРОШЛО** |
| 5 | `SafeFrame.attach` ≥ 8 | `grep -rn "SafeFrame.attach" scripts \| wc -l` | `8`<br>`hud.gd:159`, `roulette_screen.gd:33`, `death_screen.gd:51`, `pause_menu.gd:38`,<br>`victory_cutscene.gd:24`, `boss_intro.gd:18`, `duel_screen.gd:28`, `level_up_screen.gd:49` | **ПРОШЛО** |
| 6 | Униформы шейдера | `grep -n "uniform float wide\|uniform sampler2D room_tex" assets/shaders/horror_grade.gdshader` | `22:uniform float wide = 1.0;`<br>`24:uniform sampler2D room_tex;` | **ПРОШЛО** |
| 7 | Размер комнаты | `tools/_venv/py/bin/python -c "from PIL import Image;i=Image.open('assets/hd/ui/room.png');print(i.size)"` | `(3840, 1080)` | **ПРОШЛО** |
| 8 | Скриншоты аспектов | `godot --screen 0 --audio-driver Dummy res://tools/smoke/aspect_shots.tscn` | `viewport=480x270 aspect=KEEP wide=1.000`<br>`viewport=480x270 aspect=KEEP wide=1.000`<br>`viewport=645x270 aspect=EXPAND wide=1.344`<br>`viewport=957x270 aspect=EXPAND wide=1.995`<br>`ASPECT DONE`<br>`ERROR`/`SCRIPT ERROR` — 0 строк | **ПРОШЛО** |
| 9 | Регрессия ЭЛТ | `godot --screen 0 --audio-driver Dummy res://tools/smoke/crt_shots.tscn` | `CRT_SHOT combat_fx0.png flat=0.000`<br>`CRT_SHOT pause_fx0.png flat=1.000`<br>`CRT_SHOT combat_fx1.png ... / pause_fx1.png flat=1.000`<br>`CRT_SHOT combat_fx2.png ... / pause_fx2.png flat=1.000`<br>`ERROR`/`Parse Error` — 0 строк | **ПРОШЛО** |
| 10 | Регрессия плотности | `DENSITY=d64 godot --screen 0 --audio-driver Dummy res://tools/smoke/density_shots.tscn` | `DENSITY combat_d64.png suffix=d64`<br>`DENSITY combat_d64_close.png suffix=d64`<br>`DENSITY DONE d64`<br>`ERROR` — 0 строк | **ПРОШЛО** |
| 11 | Память и FPS, 120 врагов | `ENEMIES=120 godot --screen 0 --audio-driver Dummy res://tools/smoke/perf_crowd.tscn` (два прогона) | `PERF ... enemies=120 objects=2467 fps_avg=65.0 p10=55.0 p1=44.5 tex_mb=53.0 vram_mb=626.2`<br>`PERF ... enemies=120 objects=2417 fps_avg=69.1 p10=55.1 p1=46.0 tex_mb=54.7 vram_mb=627.3` | **ПРОШЛО** (числа записаны; сравнение с Ы2 — за координатором) |

Итог: **11 / 11 ПРОШЛО** (пункт 2 — с оговоркой про разрешённую строку `resources still in use at exit`).

## Подробности

### 1. `tools/check_stage.sh docs/plans/Y3a_allowed.txt` — ПРОШЛО

```
$ tools/check_stage.sh docs/plans/Y3a_allowed.txt
ПРОШЛО Область изменений
ПРОШЛО Комментарии в добавленном коде
ПРОШЛО Приведение типов as
ПРОШЛО Godot без ошибок
ИТОГ: ПРОШЛО
```
Код возврата 0. Список изменённых/новых файлов ровно тот, что в `Y3a_allowed.txt`:
`assets/shaders/horror_grade.gdshader`, `scripts/autoload/{art_style,balance,achievements}.gd`,
`scripts/ui/{hud,wave_banner,level_up_screen,pause_menu,death_screen,victory_cutscene,roulette_screen,boss_intro,duel_screen,enemy_pointer,pile_pointer}.gd`,
новые `scripts/ui/safe_frame.gd(+.uid)`, `tools/paint/room.py`, `tools/smoke/aspect_shots.gd/.tscn`,
`assets/hd/ui/room.png(+.import)`, `docs/plans/*`, `docs/BLOCK_Y.md`.
Превью-PNG, которые генерируют стенды, в git не попадают — повторный прогон скрипта после пунктов 8–10 чистый.

### 2. `godot --headless --quit` — ПРОШЛО

```
$ godot --headless --quit
rc=0
WARNING: 4 ObjectDB instances were leaked at exit (run with `--verbose` for details).
   at: cleanup (core/object/object.cpp:2536)
ERROR: 2 resources still in use at exit (run with --verbose for details).
   at: clear (core/io/resource.cpp:822)
```
`SCRIPT ERROR` и `Parse Error` нет. Единственный `ERROR` — строка «resources still in use at exit»,
которую `check_stage.sh` (и тест-план Ы1/Ы2) разрешает; она была и до Ы3а. Новых ошибок нет.

### 3. Константы в `Balance` — ПРОШЛО

```
$ grep -n "WIDE_ASPECT_EPS\|SAFE_BASE_SIZE\|CRT_BEZEL" scripts/autoload/balance.gd
1183:const CRT_BEZEL: float = 0.012
1184:const SAFE_BASE_SIZE: Vector2 = Vector2(480.0, 270.0)
1185:const WIDE_ASPECT_EPS: float = 0.02
```
Три определения, все с явной типизацией, инлайн-чисел в сценах нет.

### 4. `EXPAND` и `KEEP` в `art_style.gd` — ПРОШЛО

```
$ grep -n "content_scale_aspect" -r scripts
scripts/autoload/art_style.gd:194:	if win.content_scale_aspect != mode:
scripts/autoload/art_style.gd:195:		win.content_scale_aspect = mode

$ grep -n "EXPAND\|KEEP" scripts/autoload/art_style.gd
193:	var mode: int = Window.CONTENT_SCALE_ASPECT_EXPAND if expand else Window.CONTENT_SCALE_ASPECT_KEEP
```
Режим выбирается по `is_arena and aspect > 16/9 + Balance.WIDE_ASPECT_EPS`, то есть EXPAND только в бою
на широком экране, KEEP — везде остальное. Других присвоений `content_scale_aspect` в проекте нет.

### 5. `SafeFrame.attach` — ПРОШЛО (8 файлов)

```
$ grep -rn "SafeFrame.attach" scripts | wc -l
       8
```
Файлы:
```
scripts/ui/hud.gd:159            SafeFrame.attach($Root)
scripts/ui/roulette_screen.gd:33 SafeFrame.attach(_root)
scripts/ui/death_screen.gd:51    SafeFrame.attach(_root)
scripts/ui/pause_menu.gd:38      SafeFrame.attach(_root)
scripts/ui/victory_cutscene.gd:24 SafeFrame.attach(self)
scripts/ui/boss_intro.gd:18      SafeFrame.attach(_root)
scripts/ui/duel_screen.gd:28     SafeFrame.attach(root)
scripts/ui/level_up_screen.gd:49 SafeFrame.attach(_root)
```
`wave_banner.gd` подключается не через `attach` (он живёт в слое HUD, который уже в рамке) — в спецификации
экранов рамки для него не требовалось.

### 6. Униформы `horror_grade.gdshader` — ПРОШЛО

```
$ grep -n "uniform float wide\|uniform sampler2D room_tex" assets/shaders/horror_grade.gdshader
22:uniform float wide = 1.0;
24:uniform sampler2D room_tex;
```

### 7. `assets/hd/ui/room.png` — ПРОШЛО

```
$ tools/_venv/py/bin/python -c "from PIL import Image;i=Image.open('assets/hd/ui/room.png');print(i.size)"
(3840, 1080)
```

### 8. `tools/smoke/aspect_shots.tscn` — ПРОШЛО

```
$ godot --screen 0 --audio-driver Dummy res://tools/smoke/aspect_shots.tscn
Godot Engine v4.7.2.stable.steam.ed1daf0bf - https://godotengine.org
Metal 4.0 - Forward+ - Using Device #0: Apple - Apple M2 Max (Apple8)
viewport=480x270 aspect=KEEP wide=1.000
viewport=480x270 aspect=KEEP wide=1.000
viewport=645x270 aspect=EXPAND wide=1.344
viewport=957x270 aspect=EXPAND wide=1.995
ASPECT DONE
WARNING: 8 ObjectDB instances were leaked at exit
```
Строки по порядку соответствуют `SIZES = [1280x720, 1280x800, 3440x1440, 3440x970]`:
1280x720 → `wide=1.000`, 1280x800 → `wide=1.000`, 3440x1440 → `1.344` (≈1.34), 3440x970 → `1.995` (≈2.0).
`SCRIPT ERROR` / `Parse Error` / `ERROR` в логе нет (только WARNING про ObjectDB).

Файлы `tools/_preview/aspect/` (все ненулевые, размер в байтах):

| Файл | Размер PNG | Байт |
|---|---|---|
| `1280x720_combat.png` | 1280x720 | 1 385 768 |
| `1280x720_pause.png` | 1280x720 | 1 404 356 |
| `1280x800_combat.png` | 1280x720 | 1 366 538 |
| `1280x800_pause.png` | 1280x720 | 1 393 363 |
| `3440x1440_combat.png` | 3440x1440 | 5 840 023 |
| `3440x1440_pause.png` | 3440x1440 | 5 946 519 |
| `3440x970_combat.png` | 3440x970 | 3 483 483 |
| `3440x970_pause.png` | 3440x970 | 3 586 869 |
| `menu_3440x1440.png` | 2560x1440 | 3 226 091 |

Замечание по двум размерам: при `KEEP` корневая текстура = 16:9-область внутри окна, поэтому снимок
`1280x800_*` сохранился как 1280x720 (вписали по ширине), а `menu_3440x1440.png` — как 2560x1440
(вписали по высоте). Это следствие `KEEP`, а не сбой; сам факт «wide=1» подтверждён печатью в логе.

Глазами (уменьшенные копии): 3440x970 — бой идёт в широком экране телевизора, вокруг видна комната,
рамка и ЭЛТ на месте, HUD у верхней кромки, счётчики не срезаны; 1280x800 — обычная 16:9 картинка в рамке;
меню на 3440x1440 — по центру, по бокам комната. Ничему не мешает и не выглядит поломанным.

### 9. Регрессия `crt_shots.tscn` — ПРОШЛО

```
$ godot --screen 0 --audio-driver Dummy res://tools/smoke/crt_shots.tscn
CRT_SHOT combat_fx0.png flat=0.000
CRT_SHOT pause_fx0.png flat=1.000
CRT resume_fx1 flat=0.000
CRT_SHOT combat_fx1.png flat=0.000
CRT_SHOT pause_fx1.png flat=1.000
CRT_SHOT combat_fx2.png flat=0.000
CRT_SHOT pause_fx2.png flat=1.000
```
`CRT resume_*` и `flat=1.000` в паузе сохранились как в Ы1/Ы2, `ERROR`/`Parse Error` — 0 строк, код возврата 0.

### 10. Регрессия `density_shots.tscn` c `DENSITY=d64` — ПРОШЛО

```
$ DENSITY=d64 godot --screen 0 --audio-driver Dummy res://tools/smoke/density_shots.tscn
DENSITY combat_d64.png suffix=d64
DENSITY combat_d64_close.png suffix=d64
DENSITY DONE d64
```
`ERROR`/`Parse Error` — 0 строк, код возврата 0.

### 11. `perf_crowd.tscn`, `ENEMIES=120` — ПРОШЛО (числа)

Два прогона подряд, оба после `--screen 0 --audio-driver Dummy`:

```
PERF round=0 post=1 off= enemies=120 objects=2467 fps_avg=65.0 p10=55.0 p1=44.5 worst_ms=35.8 tex_mb=53.0 vram_mb=626.2
PERF round=0 post=1 off= enemies=120 objects=2417 fps_avg=69.1 p10=55.1 p1=46.0 worst_ms=28.7 tex_mb=54.7 vram_mb=627.3
```

Итоговые числа для сравнения: `fps_avg` 65.0 и 69.1; `tex_mb` 53.0 и 54.7; `vram_mb` 626.2 и 627.3.

## Что стоит знать координатору (не чинил, только наблюдения)

1. **`tex_mb` резко ниже базы Ы2.** В Ы2 на том же стенде было `tex_mb≈213`, `vram_mb≈562`; сейчас
   `tex_mb≈53–55`, `vram_mb≈626–627`. То есть texture-память упала в 4 раза, а video-память выросла на ~64 МБ.
   В диффе Ы3а нет ни удаления загрузок, ни отключения `prewarm_wave` (`main_level.gd` по-прежнему зовёт его),
   поэтому причина в рамках этой задачи не установлена: возможно, изменился учёт `RENDER_TEXTURE_MEM_USED`
   после переиндексации `assets/hd/` под плотности, а +64 МБ VRAM похоже на загрузку `room.png`
   (3840x1080 RGBA ≈ 16 МБ плюс мипы/драйвер). Вывод для бюджета памяти делать по `vram_mb`.
2. **Снимок `1280x800_*` получился 1280x720**, а `menu_3440x1440.png` — 2560x1440 (см. пункт 8):
   артефакт `KEEP`, критерий «wide=1» всё равно подтверждён печатью. Если нужны снимки ровно в размер окна,
   стенд придётся доработать отдельной задачей.
3. **Окна на `--screen 0`**: на этой машине screen 0 — 3440x1440, поэтому все широкие кейсы отработали вживую,
   без подмены размера.

## Как воспроизвести целиком

```
tools/check_stage.sh docs/plans/Y3a_allowed.txt
GODOT="$HOME/Library/Application Support/Steam/steamapps/common/Godot Engine/Godot.app/Contents/MacOS/Godot"
"$GODOT" --headless --quit
"$GODOT" --screen 0 --audio-driver Dummy res://tools/smoke/aspect_shots.tscn
"$GODOT" --screen 0 --audio-driver Dummy res://tools/smoke/crt_shots.tscn
DENSITY=d64 "$GODOT" --screen 0 --audio-driver Dummy res://tools/smoke/density_shots.tscn
ENEMIES=120 "$GODOT" --screen 0 --audio-driver Dummy res://tools/smoke/perf_crowd.tscn
```
