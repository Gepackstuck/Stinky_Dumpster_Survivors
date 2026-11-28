# Ы2 — отчёт по тест-плану (deepseek-flash)

Дата: 28.11.2026. Проект: `/Users/zhuchkov_n/Documents/StinkyDumpsterSurvivors`.
Godot: `$HOME/Library/Application Support/Steam/steamapps/common/Godot Engine/Godot.app/Contents/MacOS/Godot`
(`4.7.2.stable.steam.ed1daf0bf`). Python: `tools/_venv/py/bin/python` (Pillow, numpy).
Ничего не чинил и не менял, кроме этого отчёта; не коммитил.

## Сводка

| № | Пункт | Команда | Сырой вывод (до 10 строк) | Итог |
|---|---|---|---|---|
| 1 | Область изменений | `tools/check_stage.sh docs/plans/Y2_allowed.txt` | `НЕ ПРОШЛО Область изменений`<br>`  docs/BLOCK_Y.md`<br>`ПРОШЛО Комментарии в добавленном коде`<br>`ПРОШЛО Приведение типов as`<br>`ПРОШЛО Godot без ошибок`<br>`ИТОГ: НЕ ПРОШЛО (1)` | **НЕ ПРОШЛО** |
| 2 | Godot без ошибок | `godot --headless --quit` | `EXIT=0`<br>`WARNING: 4 ObjectDB instances were leaked at exit`<br>`ERROR: 2 resources still in use at exit` | **ПРОШЛО** |
| 3 | Старая функция удалена | `grep -n "prewarm_enemies" -r scripts tools` | `tools/_wt/snap/docs/BLOCK_Y.md:114:...prewarm_enemies...`<br>`tools/_wt/snap/scripts/autoload/art_style.gd:248:func prewarm_enemies()...`<br>`tools/_wt/snap/scripts/levels/main_level.gd:30: ArtStyle.prewarm_enemies()`<br>(всего 8 строк, все в `tools/_wt/snap/`) | **НЕ ПРОШЛО** (формально) |
| 4 | Пять файлов спецификации | `grep -n "prewarm_wave\|PREWARM_WAVES_AHEAD\|enemy_pool\|sheet_suffix" -r scripts` | `scripts/autoload/art_style.gd`<br>`scripts/autoload/balance.gd`<br>`scripts/levels/main_level.gd`<br>`scripts/systems/wave_rules.gd`<br>(4 уникальных файла, не 5) | **НЕ ПРОШЛО** |
| 5 | Размер манифеста | `... python -c "import json;print(len(m))"` | `623` | **ПРОШЛО** |
| 6 | 10 листов и сетка кадров | python: PNG + `h`/`v` манифеста | все 10 строк `w%h=0 H%v=0 ... OK`, `ALL_OK True` | **ПРОШЛО** |
| 7 | Манифест только дополнен | `git diff ... \| grep '^-' ... \| wc -l` | `0`<br>`assets/hd/manifest.json \| 400 +++++...`<br>`1 file changed, 400 insertions(+)` | **ПРОШЛО** |
| 8 | body_w/foot в пределах 5% | python: сравнение с записью без суффикса | `player_hobo_d64: body_w 5.54% ... FAIL body_w`<br>`enemy_boss_minion_d96: body_w 4.82% ... OK`<br>остальные 8 записей `OK` | **НЕ ПРОШЛО** |
| 9 | Три плотности | `DENSITY=<...> godot ... density_shots.tscn` | `DENSITY DONE base`<br>`DENSITY DONE d64`<br>`DENSITY DONE d96`<br>PNG 17.8–18.1 МБ, `ERROR` нет | **ПРОШЛО** |
| 10 | Регрессия CRT | `godot ... crt_shots.tscn` | `CRT_SHOT combat_fx0..2.png`<br>`CRT_SHOT pause_fx0..2.png`<br>`0` строк с `ERROR`/`Parse Error` | **ПРОШЛО** |
| 11 | Память 120 врагов | `ENEMIES=120 godot ... perf_crowd.tscn` | `PERF ... enemies=120 ... fps_avg=70.1 ... tex_mb=213.5 vram_mb=562.3`<br>повтор: `fps_avg=86.7 ... tex_mb=213.3 vram_mb=561.4` | **ПРОШЛО** (числа записаны) |

Итог: 7 ПРОШЛО, 4 НЕ ПРОШЛО (пункты 1, 3, 4, 8).

## Подробности

### 1. `tools/check_stage.sh docs/plans/Y2_allowed.txt` — НЕ ПРОШЛО

```
$ tools/check_stage.sh docs/plans/Y2_allowed.txt
НЕ ПРОШЛО Область изменений
  docs/BLOCK_Y.md
ПРОШЛО Комментарии в добавленном коде
ПРОШЛО Приведение типов as
ПРОШЛО Godot без ошибок
ИТОГ: НЕ ПРОШЛО (1)
```
Код возврата 1. Единственное нарушение — `docs/BLOCK_Y.md` (правка координатора, вне
`Y2_allowed.txt`). `docs/plans/PROGRESS.md` покрыт шаблоном `docs/plans/*` и нарушением не считается.
Все файлы исполнителя в области; комментарии, `as`, Godot — ПРОШЛО.

