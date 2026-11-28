# Карта кода для этапа Ы2 (только чтение)

Факты из репозитория на 28.11.2026. Код не менялся. Формат: `путь:строка - что там`.

## 1. Загрузка существ по расписанию и таблицы волн

- `scripts/autoload/art_style.gd:293-304` - `prewarm_enemies()`: если `is_hd()`, идёт по **всем** `Balance.ENEMIES`, берёт `info("res://assets/sprites/enemy_<id>.png")`; нет записи в манифесте - пропуск; иначе `ResourceLoader.load_threaded_request(HD_ROOT + путь)` и, при `n`, ещё `_n.png` (карта нормалей). Расписания по волнам нет - грузится всё сразу.
- `scripts/levels/main_level.gd:30` - единственный вызов `ArtStyle.prewarm_enemies()` в `_ready()` уровня (до старта волн, один раз на загрузку сцены).
- `scripts/autoload/art_style.gd:288-289` - `has_hd(path)`; `scripts/autoload/art_style.gd:281-285` - `info(path)` (пусто, если стиль не HD).
- `scripts/autoload/balance.gd:29` - `WAVE_COUNT = 15` (в комментариях при этом говорится про «20-ю волну» - `scripts/autoload/balance.gd:98` - и про элиту на волнах 11-12/14-15/17-18 - `scripts/autoload/balance.gd:99`; расхождение с `SPECIAL_WAVE_WINDOWS`).
- `scripts/autoload/balance.gd:52` - `SPECIAL_WAVE_WINDOWS = [[7,8],[10,11],[13,14]]` (в каждом окне элита или орда; последнее окно всегда элита).
- `scripts/autoload/balance.gd:84-89` - `WAVE_ENEMY_UNLOCK`: с какой волны открыт тип (всего 17 ключей; `thief` и `trash_bin` сюда не входят - спавнятся отдельно).
- `scripts/autoload/balance.gd:90-95` - `WAVE_ENEMY_WEIGHTS` (веса того же набора).
- `scripts/autoload/balance.gd:96` - `FINAL_BOSS_POOL` (7 id), `scripts/autoload/balance.gd:97` - `ELITE_POOL` (3 id: `boss_mega_hamster`, `boss_rat_queen`, `boss_roach_king`), `scripts/autoload/balance.gd:98` - `FINAL_BOSS_MAX = 2`.
- `scripts/autoload/balance.gd:58-59` - `ELITE_SPAWN_SEC = 2.0`, `FINAL_BOSS_SPAWN_SEC = 1.5`.
- `scripts/autoload/balance.gd:100-111` - `BOSS_NAMES` (10 записей).
- `scripts/autoload/balance.gd:810-866` - `ENEMIES`: 29 записей (19 обычных + 10 боссов), поля `hp/damage/speed/xp/coins/radius/group_mult/brain/anim_rows/flying/neutral/contact`.
- `scripts/systems/wave_rules.gd:123-134` - `pick_enemy_id(wave)`: взвешенный выбор только среди открытых (`wave >= WAVE_ENEMY_UNLOCK[id]`).
- `scripts/systems/wave_rules.gd:116-120` - `_weight`: вес + рост веса `spitter` после 5-й волны.
- `scripts/systems/wave_rules.gd:138-146` - `roll_special_waves()`: раскладывает `elite`/`horde` по окнам и ставит `boss` на волну `WAVE_COUNT`.
- `scripts/systems/wave_rules.gd:7-12` - длительность волны; `scripts/systems/wave_rules.gd:16-30` - число и размер групп.
- `scripts/systems/wave_manager.gd:49-60` - `wave_kind`: бесконечность - босс каждые 5 волн (`ENDLESS_BOSS_EVERY`), иначе окна/финал.
- `scripts/systems/wave_manager.gd:152-158` - `_spawn_due_groups`: выбирает тип (`_pick_limited`) и зовёт `spawner.spawn_group`.
- `scripts/systems/wave_manager.gd:162-174` - `_pick_limited`: не больше 4 живых лекарей.
- `scripts/systems/wave_manager.gd:177-193` - `_spawn_special_units`: элита из `ELITE_POOL` (одиночный спавн), на волне `boss` - 1-2 босса из перемешанного `FINAL_BOSS_POOL`.
- `scripts/systems/spawner.gd:34-42` - `spawn_group`; `scripts/systems/spawner.gd:57-59` - `spawn_single` (элита/босс); `scripts/systems/spawner.gd:79-91` - маркер-крест → очередь; `scripts/systems/spawner.gd:21-30` - выдача из `PoolManager` по `SPAWN_PER_FRAME`.
- `scripts/autoload/balance.gd:36-37` - `SPAWN_PER_FRAME = 3`, `SPAWN_POOL_WARM = 80`.
- Пул врагов для волн N..N+k: **готовой функции нет** (искал `pool`, `WAVE_ENEMY_UNLOCK` - только фильтр в `scripts/systems/wave_rules.gd:125-127`). Собирать вручную: ключи `WAVE_ENEMY_UNLOCK` с `unlock <= N+k`. Босс волны - `FINAL_BOSS_POOL`, элита - `ELITE_POOL` (`scripts/autoload/balance.gd:96-97`).

