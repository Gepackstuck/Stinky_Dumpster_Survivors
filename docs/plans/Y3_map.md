# Карта кода для этапа Ы3 (только чтение)

Факты из репозитория на 28.11.2026. Код не менялся. Формат: `путь:строка - что там`.

## 1. Главное меню

- `scenes/ui/main_menu.tscn:1-10` - в сцене одна нода `MainMenu` (`Control`, anchors_preset 15, full-rect) и скрипт; больше ничего нет, весь интерфейс строится кодом.
- `scripts/ui/main_menu.gd:33-34` - `_ready`: `AudioManager.play_music(&"menu")`.
- `scripts/ui/main_menu.gd:8` - `SCREEN = Vector2(480, 270)`; координаты всех элементов меню заданы в этих единицах.
- `scripts/ui/main_menu.gd:35-39` - фон: `ColorRect` цвета `(0.05, 0.07, 0.05)` на `PRESET_FULL_RECT`.
- `scripts/ui/main_menu.gd:40-47` - второй слой фона: `TextureRect` с `ground_tile.png`, `STRETCH_TILE`, NEAREST, `modulate (0.32, 0.4, 0.3)`, `size = SCREEN`; картинка 128x128 (`assets/sprites/ground_tile.png`).
- `scripts/ui/main_menu.gd:48-50` - три заголовка `_title(...)`: «ПОМОЙКА», «SURVIVORS», `MENU_TAGLINE`.
- `scripts/ui/main_menu.gd:51-59` - герой на фоне: `Sprite2D` с `player.png`, `hframes=4`, `vframes=3`, `frame=8`, `scale 2`, позиция `(240, 112)`.
- `scripts/ui/main_menu.gd:60-64` - раскладка зависит от `GameState.has_saved_run()`: `top` 116/124, `step` 19/21, список `focus_order`.
- `scripts/ui/main_menu.gd:65-75` - кнопки: ПРОДОЛЖИТЬ (только с сейвом), ИГРАТЬ, ЕЖЕДНЕВКА, «РЕЖИМЫ», БЕСТИАРИЙ, НАСТРОЙКИ, ВЫХОД; высота 17/20.
- `scripts/ui/main_menu.gd:78-82` - ПРОДОЛЖИТЬ: `GameState.begin_resume()` → `SceneFlow.go("res://scenes/levels/main.tscn", Vector2.DOWN)`, минуя кладбище.
- `scripts/ui/main_menu.gd:83-92` - каждому `Button` ставится своя рамка `UI_BUTTONS.skin(button, вариант 0-5)`; на ЕЖЕДНЕВКЕ дописывается лучший результат `Profile.daily_best`.
- `scripts/ui/main_menu.gd:93-100` - НАСТРОЙКИ → `_open_settings`, БЕСТИАРИЙ → `_open_bestiary`, ИГРАТЬ → сброс `daily/seed_word/mode` и `SceneFlow.go(GRAVEYARD_SCENE, DOWN)`, ВЫХОД → `get_tree().quit()`.
- `scripts/ui/main_menu.gd:101-103` - `UI_BUTTONS.add_focus_arrows(focus_order)`, фокус на первой кнопке, подсказка `MENU_HINT` на y=254.
- `scripts/ui/main_menu.gd:106-127` - `_title()` (Label 480x12, шрифт темы) и `_button()` (Button 180x28 по центру).
- `scripts/ui/main_menu.gd:131-138` - `_start_daily()`: сид дня `GameState.today_seed()`, герой по остатку, опасность `Balance.DAILY_DANGER`, сразу `main.tscn`.
- `scripts/ui/main_menu.gd:141-157` - `_open_modes()`: `ModesPanel`, сигналы `closed`/`chosen`; `chosen("seed")` открывает ввод сида, иначе пишет `GameState.mode` и идёт на кладбище.
- `scripts/ui/main_menu.gd:166-177` - `_open_seed()`: `SeedPanel`, `chosen(word)` → `GameState.seed_word` и кладбище.
- `scripts/ui/main_menu.gd:180-186` - `_open_settings()`: `SettingsPanel` в `add_child`, `closed` освобождает и возвращает фокус.
- `scripts/ui/main_menu.gd:189-195` - `_open_bestiary()`: `Bestiary` (`preload` строка 6) так же.
- `scripts/ui/main_menu.gd:218-221` - покачивание героя: `sin(_time*5)`, кадр `8 + int(_time*4)%4`.
- Панели как узлы: `scripts/ui/settings_panel.gd:16`, `scripts/ui/modes_panel.gd:24`, `scripts/ui/seed_panel.gd:16` - `set_anchors_preset(PRESET_FULL_RECT)`; `scripts/ui/bestiary.gd:33-35` - фиксированный `size 480x270`, `z_index 100`, `MOUSE_FILTER_STOP`.
- `scripts/ui/notes_panel.gd:11`, `scripts/ui/kennel_panel.gd:20` - тоже full-rect, но открываются из кладбища, не из меню.
- Размер окна меню **не читает**: запросов `get_viewport_rect`/`get_visible_rect` в `scripts/ui/main_menu.gd` нет; подстройка только anchors (фон) и абсолютные координаты (кнопки, тексты).

