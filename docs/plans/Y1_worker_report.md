# Ы1 — отчёт исполнителя (deepseek-pro)

## Изменённые файлы (`git status --short`)

```
 M assets/shaders/horror_grade.gdshader
 M scripts/autoload/art_style.gd
 M scripts/autoload/balance.gd
 M tools/smoke/perf_crowd.gd
?? tools/smoke/crt_shots.gd
?? tools/smoke/crt_shots.tscn
```

Скриншоты создаются в `tools/_preview/crt/{combat,pause}_fx{0,1,2}.png` (6 шт., каталог gitignored).
Запуск по уточнению координатора: `--screen 0`, без `--windowed`, полноэкранно, `--audio-driver Dummy`.
Кадры получены на большом мониторе 5120×2880.

## `tools/check_stage.sh docs/plans/Y1_allowed.txt`

```
ПРОШЛО Область изменений
ПРОШЛО Комментарии в добавленном коде
ПРОШЛО Приведение типов as
ПРОШЛО Godot без ошибок
ИТОГ: ПРОШЛО
```

## `crt_shots` (stdout, строки CRT)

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

## `perf_crowd` (одна строка PERF, ENEMIES=120 PERF_SEC=4, `--screen 0` полноэкранно 5120×2880)

```
PERF round=0 post=1 off= enemies=120 objects=2469 fps_avg=98.1 p10=72.0 p1=63.7 worst_ms=17.4 tex_mb=298.0 vram_mb=661.8
```

## Расхождения с заданием и как поступил

1. **`return` в `fragment()` запрещён Godot** (шаг 6 писал «вернуть цвет корпуса и выйти»).
   Godot 4.7.2 даёт `SHADER ERROR: Using 'return' in the 'fragment' processor function is incorrect.`
   Переписал на `if (!inside) { ...bezel... } else { ...inside... }` без раннего выхода —
   функционально эквивалентно: снаружи картинки `screen_tex` не читается, цвет корпуса возвращается из ветки `if`.
2. **Удалены два инлайн-комментария** (`// редкий всплеск помех` у строки `spike`, `// зерно` у строки зерна):
   из-за реструктуризации `fragment()` эти строки оказались бы в diff как «добавленные с комментарием»
   и не прошли бы проверку `check_stage.sh` «Комментарии в добавленном коде». Поведение строк не менялось.
3. **Типизация без `as`:** в `crt_shots.gd` для `Node2D`/`HurtboxComponent` использован имплицитный
   downcast-паттерн `var player: Node2D = get_tree().get_first_node_in_group(&"player")`
   (с runtime-проверкой, как в существующем `tools/smoke/mods_shots.gd:22`). Проверено: компилируется и работает.
4. **Строки `CRT resume_fx%d flat=...`** добавлены сверх 6 обязательных `CRT_SHOT` — это подтверждение
   «экран снова в бою» после закрытия паузы (шаг 5).

## Таблица «пункт задания → файл:строка»

| Пункт задания | Файл:строка |
|---|---|
| 1. Балансные константы CRT_* | `scripts/autoload/balance.gd:1172-1181` |
| 2. Шейдер: новые uniform | `assets/shaders/horror_grade.gdshader:11-21` |
| 2. Шейдер: `fragment()` (рамка, бочка, скан, блик) | `assets/shaders/horror_grade.gdshader:27-72` |
| 3. `ARENA_SCENE`, поле `_crt_flat` | `scripts/autoload/art_style.gd:13,19` |
| 3. `process_mode=ALWAYS`, подписка `Settings.changed` | `scripts/autoload/art_style.gd:25,32` |
| 3. `_apply_crt_params()` | `scripts/autoload/art_style.gd:138-164` |
| 3. Вызов `_apply_crt_params()` при создании `_grade` | `scripts/autoload/art_style.gd:132` |
| 3. `_process(delta)` — плавный переход flat | `scripts/autoload/art_style.gd:180-187` |
| 3. Геттер `crt_flat()` | `scripts/autoload/art_style.gd:167-168` |
| 4. `perf_crowd` — поля `tex_mb`/`vram_mb` | `tools/smoke/perf_crowd.gd:82` |
| 5. Витрина `crt_shots` | `tools/smoke/crt_shots.gd`, `tools/smoke/crt_shots.tscn` |

## Как проверял байт-в-байт при `crt_flat == 1.0`

Аналитически: при `crt_flat=1.0` → `k=0`, значит `inset_e=1`, `barrel_e=0`, `corner_e=0`,
`scan_e/roll_e/glare_e=0`, `pos=(SCREEN_UV-0.5)*2`, `uv=SCREEN_UV`; `sdf<0` во всех пикселях (центр крайнего
пикселя всегда внутри, т.к. `sdf≈-0.0008` на границе), поэтому ветка корпуса не берётся, `c` считается как
прежний шейдер, а `mix(1.0, smoothstep(...), k=0)` и прочие `*k`-множители дают единицу. Дополнительно кадр
паузы (`flat=1.000`) проверен по пикселям: углы тёмные и равномерные (нет светлого корпуса), т.е. экран плоский.