## 2. Манифест `assets/hd/manifest.json`

- `assets/hd/manifest.json` - 613 записей вида `"sprites/<имя>.png": {...}`; читается целиком в `scripts/autoload/art_style.gd:24-29`.
- `h` (колонок) и `v` (рядов): `scripts/autoload/art_style.gd:370-371` (`apply`), `scripts/autoload/art_style.gd:233-234` (пересадка героя); пишутся `tools/paint/build.py:60`.
- `scale` - мировых единиц на пиксель кадра: `scripts/autoload/art_style.gd:373` (возврат из `apply`), `scripts/autoload/art_style.gd:235`; у врага умножается на `vis` (`scripts/enemies/enemy_base.gd:142,149-150`), у героя ставится напрямую (`scripts/player/player_controller.gd:69`).
- `pixel` - фильтр текстуры: `scripts/autoload/art_style.gd:318`, `scripts/autoload/art_style.gd:372` (NEAREST против LINEAR_WITH_MIPMAPS).
- `n` - есть карта нормалей `_n.png`: `scripts/autoload/art_style.gd:303-304` (prewarm) и `scripts/autoload/art_style.gd:314-317` (CanvasTexture).
- `fps`: `scripts/enemies/enemy_base.gd:143`, `scripts/player/player_controller.gd:73`.
- `rows` - `{имя: [ряд, кадров]}`: `scripts/enemies/enemy_base.gd:145-147` (длина ходьбы), `scripts/enemies/enemy_base.gd:385-398` (смена/разовый ряд), `scripts/enemies/enemy_base.gd:703-704` (труп), `scripts/player/player_controller.gd:76` (в `HeroIdle`).
- `body_w` - ширина фигуры в мировых единицах: `scripts/enemies/enemy_base.gd:157`, `scripts/player/player_controller.gd:82` (тень).
- `foot` - от центра кадра до подошвы (мировые): `scripts/enemies/enemy_base.gd:158`, `scripts/player/player_controller.gd:72,78,82`, `scripts/player/hero_shoes.gd:103`.
- `cx` - смещение центра фигуры: `scripts/enemies/enemy_base.gd:158`, `scripts/player/player_controller.gd:82`.
- `barefoot` - герой нарисован босиком: `scripts/player/player_controller.gd:77-80` (ботинки надеваются поверх).
- `paint` - оружие нарисовано Paint-рисовалкой: `scripts/weapons/held_weapon.gd:56-57` (масштаб `HD_HELD_SCALE`).
- `repeat` - тайлинг: `scripts/autoload/art_style.gd:319-320`; `blood` - кадров крови в `ground_decals`: `scripts/enemies/enemy_base.gd:613`.
- `generic` - пишется `tools/paint/build.py:67`; в `scripts/` **не читается** (не найдено).
- `frame_w` в манифесте **нет** - это локальная переменная `scripts/enemies/enemy_base.gd:152,157`.
- Пример героя `sprites/player_hobo.png`: `{"h":8,"v":6,"scale":1.15,"fps":10,"body_w":31.05,"foot":26.45,"cx":0.0,"n":false,"pixel":true,"barefoot":true,"rows":{"side":[0,8],"back":[1,8],"front":[2,8],"idle_side":[3,8],"idle_back":[4,8],"idle_front":[5,8]}}`.
- Пример врага `sprites/enemy_cockroach.png`: `{"h":8,"v":4,"scale":1.15,"fps":12,"body_w":46.0,"foot":13.8,"cx":0.0,"n":false,"pixel":true,"barefoot":false,"rows":{"walk":[0,8],"attack":[1,6],"hurt":[2,3],"death":[3,8]}}`.
- Пример босса `sprites/enemy_boss_minion.png`: `{"h":14,"v":7,"scale":0.9639,"fps":10,"body_w":80.0,"foot":40.48,"cx":0.0,"n":false,"pixel":true,"rows":{"walk":[0,12],"attack":[1,8],"act2":[2,8],"act3":[3,8],"act4":[4,8],"hurt":[5,4],"death":[6,14]}}`.