## 2. Переходы между сценами

- `scripts/autoload/scene_flow.gd:1-4` - autoload `SceneFlow` типа `CanvasLayer`, комментарий про «старый кадр уезжает».
- `scripts/autoload/scene_flow.gd:6` - `SLIDE_SEC = 0.55`; `:12-14` - `layer = 200`, `PROCESS_MODE_ALWAYS`.
- `scripts/autoload/scene_flow.gd:9` - флаг `from_arena` («на кладбище пришли через ворота арены»).
- `scripts/autoload/scene_flow.gd:20-35` - `go(path, direction)`: защита `_busy`, снятие паузы, снимок кадра `get_viewport().get_texture().get_image()`, `TextureRect`-крышка на весь экран, `change_scene_to_file`.
- `scripts/autoload/scene_flow.gd:36-45` - ждёт 2 кадра, затем tween: сдвиг крышки на `-direction * size` либо `modulate:a` до 0 при `Vector2.ZERO` (то есть затемнение есть, отдельной анимации-вспышки нет).
- `scripts/autoload/scene_flow.gd:17-19` - соглашение: на арену едем `Vector2.DOWN`, с арены и в меню - `Vector2.UP`.
- Установка `from_arena`: `scripts/ui/death_screen.gd:302-303`, `scripts/ui/victory_cutscene.gd:105-106`, `scripts/levels/win_gate.gd:54-55`; чтение и сброс: `scripts/ui/graveyard.gd:108-110`.
- `scripts/ui/graveyard.gd:9` - `GAME_SCENE = "res://scenes/levels/main.tscn"`; `:290-293` - `_to_menu()` → `SceneFlow.go(MENU_SCENE, UP)`.
- `scripts/ui/graveyard.gd:739-763` - `_choose()`: пишет `Profile.selected`, `Profile.save()`, `GameState.character`, `GameState.danger`, `GameState.daily = false`, `Profile.last_danger`, ведёт героя дорожкой и в конце `SceneFlow.go(GAME_SCENE, DOWN)`. Режим/сид кладбище не передаёт: они уже в `GameState` (`mode`, `seed_word`, `daily`, `daily_seed`).
- `scripts/ui/main_menu.gd:95-99` - ИГРАТЬ чистит `daily`, `seed_word`, `mode`; `:152-154` - в режиме «дуэль» заранее ставится общий случайный сид.
- `scripts/ui/pause_menu.gd:68` - из паузы сразу в меню (`UP`), минуя кладбище.
- `scripts/levels/main_level.gd:69-76` - `_open_gate()` по `run_won` создаёт `win_gate.gd` внизу арены, победа уходит через ворота (`win_gate.gd:51-55`).

## 3. Старт арены