### 2. `godot --headless --quit` — ПРОШЛО

```
$ godot --headless --quit
Godot Engine v4.7.2.stable.steam.ed1daf0bf - https://godotengine.org
WARNING: 4 ObjectDB instances were leaked at exit (run with `--verbose` for details).
ERROR: 2 resources still in use at exit (run with `--verbose` for details).
```
Код возврата 0. `SCRIPT ERROR` и `Parse Error` нет. Единственный `ERROR` — разрешённая
строка «resources still in use at exit». `WARNING` о 4 ObjectDB в критерий не входит.

### 3. `grep -n "prewarm_enemies" -r scripts tools` — НЕ ПРОШЛО (формально)

Сырой вывод (8 строк, сокращены одинаковые префиксы):
```
tools/_wt/snap/docs/BLOCK_Y.md:114:- Загрузка по расписанию ... ArtStyle.prewarm_enemies() ...
tools/_wt/snap/docs/archive/CHANGELOG_ARCHIVE.md:83:- ... (ArtStyle.prewarm_enemies).
tools/_wt/snap/docs/plans/Y1_map_spec.md:22:3. **Старт арены:** ... prewarm_enemies() ...
tools/_wt/snap/docs/plans/Y1_map_spec.md:23:4. **Загрузка текстур:** ... prewarm_enemies ...
tools/_wt/snap/docs/plans/Y1_map.md:58:- scripts/levels/main_level.gd:30 - ArtStyle.prewarm_enemies().
tools/_wt/snap/docs/plans/Y1_map.md:73:- scripts/autoload/art_style.gd:248-259 - prewarm_enemies() ...
tools/_wt/snap/scripts/autoload/art_style.gd:248:func prewarm_enemies() -> void:
tools/_wt/snap/scripts/levels/main_level.gd:30:	ArtStyle.prewarm_enemies()
```
Все совпадения — в `tools/_wt/snap/`: это игнорируемый (`!! tools/_wt/`) git-worktree
снимка на коммите `84f5bf9`, не рабочий код. В живых `scripts/` и в остальных `tools/`
совпадений нет:
```
$ grep -rn "prewarm_enemies" scripts tools --exclude-dir=_wt
(пусто, EXIT=1)
```
То есть старая функция заменена; пункт провален только из-за постороннего снимка в `tools/`.

### 4. `grep ... -r scripts` — НЕ ПРОШЛО

Уникальные файлы с совпадениями:
```
scripts/autoload/art_style.gd
scripts/autoload/balance.gd
scripts/levels/main_level.gd
scripts/systems/wave_rules.gd
```
Определения: `PREWARM_WAVES_AHEAD` (balance.gd:38), `enemy_pool` (wave_rules.gd:137),
`sheet_suffix`/`variant`/`prewarm_wave` (art_style.gd:22, 283, 301), вызовы
`prewarm_wave` (main_level.gd:31, 50). Пятого файла нет. По спецификации (части А и Б)
`ArtStyle.variant(...)` должен был появиться также в `scripts/systems/character_library.gd:171`
и `scripts/enemies/enemy_base.gd:129`, но оба файла не менялись (в `git status` их нет).
Исполнитель применил `variant()` централизованно в `ArtStyle.info()`/`tex()`; это объяснено
в `Y2_worker_report.md`, но требование «во всех пяти файлах» не выполнено.

### 5. Размер манифеста — ПРОШЛО

```
$ tools/_venv/py/bin/python -c "import json;m=json.load(open('assets/hd/manifest.json'));print(len(m))"
623
```
Порог `613 + 10 = 623` выполнен ровно.

### 6. Десять листов — ПРОШЛО

```
sprites/player_hobo_d64.png        736x618  h=8   v=6   frame=92x103    w%h=0 H%v=0 OK
sprites/player_hobo_d96.png        992x840  h=8   v=6   frame=124x140   w%h=0 H%v=0 OK
sprites/enemy_cockroach_d64.png    696x284  h=8   v=4   frame=87x71     w%h=0 H%v=0 OK
sprites/enemy_cockroach_d96.png    928x368  h=8   v=4   frame=116x92    w%h=0 H%v=0 OK
sprites/enemy_microbe_d64.png      696x348  h=8   v=4   frame=87x87     w%h=0 H%v=0 OK
sprites/enemy_microbe_d96.png      928x464  h=8   v=4   frame=116x116   w%h=0 H%v=0 OK
sprites/enemy_spitter_d64.png      736x348  h=8   v=4   frame=92x87     w%h=0 H%v=0 OK
sprites/enemy_spitter_d96.png      992x464  h=8   v=4   frame=124x116   w%h=0 H%v=0 OK
sprites/enemy_boss_minion_d64.png  2184x1092 h=14 v=7   frame=156x156   w%h=0 H%v=0 OK
sprites/enemy_boss_minion_d96.png  3080x1540 h=14 v=7   frame=220x220   w%h=0 H%v=0 OK
ALL_OK True
```
(`h`/`v` в манифесте — число колонок и рядов; ширина делится на `h`, высота на `v` нацело.)