## 3. Рисовалка `tools/paint/` и окружения

- `tools/paint/build.py:1-25` - сборка листов в `assets/hd/sprites/*.png` + запись манифеста; `OUT`, `MAN`, `SCALE = 1.15`, `PAD = 14`.
- `tools/paint/build.py:34-44` - `sheet()`: рядами, колонок = max кадров, метаданные `rows`; `tools/paint/build.py:56-62` - `emit()`: `body_w` по ширине фигуры ходьбы, `foot` из пикселей подошвы.
- `tools/paint/build.py:71-122` - `main`: герои, враги, боссы, held-оружие, иконки, снаряды; запуск `python tools/paint/build.py` (PIL+numpy; рабочий вариант `tools/_venv/py/bin/python`).
- `tools/paint/chars.py:1-3` - персонажи, рисующие ОДИН кадр; Вася: `hobo_front` `tools/paint/chars.py:46`, `hobo_back` `tools/paint/chars.py:109`, `hobo_side` `tools/paint/chars.py:155`, циклы `hero_walk` `tools/paint/chars.py:212-222`, `hero_idle` `tools/paint/chars.py:224-233`; ячейка `HW,HH = 48,56` `tools/paint/chars.py:13`, подошва `OX,OY = 7,11` `tools/paint/chars.py:14`.
- `tools/paint/build.py:73-78` - лист Васи `player_hobo`: 3 ряда ходьбы + 3 idle по 8 кадров, fps 10.
- `tools/paint/heroes.py:15` - `FOOT = 51`; `tools/paint/heroes.py:21` - `SPECS` (18 героев без Васи); `tools/paint/heroes.py:268-280` - `walk`/`idle`; `tools/paint/heroes.py:79-97`, `tools/paint/heroes.py:166-225` - локальные списки слоёв `(маска, цвет, тень)`.
- `tools/paint/enemies2.py:253-282` - общий аниматор `cycles()` (walk 8, attack 6, hurt 3, death 8); `enemies3.py` - словарь `ENEMIES`.
- `tools/paint/bosses_paint.py:1-5` - 10 боссов: один рисунок + ряды walk 12, действия по 8, hurt 4, death 14.
- `tools/paint/weapons_paint.py:451-459` - `HELD0`/`HELD` (оружие в руках); `tools/paint/shoes_paint.py:12-30` - обувь `CW,CH = 14,10`, 4 клетки.
- `tools/paint/sprites.py:1-16` - эталон стиля и реэкспорт примитивов из `tools/gen_art.py`.
- `tools/paint/paintify.py:1-8` - FLUX-эскиз → маленький спрайт; `tools/paint/bible_paint.py:1-3` - промпты → `tools/_hd_raw/paint/jobs_<группа>.json` → `tools/hd/flux_gen.py`.
- `tools/hd/flux_gen.py:1-4` - генерация по jobs.json; запуск `tools/_venv/flux/bin/python`.
- Альтернативная (пиксельная) ветка того же пути: `tools/hd/px/player_hobo.py:109` и `tools/hd/bake.py:14-33` (пишет `n:true` и `_n.png`). Текущий `player_hobo.png` - из Paint-сборки: 608x504, `n:false`; `player_hobo_n.png` лежит рядом, но манифестом не включён.
- `tools/_venv/py` - Python 3.9.6, numpy 2.0.2, pillow 11.3.0.
- `tools/_venv/flux` - Python 3.12, mflux 0.24.0, mlx 0.32.4 (FLUX локально).
- `tools/_venv/ml` - Python 3.12, torch 2.15.0, scipy 1.18.1, diffusers 0.42.1, rembg 2.0.87.
- `tools/_venv/src/TripoSR` - исходники TripoSR (`tools/hd/mesh_gen.py`).
- Библиотеки слоёв **нет** (искал `class *Layer`, `def layer`, `layers` в `tools/paint`, `tools/hd`): есть только примитивы масок `tools/gen_art.py:35-147` (`new_img`, `new_mask`, `blob`, `union`, `paint`, `dither`, `finish`) и локальные списки слоёв в `tools/paint/heroes.py:166-225`.