- `scripts/levels/main_level.gd:4` - `ENTER_SEC = 0.8`.
- `scripts/levels/main_level.gd:10-12` - `_enter_tree()` до `_ready()` детей: `GameState.reset_run()`.
- `scripts/levels/main_level.gd:15-17` - `_ready`: размер корня = `Balance.ARENA_SIZE` (квадрат), затем `_enter_from_top()` без `await`.
- `scripts/levels/main_level.gd:18-30` - после входа (сразу, не дожидаясь tween): `CompanionManager`, `BottleGrenades`, `Graffiti`, `DuelScreen`, `BuddyKeeper`; в HD - `HdAtmosphere`, `y_sort`, `ArenaProps`.
- `scripts/levels/main_level.gd:54-65` - `_enter_from_top()`: позиция героя `(center.x, 6)`, `set_physics_process(false)` (это и есть блокировка управления: движение и рывок читают ввод в `_physics_process`, `scripts/player/player_controller.gd:107-111`), аниматор в ряд 2 (анфас), tween в центр за `ENTER_SEC`, затем `set_physics_process(true)`.
- `scripts/levels/main_level.gd:31-33` - `ArtStyle.prewarm_wave(1, ...)`, подписка `wave_started` → прогрев, `run_won` → ворота.
- `scripts/levels/main_level.gd:34-37` - если у героя есть стартовое оружие: `weapons_changed.emit()` и `perk_chosen.emit("w_<id>")` - это и запускает первую волну, ещё во время входа.
- `scripts/systems/wave_manager.gd:39-45` - первая волна стартует по первому `perk_chosen` (`CONNECT_ONE_SHOT` → `_start_wave(1)`); при продолжении из сейва - сразу `_start_wave(resume_wave+1)`.
- `scripts/systems/wave_manager.gd:124-150` - `_start_wave(wave)`: баннер, музыка, спавн групп.
- Если оружия нет: `scripts/ui/level_up_screen.gd:314-321` - `_show_start_choice()`, `:323+` - карточки из `PerkLibrary.START_WEAPONS` (`scripts/systems/perk_library.gd:32`), выбор идёт через `game_state.gd:239-246` (`apply_perk`) и `:249-256` (`add_weapon`), оба эмитят `perk_chosen`.
- Конец входа - только `set_physics_process(true)`; вспышки/помех на входе сейчас нет (кандидат: `art_style.gd:113-117` `pulse_aberration`).

## 4. Экран ТВ и рамка

- `scripts/autoload/art_style.gd:120-134` - `_apply_grade()`: в HD создаёт `CanvasLayer` `layer = 120`, `PROCESS_MODE_ALWAYS`, внутри `ColorRect` на full-rect с `ShaderMaterial` `horror_grade.gdshader`, кладёт в `get_tree().root`; слой 120 выше HUD (`scenes/ui/hud.tscn:22` - `layer = 5`) и накрывает игру и интерфейс во **всех** сценах.
- `scripts/autoload/art_style.gd:19` - `var _crt_flat: float = 1.0`; `:169-170` - только геттер `crt_flat()`, сеттера нет.
- `scripts/autoload/art_style.gd:182-189` - `_process`: цель `0.0` (плоско) **только** если сцена - `main.tscn` и игра не на паузе; в меню, на кладбище, в любой другой сцене цель `1.0`; `move_toward` за `Balance.CRT_FLAT_SEC`, результат уходит в `crt_flat`.
- `scripts/autoload/art_style.gd:140-166` - `_apply_crt_params()`: `inset`, `corner_radius`, `scan_lines`, `roll_period`, `roll_sec` из `Balance` и пресеты `fx_quality` 0/1/2 (barrel, scan, roll, flicker, glare).
- `scripts/autoload/art_style.gd:34` - параметры переставляются по сигналу `Settings.changed`.
- `scripts/autoload/balance.gd:1173-1182` - `CRT_INSET 0.93`, `CRT_BARREL 0.03`, `CRT_CORNER_RADIUS 0.10`, `CRT_SCAN_ALPHA 0.08`, `CRT_SCAN_LINES 270`, `CRT_FLAT_SEC 0.25`, `CRT_ROLL_PERIOD 12`, `CRT_ROLL_SEC 2.5`, `CRT_FLICKER 0.01`, `CRT_GLARE 0.035`.
- `assets/shaders/horror_grade.gdshader:5` - единственный сэмплер кадра `screen_tex`; текстур для «комнаты»/корпуса в шейдере нет.
- `assets/shaders/horror_grade.gdshader:28-38` - `aspect` из `SCREEN_PIXEL_SIZE`; `k = 1 - crt_flat`; `inset_e = mix(1.0, inset, k)`; `pos = (SCREEN_UV - 0.5) * 2.0 / inset_e`: картинка занимает центральные `inset` (93%) по обеим осям, центр не искажается.
- `assets/shaders/horror_grade.gdshader:41-43` - внутри картинки проверка SDF со скруглением углов и `uv` в [0,1].
- `assets/shaders/horror_grade.gdshader:44-48` - **вне** картинки (полоса 7% и углы) рисуется процедурный тёмный градиент `mix(vec3(0.10,0.095,0.085), vec3(0.04,0.04,0.035), SCREEN_UV.y)` плюс блик в левом верхнем углу; рамка корпуса как таковая не рисуется.
- `assets/shaders/horror_grade.gdshader:49-71` - внутри: хроматика по краю, снег/дрожание, скан-линии (270 линий), полоса прокрутки, блик, мягкая кромка `smoothstep(0.0, 0.006, -sdf)`.
- Итог по включению «вне арены»: сейчас вне арены ЭЛТ **выключен целиком** (и бочка, и inset, и рамка) - картинка на весь экран. Чтобы получить рамку в меню, нужно менять `art_style.gd:184-188` (сейчас выбор только по `scene_file_path == ARENA_SCENE`).
- Читатель `crt_flat()` в коде один: `tools/smoke/crt_shots.gd:48,53,56` (печатает `flat=`; см. `docs/plans/Y1_verify_report.md:100-105`); больше его никто не вызывает.
- Вывести текстуру комнаты вокруг экрана: в шейдере нет uniform-текстуры и UV для внешней области - только `screen_tex`; внешняя область считается формулой (`:44-48`), поэтому «комната картинкой» без правки шейдера/новой ноды невозможна.