### 7. Манифест только дополнен — ПРОШЛО

```
$ git diff assets/hd/manifest.json | grep '^-' | grep -v '^---' | wc -l
0
$ git diff --stat assets/hd/manifest.json
 assets/hd/manifest.json | 400 ++++++++++++++++++++++++++++++++++++++++++++++++
 1 file changed, 400 insertions(+)
```
Удалённых/изменённых строк нет; добавлено 10 записей (400 строк с форматированием).

### 8. `body_w`/`foot` новых записей — НЕ ПРОШЛО

```
player_hobo_d64: body_w 5.54% foot 0.53% FAIL body_w
player_hobo_d96: body_w 1.84% foot 0.00% OK
enemy_cockroach_d64: body_w 1.24% foot 1.01% OK
enemy_cockroach_d96: body_w 1.26% foot 0.00% OK
enemy_microbe_d64: body_w 0.66% foot 0.81% OK
enemy_microbe_d96: body_w 2.63% foot 0.00% OK
enemy_spitter_d64: body_w 3.13% foot 1.22% OK
enemy_spitter_d96: body_w 0.00% foot 0.00% OK
enemy_boss_minion_d64: body_w 3.31% foot 0.00% OK
enemy_boss_minion_d96: body_w 4.82% foot 0.00% OK
```
Одно отклонение > 5%: `player_hobo_d64.body_w` = 32.77 против 31.05 (+5.54%). `foot` везде
в норме, `body_w` остальных записей — от 0% до 4.82%. Совпадает с признанием исполнителя
(пакет расширил силуэт). Хитбокс `body_w` не использует (только тень), но критерий формальный.

### 9. Три плотности — ПРОШЛО

```
$ DENSITY=   godot --screen 0 --audio-driver Dummy res://tools/smoke/density_shots.tscn
DENSITY DONE base
$ DENSITY=d64 godot ... density_shots.tscn
DENSITY DONE d64
$ DENSITY=d96 godot ... density_shots.tscn
DENSITY DONE d96
```
Все три запуска: код возврата 0, строк `ERROR`/`SCRIPT ERROR`/`Parse Error` нет. Файлы
`tools/_preview/density/combat_base.png` (17 931 239 Б), `combat_d64.png` (17 812 387 Б),
`combat_d96.png` (17 780 639 Б) перезаписаны в 18:10–18:11 и не пустые. Дополнительно
созданы `*_close.png`. Снимки 5120×2880 (retina), как в Ы1.

### 10. Регрессия `crt_shots` — ПРОШЛО

```
CRT_SHOT combat_fx0.png flat=0.000
CRT_SHOT pause_fx0.png flat=1.000
CRT_SHOT combat_fx1.png flat=0.000
CRT_SHOT pause_fx1.png flat=1.000
CRT_SHOT combat_fx2.png flat=0.000
CRT_SHOT pause_fx2.png flat=1.000
```
Код возврата 0; `grep -cE "ERROR|SCRIPT ERROR|Parse Error"` = `0`. В конце только
`WARNING: 8 ObjectDB instances were leaked at exit` (не `ERROR`).

### 11. `perf_crowd`, 120 врагов — числа записаны

```
$ ENEMIES=120 godot --screen 0 --audio-driver Dummy res://tools/smoke/perf_crowd.tscn
PERF round=0 post=1 off= enemies=120 objects=2618 fps_avg=70.1 p10=58.2 p1=49.4 worst_ms=33.7 tex_mb=213.5 vram_mb=562.3
```
Повторный запуск для устойчивости:
```
PERF round=0 post=1 off= enemies=120 objects=2390 fps_avg=86.7 p10=64.9 p1=50.5 worst_ms=25.8 tex_mb=213.3 vram_mb=561.4
```
`tex_mb` стабильно 213.3–213.5 (база 212, +0.7%). `vram_mb` стабильно 561.4–562.3
(база 405, +38.6%). Сравнение и решение — за координатором; FPS между запусками гуляет
(70.1 против 86.7), как и в Ы1.

## Замечания

1. Пункт 1: единственный провал — `docs/BLOCK_Y.md`, координаторская правка статуса. Если её
   добавить в `Y2_allowed.txt` или откатить, проверка станет ПРОШЛО.
2. Пункт 3: формальный провал из-за игнорируемого снимка `tools/_wt/snap/` (worktree коммита
   `84f5bf9`). Живой код чист. Стоит либо убрать снимок, либо исключать `_wt` в команде.
3. Пункт 4: изменены 4 файла вместо 5 (или 6 по букве спецификации): нет `variant()` в
   `character_library.gd` и `enemy_base.gd`; `variant()` применён в `ArtStyle.info()`/`tex()`.
4. Пункт 8: `player_hobo_d64.body_w` +5.54% — единственное нарушение допуска 5%.
5. `vram_mb` вырос примерно на 157 МБ относительно базы 405 при том же числе врагов; рост
   воспроизводится двумя запусками. Причина не исследовалась (задача — только замер).