## 4. Герой: лист, обувь, анимации

- `scripts/systems/character_library.gd:171-177` - `sprite_sheet(id)`: `res://assets/sprites/player_<id>.png`; комментарий «4x3» устарел (фактически 8x6).
- `scripts/systems/character_library.gd:81-82` - `ids()` = `Balance.CHARACTER_ORDER`; `scripts/autoload/balance.gd:1111` - 19 героев, `scripts/autoload/balance.gd:1112` - `CHARACTERS`.
- `scripts/player/player_controller.gd:63-82` - загрузка листа: текстура, `ArtStyle.apply` (масштаб), fps, `HeroIdle`, `barefoot`, кольцо и тень.
- Формат листа героя: 8 колонок x 6 рядов (48 кадров), ячейка 76x84 px (48x56 + поля 14), `scale 1.15`; ряды: 0 `side` (смотрит влево), 1 `back`, 2 `front`, 3-5 `idle_*`; по 8 кадров, fps 10 (`tools/paint/build.py:73-77`).
- `scripts/components/frame_animator_component.gd:14-22` - `row`, `row_frames`, разовый ряд; `scripts/components/frame_animator_component.gd:34-45` - кадр = `row * hframes + col`; `scripts/components/frame_animator_component.gd:57-66` - `play_once`.
- `scripts/player/player_controller.gd:129-139` - выбор ряда по направлению (0 бок, 1 спина, 2 лицо).
- `scripts/player/hero_idle.gd:29-53` - простой: `idle_<вид>` + случайные `act_<вид>_*` (в манифесте героев рядов `act_*` **нет**); `scripts/player/hero_idle.gd:56-60` - `_use_row`.
- Атака героя - не кадры героя, а анимация оружия: `scripts/weapons/held_weapon.gd:77-98` (отдача/вспышка), `scripts/weapons/held_weapon.gd:187-209` (`_place`: взмах, отдача).
- Урон героя: `scripts/player/player_controller.gd:367-372` (`_on_hurt`: прерывает простой, хроматическая вспышка); ряда `hurt` у героя нет.
- Смерть героя: `scripts/player/player_controller.gd:500-505` (`_on_died`: `hide()`, физика off, событие); ряда `death` у героя нет.
- `scripts/player/hero_shoes.gd:8-13` - `STEP_FPS = 8`, `SIDE_GAP_K = 0.22`, `FRONT_GAP_K = 0.5`, `_cw/_ch` (клетка листа обуви).
- `scripts/player/hero_shoes.gd:43-52` - `set_hero`: `res://assets/sprites/shoes_<герой>.png`, `_cw = width/4`, `_ch = height`.
- `scripts/player/hero_shoes.gd:90-127` - раскладка: `bottom` из `hd_bottom` (манифестный `foot`) или `HeroFeet.bottom`; масштаб `k = HD_SHOE_SCALE`; регион `[бок/анфас] x [цвет/серый]`; заливка заряда снизу вверх.
- `scripts/autoload/balance.gd:1170` - `HD_SHOE_SCALE = 1.15`; файлы `assets/hd/sprites/shoes_<герой>.png` 56x10, запись в манифесте `generic`, без `body_w/foot`.
- `scripts/systems/hero_feet.gd:6-30` - `BOTTOM` (сгенерировано `tools/gen_shoes.py`) - низ ступней по рядам для пиксельного стиля.
- От размера кадра героя зависят: масштаб спрайта (`scale` манифеста, 1.15), позиция ботинок (`foot` манифеста 26.45 и клетка 14x10), кольцо/тень (`foot`, `body_w`), а хитбокс - нет (см. п.6).

## 5. Оружие в руках и предметы на теле