## 5. Ультравайд

- `project.godot:37-38` - `window/size/viewport_width=480`, `viewport_height=270`.
- `project.godot:39` - `window/size/mode=3` (полноэкранный запуск).
- `project.godot:40-41` - `window_width_override=1280`, `window_height_override=720`.
- `project.godot:42` - `window/stretch/mode="canvas_items"`; ключей `display/window/stretch/aspect` и `stretch/scale` в `project.godot` **нет** (не переопределены).
- Замер в репозитории: `docs/plans/Y1_verify_report.md:113` - на мониторе 3440x1440 (macOS отдаёт окно 6880x2880) снимок кадра = 5120x2880, «контент 16:9 режется»; то есть игровая картинка остаётся 16:9 и не расширяется под ширину окна.
- `scripts/autoload/balance.gd:6` - `ARENA_SIZE = 1400` (квадрат); `:506` - `ARENA_BORDER_THICKNESS = 160`.
- `scripts/autoload/balance.gd:517` - `CAMERA_ZOOM = 0.8`; `:1172` - `HD_ZOOM_MULT = 0.52`; фактический зум в HD `0.8 * 0.52 = 0.416` (`scripts/player/player_controller.gd:46`), то есть в кадре примерно 480/0.416 ≈ 1154 мировых единиц по ширине при 16:9.
- `scripts/player/player_controller.gd:40-50` - камера: сглаживание, зум, лимиты по арене (`-border .. ARENA_SIZE + border`), за арену камера не уходит.
- `scripts/effects/hd_atmosphere.gd:42` - аспект для виньетки/тумана берётся из `get_viewport().get_visible_rect().size.aspect()`; `scripts/effects/screen_fx.gd:32` и `scripts/systems/wave_modifiers.gd:429,449` - `screen_px` из того же источника.
- Где вычисляется окно картинки ЭЛТ: только в шейдере (`horror_grade.gdshader:30,36-38`) из `SCREEN_UV` и `inset`; в GDScript размеров рамки нет, `Balance.CRT_INSET` - доля, не пиксели. Скан-линии заданы числом 270 (`horror_grade.gdshader:16,62`), а не от высоты окна.
- Готовой поддержки «шире 16:9» (расширение viewport, отдельная фоновая сцена, полосы-заглушки своей рисовкой) в коде **не найдено** (искал `aspect`, `viewport_width`, `content_scale`, `STRETCH_ASPECT`, `ultrawide`).

## 6. Рисовалка фонов

- `tools/paint/build.py:20-25` - константы сборки: `OUT = assets/hd/sprites`, `MAN = assets/hd/manifest.json`, `SCALE = 1.15`, `PAD = 14`.
- `tools/paint/build.py:71-122` - `__main__`: герои/враги/боссы/оружие/иконки/снаряды; `:122` - запись манифеста целиком (`json.dump`).
- `tools/paint/build_y2.py:1-8` - сборка плотностей d64/d96, дописывает записи `sprites/<имя>_<d>.png`; `:121` - `json.dump`.
- `tools/paint/neon_frames_paint.py:273-282` - экспорт `assets/hd/ui/*.png` и дописывание `ui/<name>.png` в манифест (`{"h":1,"v":1,"scale":1.0,"pixel":True}`) только для `button*`, `card_frames`, `death_panels`, `banners`.
- `tools/paint/shoes_paint.py:142` - третий писатель манифеста (обувь).
- Манифест сейчас: 623 записи, из них 402 `ui/*` и 221 `sprites/*` (`assets/hd/manifest.json`).
- Крупные полотна, которые уже есть (размеры в px): `assets/hd/ui/banners.png` 5120x416, `assets/hd/ui/death_panels.png` 5760x1280, `assets/hd/ui/card_frames.png` 3584x2400, `assets/hd/ui/victory_sky.png` 480x270, `assets/hd/ui/victory_far.png` 720x120, `assets/hd/ui/victory_near.png` 720x150, `assets/hd/ui/victory_road.png` 480x90, `assets/ui/death_panels.png` 1440x160.
- Пример рисовалки крупного полотна: `tools/paint/frames_paint.py:1-15` (`K = 4`, холст `112*K x 150*K`, numpy-шум, SDF), `tools/paint/ui_frames_paint.py:1-15` (кнопки/панели/плашки, тоже x4); `tools/gen_victory.py:1-7` - небо 480x270 и два слоя 720x120/720x150.
- Фон меню/кладбища сейчас: тайл `assets/sprites/ground_tile.png` 128x128, `STRETCH_TILE` (`scripts/ui/main_menu.gd:40-47`, `scripts/ui/graveyard.gd:325-333`); в HD та же картинка подменяется на `assets/hd/sprites/ground_tile.png` 256x256, запись в манифесте `sprites/ground_tile.png` = `{"h":1,"n":true,"pixel":true,"repeat":true,"scale":0.3}`.
- Пол арены: `scripts/levels/ground.gd:15-25` - `Sprite2D` с region по всей арене, в HD `ArtStyle.apply` даёт `scale 0.3` и тайлинг; тайл-генератор реалистичного пола - `tools/hd/ground.py:1-20` (бесшовная плитка из картинки модели, `WORLD = 150`).
- Дерево/декор помойки: `assets/hd/props/*.png` (самые крупные `container` 182x237, `car_wreck` 200x174, `trash_pile` 143x149) + `assets/hd/props.json` (`w/h/world_w`, свет у лампы и бочки); код: `scripts/levels/arena_props.gd`.
- Библиотека слоёв для крупных полотен: `tools/paint/layers.py:1-10` - 8 слоёв по разделу 4, холст в «прежних» координатах с множителем плотности `k` (сейчас применяется к существам).
- Нужен ли манифест: `scripts/autoload/art_style.gd:330-345` (`tex`) выбирает файл из `assets/hd/` только если путь есть в манифесте; без записи вернётся исходный путь. `scripts/autoload/art_style.gd:274-280` (`big_icon`) грузит `assets/hd/icons/<name>.png` **без** манифеста (так сделаны перки и предметы, `scripts/systems/perk_library.gd:99`, `scripts/systems/item_library.gd:189`). `scripts/systems/tex.gd:5-12` - загрузка напрямую с диска, если PNG ещё не импортирован редактором.
- Автоподмена текстур интерфейса по манифесту: `scripts/autoload/art_style.gd:175-215` (`_on_node_added`/`_reskin`) - срабатывает только при наличии записи `assets/<тот же путь>` в манифесте.