- `scripts/weapons/held_weapon.gd:9-23` - `RING_X = 23.0`, `RING_Y = 16.0`, `FIRST_ANGLE = 0.5`, `HELD_SCALE = 0.62`, `RECOIL_PX`, `SNAP_RAD`, `ANIM_STEP_SEC = 0.14`.
- `scripts/weapons/held_weapon.gd:42-69` - `_ready`: угол слота `FIRST_ANGLE + TAU*slot/slot_count`, `_home` на эллипсе, загрузка `held_<id>.png`, слой `HeldBack` для верхних.
- `scripts/weapons/held_weapon.gd:52-57` - HD: `_held_scale = HELD_SCALE * (высота пиксельного / высота HD)`; при `paint` - `Balance.HD_HELD_SCALE`.
- `scripts/autoload/balance.gd:1164` - `HD_HELD_SCALE = 0.58` (комментарий «32 px» устарел: файлы 40x40).
- `scripts/weapons/held_weapon.gd:187-209` - `_place`: шаг поворота 45°, взмах/отдача, позиция в руке; `scripts/weapons/held_weapon.gd:212-223` - нарезка листа на кадры.
- `scripts/autoload/balance.gd:685` - `WEAPON_SLOTS = 6`; `scripts/player/player_controller.gd:318-321` - `HeldWeapon` с `slot_index`/`slot_count`.
- `scripts/systems/item_library.gd:64-107` - `_SLOTS`: 31 id в слоты `head/face/chest/back/hand_l/hand_r/feet`; `scripts/systems/item_library.gd:178-179` - `slot(id)`.
- `scripts/player/player_items_visual.gd:7-14` - `ICON_SCALE = 0.5`, `SLOT_SCALE {head:1.0}`, `SLOT_OFFSETS` только `head (0,-13)` и `face (0,-4)` (в локальных единицах игрока, не масштабируются `scale` героя).
- `scripts/player/player_items_visual.gd:33-72` - `_rebuild`: рисует только слоты из `SLOT_OFFSETS`, остальные пропускает; трофейная шапка `(0,-15)`; `scripts/player/player_items_visual.gd:80-93` - `_layout` (зеркало, покачивание).
- `scripts/player/player_controller.gd:81` - в HD `$ItemsVisual.visible = false`: сейчас **на теле ничего не рисуется** (ни шапки, ни трофей).

## 6. Размер и хитбокс

- `scripts/enemies/enemy_base.gd:6` - `BASE_RADIUS = 6.0`; `scripts/enemies/enemy_base.gd:24` - `_sep_radius`.
- `scripts/enemies/enemy_base.gd:112-159` - `setup`: `hd = ArtStyle.info(...)`, `tex_scale = ArtStyle.apply(...)` (это `scale` манифеста), `vis = mod_size * (ENEMY_VISUAL_SCALE | BOSS_VISUAL_SCALE)`, `_sprite.scale = vis * tex_scale`.
- `scripts/enemies/enemy_base.gd:152` - `frame_w = ширина_текстуры / hframes * vis`; `scripts/enemies/enemy_base.gd:157` - в HD `frame_w = body_w * vis`; `scripts/enemies/enemy_base.gd:158` - тень по `body_w/foot/cx`.
- `scripts/enemies/enemy_base.gd:159` - `_apply_size(radius * mod_size, max(radius * mod_size, frame_w * ENEMY_BODY_FILL), frame_w)`.
- `scripts/enemies/enemy_base.gd:431-444` - `_apply_size`: тело-круг = `radius`, `_sep_radius = body_radius`, hurtbox-квадрат = `max(14*k, frame_w*0.6)`, hitbox = `12*k`.
- `scripts/enemies/enemy_base.gd:252` - расталкивание по `_sep_radius`; `scripts/enemies/enemy_base.gd:313` - размер вспышки `_sep_radius/7`.
- `scripts/autoload/balance.gd:510-511` - `BOSS_VISUAL_SCALE = 0.9`, `ENEMY_VISUAL_SCALE = 0.8`; `scripts/autoload/balance.gd:514` - `ENEMY_BODY_FILL = 0.36`.
- `scripts/autoload/balance.gd:63` - `ENEMY_HP_MULT`; `scripts/enemies/enemy_base.gd:148-150` - размер босса не режется модификатором `enemy_size` (у него есть `anim_rows`).
- Игрок: `scenes/player/player.tscn:11-16,46-59` - фиксированные формы: тело `Rectangle 14x14`, hurtbox `16x16`; `scripts/player/player_controller.gd:69-70` - только масштаб спрайта (`ArtStyle.apply`), хитбокс не меняется; аналога `_apply_size` в `scripts/player/` нет (не найдено).
- Мировой размер: герой 76x84 px * 1.15 = 87.4x96.6 единиц; обычный враг - кадр из манифеста (напр. 72x60) * 1.15 * 0.8 (`ENEMY_VISUAL_SCALE`); босс - кадр * свой `scale` из манифеста (0.81-1.075, посчитан под нужную ширину) * 0.9 (`BOSS_VISUAL_SCALE`).