## 7. OSD-шрифт и значки

- `project.godot:46` - тема проекта: `gui/theme/custom="res://assets/ui/theme.tres"`.
- `assets/ui/theme.tres` - `default_font = assets/fonts/pixel_font.fnt`, `default_font_size = 8`, цвета Label и тень.
- `assets/fonts/pixel_font.fnt` - 149 глифов, из них 66 кириллических, `size=8`, без сглаживания (`aa=0`), страница `pixel_font.png`; `assets/fonts/pixel_font_small.fnt` - 16 глифов: пробел, точка, цифры 0-9 и 4 кириллические буквы.
- `assets/hd/ui/theme_hd.tres` - `default_font = assets/hd/fonts/horror_font.fnt`, `default_font_size = 8`; сам шрифт `size=64`, `aa=1` (гладкий), 149 глифов, 66 кириллических.
- `scripts/autoload/art_style.gd:39-50` - `apply_ui()`: берёт `default_font` из HD-темы и ставит его в тему проекта **в обоих стилях**, копирует цвета Label, включает LINEAR по умолчанию (спрайты сами ставят NEAREST).
- `scripts/ui/ui_buttons.gd:10-34` - `skin()`: рамки кнопок - `StyleBoxTexture` из `assets/ui/button_v<N>.png` (12 вариантов, `:4-5`), цвета текста, подсветка по фокусу и мыши (масштаб 1.04), `:95-108` - загрузка PNG с фолбэком из файла.
- Отдельного OSD-шрифта (как в разделе 7 плана) в проекте **не найдено** (искал `osd` и файлы шрифтов `*.ttf/*.otf/*.fnt`): есть только два игровых FNT из п. выше.
- Значков PLAY/PAUSE/REC в ассетах **не найдено** (искал имена `*play*`, `*pause*`, `*rec*` в `assets/`): победившие совпадения - `car_wreck.png`, `player_*.png`; в `assets/hd/icons` 214 файлов, все `item_/stat_/mod_/perk_`.

## 8. Звук меню и ТВ

- `project.godot:25` - autoload `AudioManager="*res://scripts/autoload/audio_manager.gd"` (`[autoload]` с 18-й строки).
- `scripts/autoload/audio_manager.gd:2-7` - правила: звуки `assets/sfx/<имя>.wav`, музыка `assets/music/<имя>.wav` (луп), лимит голосов и минимальный интервал.
- `scripts/autoload/audio_manager.gd:182-190` - `_stream(name, folder)`: путь `res://assets/%s/%s.wav`, кеш, `null` если файла нет.
- `scripts/autoload/audio_manager.gd:196-237` - `play_sfx(name, pitch_var, pitch)`: громкость `Settings.sfx_volume`, `MIN_GAP`, свободный голос, случайная высота; `:191-194` - `play_sfx_or(name, fallback)`.
- `scripts/autoload/audio_manager.gd:172-180` - варианты `<имя>_2.wav`, `<имя>_3.wav` выбираются случайно.
- `scripts/autoload/audio_manager.gd:293-311` - `play_music(name)`: тот же трек не перезапускается, `LOOP_FORWARD`, кроссфейд `MUSIC_FADE_SEC = 0.8` (`:22`); `:314-320` - `stop_music()`.
- `scripts/autoload/audio_manager.gd:118` - любой переход фокуса (`gui_focus_changed`) играет `ui_move`.
- Звуки меню, которые есть: `assets/sfx/ui_move.wav`, `assets/sfx/ui_select.wav`, `assets/sfx/buy.wav`, `assets/sfx/wave_horn.wav`, `assets/sfx/warn.wav`, `assets/sfx/flies_loop.wav`, `assets/sfx/truck_horn.wav`; музыка меню - `assets/music/menu.wav`.
- Звуков «включение ТВ», «вставка кассеты», «EJECT», «перемотка» в `assets/sfx` **не найдено** (искал `tv`, `tape`, `cassette`, `eject`, `power`, `insert`, `rewind`).
- Формат: эффекты - WAV PCM 16 bit mono 44100 Hz (`file assets/sfx/ui_move.wav`); музыка - WAV PCM 16 bit stereo 32000 Hz (`assets/music/menu.wav`).
- Генераторы звука в `tools/`: `tools/gen_audio.py:12` (`OUT_SFX = assets/sfx`, `OUT_MUS = assets/music`), `tools/gen_sfx_brotato.py:1-3` (перезаписывает весь набор `assets/sfx`, старые удаляются, `SR = 44100`), `tools/gen_audio_fx.py:1-5` (звуки оружия `w_<id>`, смерти `e_<id>`, рёв боссов `r_<id>`), плюс `gen_audio_dump.py`, `gen_audio_gross.py`, `gen_audio_horror.py`.
- `tools/gen_audio.py:253,785-789` - `save(...)` и запись всех эффектов пачкой.

## 9. Кассеты и герои в меню сейчас

- `scripts/ui/graveyard.gd:81-110` - `_ready`: музыка, `CharacterLibrary.ids().duplicate()` в `_ids`, `Profile.fresh_unlocks()`, стартовый индекс из `Profile.selected`, сборка фона/шапки/сетки/могил/панели/кнопок, `_refresh()`, `Profile.announce()`, вход с арены.
- `scripts/ui/graveyard.gd:319-348` - `_build_background()`: ColorRect, тайловый пол, створки ворот из `gate.png` атласом.
- `scripts/ui/graveyard.gd:368-371` - `_build_header()`; `:373-381` - `_layout_grid()` (подбор масштаба 1.0..0.4); `:384-400` - `_cell_h`/`_cell_pos` (сетка с проходом по центру).
- `scripts/ui/graveyard.gd:403-494` - `_build_grave(i)`: могила (открыта/закрыта), герой-сидящий (`Sprite2D`, `ArtStyle.show_hero`), трофейная шапка; `:495-540` - `_grave_life` (мухи, грибы, памятник).
- `scripts/ui/graveyard.gd:557-596` - `_build_panel()`: панель досье, `_preview` (портрет `Sprite2D`), `_title/_tagline/_plus/_plus2/_minus/_trait/_weapon/_dash_label/_status/_lore/_hint`.
- `scripts/ui/graveyard.gd:158-166` - `_apply_dossier(shown)`: переключает лор/цифры; `:171-205` - `_stack_info()` (строки панели, панель растёт вверх).
- `scripts/ui/graveyard.gd:208-258` - `_build_menu_button()`: МЕНЮ (ESC), ОРУЖИЕ (TAB), ЗАПИСКИ (N), ПЁС (P, если куплен), всплывающая записка; кнопки `FOCUS_NONE`, чтобы не воровали фокус.
- `scripts/ui/graveyard.gd:599-649` - `_input`: горячие клавиши N/P, `open_book`, `dossier`, `menu_back`, навигация `move_*`/`ui_*` с шагом `_cols`, `ui_accept` → `_choose()`.
- `scripts/ui/graveyard.gd:653-718` - выбор опасности: `_open_picker` (6 черепов), `_refresh_picker`, `_picker_input`, `_close_picker`.
- `scripts/ui/graveyard.gd:724-727` - клик мышью по могиле: `_on_grave_pressed(i)` → `_select` + `_choose`; `:729-736` - `_select` (звук `ui_move`, реплика героя).
- `scripts/ui/graveyard.gd:739-763` - `_choose`: проверка открытия, пикер опасности, запись `Profile.selected`/`GameState.character`/`GameState.danger`, дорожка к воротам, запуск арены (см. п.2).
- `scripts/ui/graveyard.gd:766-804` - `_refresh()`: `CharacterLibrary.title/tagline/stat_lines/weapon_line/dash_line/trait_line/unlock_text/progress_text`, портрет `sprite_sheet` + `ArtStyle.show_hero`.
- `scripts/ui/graveyard.gd:806-856` - `_process`: покачивание выбранного, шаг портрета (`hero_frame(row 2)`), анимация дорожки и ворот.
- Своих `signal` в `graveyard.gd` нет (в шапке файла только константы/переменные); выбор идёт через `_input`, кнопки и прямую запись в `Profile`/`GameState`.
- Данные для карточки: `scripts/systems/character_library.gd:81-82` - `ids()` = `Balance.CHARACTER_ORDER`; `:85` `title`, `:89` `short_title`, `:93` `tagline`, `:97` `weapon_line`, `:112` `dash_line`, `:128` `stat_lines`, `:133` `trait_line`, `:73` `lore`, `:77` `quip`, `:145` `unlock_text`, `:163` `progress_text`, `:171` `sprite_sheet` (портрет), `:188` `trophy_hat`, `:141` `hat_icon`.
- Портрет крупно: `scripts/autoload/art_style.gd:224-238` (`show_hero`: сетка листа, кадр «лицо», масштаб под прежний рост) и `:220-221` (`hero_frame`).