## 7. Витрина и съёмка боя в рамке ТВ

- `tools/smoke/showcase.tscn` - одна нода `Showcase` со скриптом (4 строки).
- `tools/smoke/showcase.gd:5-8` - `CELL = 80x64`, `SCALE = 3`, `WEAPON_ORDER` (21 оружие).
- `tools/smoke/showcase.gd:19-62` - `_snap`: `SubViewport` 80x64, игрок, подпись, эмит `fired`, возврат `Image`; `tools/smoke/showcase.gd:65-73` - `_sheet` сохраняет PNG (x3, NEAREST).
- `tools/smoke/showcase.gd:76-139` - что показывает: предметы по одному, 1-6 оружий (покой/выстрел, лицо/бок), пачки оружия, одетый герой, все герои, обводки тиров; итог - `tools/_preview/showcase_items.png`, `showcase_weapons.png`, `showcase_weapons2.png`, `showcase_weapons3.png`, `showcase_dressed.png`, `showcase_heroes.png`, `showcase_tiers.png`; печатает `SHOWCASE DONE`.
- Переменных окружения в `showcase.gd` нет; запуск: сцена `res://tools/smoke/showcase.tscn`.
- `tools/smoke/crt_shots.gd:6-11` - `Settings.art_style = "new"`, `impact = 1`, `Profile.sandbox`.
- `tools/smoke/crt_shots.gd:16-41` - грузит `scenes/levels/main.tscn`, жмёт `1`, ставит героя `hobo`, 6 оружий, волну 8, 12 типов врагов по 10 (120 штук), неуязвимость.
- `tools/smoke/crt_shots.gd:42-56` - цикл `fx_quality` 0/1/2: снимок боя, Esc, снимок паузы; `tools/smoke/crt_shots.gd:73-74` - пишет `tools/_preview/crt/combat_fx<N>.png` и `pause_fx<N>.png` через текстуру корневого окна (нужен оконный режим 1280x720, `project.godot:37-41`).
- Godot: `$HOME/Library/Application Support/Steam/steamapps/common/Godot Engine/Godot.app/Contents/MacOS/Godot` (из `docs/plans/Y1_spec.md:84`).

## 8. Враги и боссы: файлы, кадры, манифест