## 10. Мышь и геймпад в меню

- `scripts/ui/main_menu.gd:198-215` - весь ввод меню: `move_up/move_down` **и** `ui_up/ui_down`, шаг ±1 по списку с переносом, `set_input_as_handled()`, `grab_focus()`; пока открыта любая панель - ввод меню игнорируется (`:199-200`).
- `project.godot:50-59` - `ui_accept` = Space, Enter, KP Enter, E и кнопка геймпада `button_index 0`; `:60-91` - `move_*` = WASD, стрелки, стик (ось 0/1), крестовина (кнопки 11-14).
- `project.godot:126,132,138,162` - отдельные действия `menu_back`, `open_book`, `dossier`, `toggle_fullscreen`.
- `scripts/ui/ui_buttons.gd:27-34` - подсветка от мыши и фокуса (`mouse_entered/mouse_exited/focus_entered/focus_exited`), `self_modulate` и `scale 1.04`.
- `scripts/ui/ui_buttons.gd:46-92` - `add_focus_arrows`: две качающиеся стрелки вокруг кнопки в фокусе, скрываются, когда фокус ушёл из группы.
- `scripts/autoload/audio_manager.gd:118` - озвучка перемещения фокуса (`ui_move`) - общая для всех экранов.
- Мышь в списках: обычные `Button` (нажатие/наведение движок даёт сам), в кладбище клик по могиле - `scripts/ui/graveyard.gd:724-727`; служебные кнопки шапки намеренно `FOCUS_NONE` (`:213,221,229,253`).
- `scripts/autoload/input_mode.gd:15-26` - определение устройства по событиям (геймпад/клавиатура/мышь), сигнал `changed`; `:38-41` - `hint(keyboard, gamepad)`, `:45-53` - значки PlayStation.
- `scripts/ui/graveyard.gd:596` - подписка на `InputMode.changed`; `:720-721` - `_update_hint()` меняет текст подсказки под устройство (так же стоит делать новому экрану кассет).
- Панели (настройки, режимы, сид) вводят себя сами: `scripts/ui/settings_panel.gd:4` (`W/S`, `A/D`, пробел, Esc), `scripts/ui/modes_panel.gd:3`, `scripts/ui/seed_panel.gd:3` - новый экран должен так же перехватывать `_input` и закрываться по `menu_back`.

## Не найдено и замечания

- В `main_menu.gd` **не найдено** открытия `scratch_panel`, `notes_panel`, `kennel_panel`: билеты открываются из `scripts/ui/level_up_screen.gd:295`, записки и будка - из кладбища (`scripts/ui/graveyard.gd:225-256,261-278`).
- Комнаты/корпуса ТВ как текстуры **не найдено**: файлов с `room`/`tv`/`crt` в имени в `assets/` нет (`find` даёт только `grave_mushroom.png`), в шейдере внешняя область рисуется градиентом кодом (`horror_grade.gdshader:44-48`).
- Готовых значков PLAY/PAUSE/REC и OSD-шрифта **не найдено** (см. п.7).
- Мелочь меню: `scripts/ui/main_menu.gd:71` - кнопка `_seed_button` подписана `tr("РЕЖИМЫ")` (не `MENU_MODES`), а ведёт в `ModesPanel`.
- `scripts/autoload/scene_flow.gd:35` - `change_scene_to_file` без проверки результата: если путь сломается, `_busy` останется `true` и переходы замолчат.