Формат строки: файл `assets/hd/sprites/<имя>.png` - лист WxH, кадр WxH, `h`x`v` (кадров в рядах), scale, body_w, foot, ряды.
- `enemy_blinker.png` - 576x352, кадр 72x88, 8x4 (8/6/3/8), 1.15, 43.7, 18.4.
- `enemy_bruiser.png` - 640x352, 80x88, 8x4, 1.15, 57.5, 23.0.
- `enemy_charger.png` - 704x304, 88x76, 8x4, 1.15, 60.95, 13.8.
- `enemy_chaser.png` - 608x288, 76x72, 8x4, 1.15, 41.4, 21.5 (летает).
- `enemy_cockroach.png` - 576x240, 72x60, 8x4, 1.15, 46.0, 13.8.
- `enemy_egg.png` - 576x320, 72x80, 8x4, 1.15, 34.5, 23.0.
- `enemy_glutton.png` - 704x336, 88x84, 8x4, 1.15, 67.85, 20.7.
- `enemy_healer.png` - 608x352, 76x88, 8x4, 1.15, 42.55, 18.4.
- `enemy_looter.png` - 608x320, 76x80, 8x4, 1.15, 49.45, 16.1.
- `enemy_mamka.png` - 704x368, 88x92, 8x4, 1.15, 69.0, 23.0.
- `enemy_microbe.png` - 576x288, 72x72, 8x4, 1.15, 43.7, 17.25.
- `enemy_mirror.png` - 640x368, 80x92, 8x4, 1.15, 59.8, 21.85.
- `enemy_npc_bot.png` - 544x352, 68x88, 8x4, 1.15, 37.95, 27.6.
- `enemy_shield_bearer.png` - 640x352, 80x88, 8x4, 1.15, 43.7, 18.4.
- `enemy_spitter.png` - 608x288, 76x72, 8x4, 1.15, 36.8, 11.5.
- `enemy_squid_gopnik.png` - 576x336, 72x84, 8x4, 1.15, 36.8, 24.15.
- `enemy_thief.png` - 576x320, 72x80, 8x4, 1.15, 50.6, 16.1.
- `enemy_trash_bin.png` - 576x336, 72x84, 8x4, 1.15, 37.95, 18.4 (нейтральный бак).
- `enemy_wifi_ghost.png` - 608x320, 76x80, 8x4, 1.15, 43.7, 33.0 (летает).
- Плюс 4 «начинки» бака: `enemy_trash_bin_0..3.png` - 152x42, кадр 38x42, 4x1, 1.0, 38.0, 20.0, `generic`.
- Боссы (все 14 колонок, fps 10, ряды walk 12 / attack 8 / act2..actN 8 / hurt 4 / death 14):
- `enemy_boss_mega_hamster.png` - 1960x924, кадр 140x132, v7, 1.0127, 80.0, 46.58.
- `enemy_boss_zakhar.png` - 1960x1184, 140x148, v8 (есть act5), 0.8958, 86.0, 48.38.
- `enemy_boss_rat_queen.png` - 1960x924, 140x132, v7, 0.8421, 80.0, 38.74.
- `enemy_boss_roach_king.png` - 1960x1036, 140x148, v7, 0.9655, 84.0, 52.14.
- `enemy_boss_trash_golem.png` - 1960x1092, 140x156, v7, 0.8932, 92.0, 51.81.
- `enemy_boss_pigeon_papa.png` - 1960x980, 140x140, v7, 0.8155, 84.0, 50.78.
- `enemy_boss_mother_in_law.png` - 1960x1036, 140x148, v7, 0.9348, 86.0, 50.48.
- `enemy_boss_uk.png` - 1960x1092, 140x156, v7, 1.075, 86.0, 62.35.
- `enemy_boss_blue_whale.png` - 2184x868, 156x124, v7, 0.8103, 94.0, 34.03.
- `enemy_boss_minion.png` - 1736x868, 124x124, v7, 0.9639, 80.0, 40.48.
- Сверка: 19 обычных типов (`squid_gopnik, microbe, npc_bot, cockroach, wifi_ghost, chaser, charger, spitter, bruiser, looter, healer, egg, mamka, glutton, blinker, shield_bearer, mirror, thief, trash_bin`) и 10 боссов - совпадает с заданием.
- 3 самых простых врага по размеру листа/кадров: `cockroach` (138 тыс. px, кадр 72x60), `microbe` (166 тыс., 72x72), `spitter` (175 тыс., 76x72); все 8x4, 25 занятых кадров, fps 12. (`chaser` того же порядка, но летающий.)
- 1 босс для эталона: `boss_minion` - самый маленький лист (1736x868) и кадр (124x124), при этом полный набор 7 рядов, как у остальных.
- Ряды босса выбираются мозгом: `scripts/enemies/brains/boss_brain.gd:31-32` (`start_cast(row, ...)`), `scripts/enemies/brains/boss_golem_brain.gd:10-14` (константы `ROW_*`); труп - `scripts/enemies/enemy_base.gd:703-704`.

## Замечания для спецификации

- Расписания загрузки по волнам нет: `prewarm_enemies` грузит все листы врагов на старте уровня (`scripts/autoload/art_style.gd:293-304`, `scripts/levels/main_level.gd:30`).
- В HD на теле героя ничего не рисуется: `scripts/player/player_controller.gd:81` выключает `ItemsVisual`; смещения `head/face` есть, но только для пиксельного стиля.
- `frame_w` нет в манифесте; ширина тела берётся из `body_w` (HD) или из кадра (пиксель).
- Расхождение: `WAVE_COUNT = 15`, а в комментариях сказано «20-я волна» (`scripts/autoload/balance.gd:98`) и «элита на волнах 11-12, 14-15, 17-18» (`scripts/autoload/balance.gd:99`), хотя окна - `[[7,8],[10,11],[13,14]]` (`scripts/autoload/balance.gd:52`).
- Оружие в руках не зависит от размера героя: кольцо `RING_X/RING_Y` фиксировано (`scripts/weapons/held_weapon.gd:9-10`), масштаб только от высоты листа и `paint`.
