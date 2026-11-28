# Карта кода для Ы1 (только чтение)

Факты из кода на текущий момент. Пути от корня проекта, номера строк - по состоянию файлов в рабочем дереве.

## 1. Постобработка мира

- `scripts/effects/hd_atmosphere.gd:1-5` - `class_name HdAtmosphere extends Node2D`, числа берутся из `Balance.HD_*`.
- `scripts/effects/hd_atmosphere.gd:7` - `const OVERLAY: Shader = preload("res://assets/shaders/post_valheim.gdshader")`.
- `scripts/effects/hd_atmosphere.gd:18-30` - `setup(player)`: `CanvasModulate` (тьма), `DirectionalLight2D` (луна), два `PointLight2D` (свет героя и вспышка).
- `scripts/effects/hd_atmosphere.gd:31-33` - создаётся `CanvasLayer.new()`, `layer.layer = 0`, добавляется в `HdAtmosphere`.
- `scripts/effects/hd_atmosphere.gd:34-36` - `ColorRect` на весь экран (`PRESET_FULL_RECT`), `mouse_filter = MOUSE_FILTER_IGNORE`.
- `scripts/effects/hd_atmosphere.gd:37-44` - `ShaderMaterial` с `OVERLAY`; uniform-параметры: `vignette`, `grain`, `fog`, `aspect`, `noise_tex`; материал кладётся в `_post`.
- `scripts/effects/hd_atmosphere.gd:45-48` - `_apply_quality()`, `Settings.changed.connect(_apply_quality)`, `rect.material = mat`, `layer.add_child(rect)`.
- `scripts/effects/hd_atmosphere.gd:49` - `EventBus.weapon_fired` зажигает вспышку (`_flash_left`).
- `scripts/effects/hd_atmosphere.gd:53-55` - `_apply_quality()` ставит в шейдер `quality = Settings.fx_quality`.
- `scripts/effects/hd_atmosphere.gd:59-73` - `noise_texture()`: один статический `NoiseTexture2D` 256x256 (FastNoiseLite, seamless).
- `scripts/effects/hd_atmosphere.gd:76-92` / `:95-113` - `light_texture()` и `_make_light()` (радиальный градиент 256x256).
- `scripts/effects/hd_atmosphere.gd:116-126` - `_process`: свет героя следует за `_player`, дрожание `_light.energy`, затухание `_flash`.
- `assets/shaders/post_valheim.gdshader:1` - `shader_type canvas_item`.
- `assets/shaders/post_valheim.gdshader:9-26` - все uniform: `screen_tex`, `noise_tex`, `quality = 2`, `shadow_tint`, `light_tint`, `toxic_tint`, `saturation 1.18`, `contrast 1.08`, `bloom_strength 0.38`, `bloom_threshold 0.78`, `blur_edge 0.006`, `focus_radius 0.34`, `vignette`, `grain`, `fog`, `aberration`, `rays`, `aspect`.
- `assets/shaders/post_valheim.gdshader:34-40` - `bloom(uv)`: три выборки `screen_tex` (центр 0.5 + две по диагонали 0.25), затем `max(b - bloom_threshold, 0)`; комментарий на строке 5 говорит «кружок из 5 выборок», в коде выборок три.
- `assets/shaders/post_valheim.gdshader:42-87` - `fragment()`: градация (66-71), размытие/хроматика при `quality >= 2` (49-60), bloom при `quality >= 1` (62-64), лучи при `quality >= 2` (73-77), туман при `quality >= 1` (78-83), виньетка (84), зерно (85).
- `scripts/levels/main_level.gd:22-25` - эффект ставится только при `ArtStyle.is_hd()`; снимается вместе со сценой уровня (отдельного `queue_free` для `HdAtmosphere` нет).
- `scripts/autoload/art_style.gd:114-130` - второй полноэкранный слой `_grade` (шейдер `horror_grade.gdshader`): создаётся при `is_hd()`, при выключении HD `queue_free()`.

## 2. Слои экрана

| файл:строка | layer | что рисует |
| --- | --- | --- |
| `scripts/effects/hd_atmosphere.gd:31-32` | 0 | постобработка мира: виньетка, зерно, туман, bloom, градация |
| `scripts/effects/weather_overlay.gd:20` | 2 | погода волны по краям экрана (`WeatherOverlay` из `scripts/effects/ambient_fx.gd:25`) |
| `scripts/effects/screen_fx.gd:14` | 3 | тёмные углы, красная пульсация при уроне |
| `scripts/systems/wave_modifiers.gd:41-42` | 4 | шейдеры-фильтры модификатора волны (тьма, диско, канализация, похмелье) |
| `scenes/ui/hud.tscn:21-22` | 5 | HUD: HP, XP, уровень, таймер, волна |
| `scenes/ui/wave_banner.tscn:5-6` | 8 | баннер начала волны |
| `scenes/ui/level_up_screen.tscn:24-26` | 10 | выбор уровня и Ларёк |
| `scenes/ui/pause_menu.tscn:14-16` | 11 | пауза |
| `scenes/ui/death_screen.tscn:15-17` | 20 | экран смерти и итогов |
| `scripts/ui/roulette_screen.gd:26` | 30 | рулетка модификатора (нода в `scenes/levels/main.tscn:80`) |
| `scripts/autoload/achievements.gd:351-352` | 50 | всплывашка достижения |
| `scripts/ui/boss_intro.gd:12` | 60 | заставка босса (создаётся `scripts/ui/wave_banner.gd:113`) |
| `scripts/ui/duel_screen.gd:12` | 60 | экран дуэли (создаётся `scripts/levels/main_level.gd:20`) |
| `scripts/autoload/art_style.gd:116-117` | 120 | цветокоррекция всего кадра (`horror_grade.gdshader`) |
| `scripts/ui/fps_counter.gd:16-17` | 200 | счётчик FPS (autoload `project.godot:33`) |
| `scripts/autoload/scene_flow.gd:12-13` | 200 | шторка перехода между сценами |

- `scenes/levels/main.tscn:64` - нода `ScreenFx` без явного layer, номер ставит скрипт (`screen_fx.gd:14`).
- `scenes/ui/hud.tscn:27-30` - корневой `Control` HUD с `mouse_filter = 2` (IGNORE), клики не ловит.

## 3. Старт арены

- `scripts/levels/main_level.gd:1` - корень уровня `extends ColorRect`, скрипт в `scenes/levels/main.tscn:22-27`.
- `scripts/levels/main_level.gd:4` - `const ENTER_SEC: float = 0.8`.
- `scripts/levels/main_level.gd:9-11` - `_enter_tree()`: `GameState.reset_run()` до `_ready()` детей.
- `scripts/levels/main_level.gd:14-16` - `_ready()`: `size = ARENA_SIZE x ARENA_SIZE`, затем `_enter_from_top()`.
- `scripts/levels/main_level.gd:17-21` - добавляются `CompanionManager`, `BottleGrenades`, `Graffiti`, `DuelScreen`, `BuddyKeeper`.
- `scripts/levels/main_level.gd:22-29` - при `ArtStyle.is_hd()`: `HdAtmosphere` + `air.setup(_player)`, `y_sort_enabled`, `$Enemies.y_sort_enabled`, `$Pickups.z_index = -1`, `ArenaProps`.
- `scripts/levels/main_level.gd:30` - `ArtStyle.prewarm_enemies()`.
- `scripts/levels/main_level.gd:31-35` - подписка на `EventBus.run_won`, выдача стартового оружия и первый `perk_chosen`.
- `scripts/levels/main_level.gd:39-50` - `_enter_from_top()`: герой ставится в `(центр.x, 6.0)`, `FrameAnimator.row = 2`, `set_physics_process(false)`, tween в центр за `ENTER_SEC`, затем `set_physics_process(true)`.
- `scripts/levels/main_level.gd:54-61` - `_open_gate()`: снимает паузу, создаёт `win_gate.gd`, два попапа.
- `scripts/levels/main_level.gd:64-67` - `_unhandled_input`: переключение полного экрана.

## 4. Загрузка текстур

- `scripts/autoload/art_style.gd:9-12` - `ROOT = "res://assets/"`, `HD_ROOT = "res://assets/hd/"`, `HD_THEME`, `MANIFEST = "res://assets/hd/manifest.json"`.
- `scripts/autoload/art_style.gd:19` - кэш `var _cache: Dictionary[String, Texture2D] = {}` (ключ - реальный путь PNG).
- `scripts/autoload/art_style.gd:22-28` - `_ready()` читает манифест в `_manifest`.
- `scripts/autoload/art_style.gd:49-62` - `add_halo(host, color, size)`: `Sprite2D` "Halo" c `HdAtmosphere.light_texture()`, `BLEND_MODE_ADD`, `modulate = Color(color, Balance.HD_HALO_ALPHA)`.
- `scripts/autoload/art_style.gd:223-224` - `is_hd()`: `Settings.art_style == "new"`.
- `scripts/autoload/art_style.gd:237-240` - `info(path)`: `{}` вне HD, иначе `_manifest.get(path.trim_prefix(ROOT), {})`.
- `scripts/autoload/art_style.gd:243-244` - `has_hd(path)`.
- `scripts/autoload/art_style.gd:248-259` - `prewarm_enemies()`: по `Balance.ENEMIES` грузит `HD_ROOT + путь` через `load_threaded_request`, при `n` - ещё `_n.png`.
- `scripts/autoload/art_style.gd:264-278` - `tex(path)`: реальный путь, `load`, при `n` оборачивает в `CanvasTexture` (normal map), фильтр зависит от `pixel`, кэширует.
- `scripts/autoload/art_style.gd:318-328` - `apply(sprite, path)`: текстура, `h`/`v` кадров, фильтр, возвращает `scale` из манифеста (по умолчанию 0.25).
- `assets/hd/manifest.json:2-8` - пример generic-записи: `{"generic": true, "h": 1, "pixel": true, "scale": 1.0, "v": 1}`.
- `assets/hd/manifest.json:198` - пример существа `enemy_blinker`: `body_w 43.7`, `cx 0.0`, `foot 18.4`, `fps 12`, `h 8`, `v 4`, `n false`, `pixel true`, `scale 1.15`, `rows {walk:[0,8], attack:[1,6], hurt:[2,3], death:[3,8]}`.
- `assets/hd/manifest.json:1597` - пример героя `player_blogger`: `barefoot true`, `body_w 29.9`, `foot 26.45`, `h 8`, `v 6`, `fps 10`, `scale 1.15`, `rows` с `side/front/back/idle_*`.
- Поля, встречающиеся в манифесте (613 записей): `h` (613), `pixel` (613), `scale` (613), `v` (613), `generic` (139), `body_w` (52), `foot` (52), `fps` (52), `n` (49), `barefoot` (48), `cx` (48), `rows` (48), `paint` (22), `blood` (1), `repeat` (1).

## 5. Размеры существ и героя

- `scripts/enemies/enemy_base.gd:6` - `const BASE_RADIUS: float = 6.0`.
- `scripts/enemies/enemy_base.gd:24` - `var _sep_radius: float = 6.0` (радиус мягкого расталкивания).
- `scripts/enemies/enemy_base.gd:132-143` - `ArtStyle.info(tex_path)`; в HD `tex_scale = ArtStyle.apply(...)` и `fps` из манифеста; в пикселе `hframes = PIXEL_HFRAMES`.
- `scripts/enemies/enemy_base.gd:148-151` - `mod_size` из `WaveRules.mod_f("enemy_size")`, `vis = mod_size * (ENEMY_VISUAL_SCALE или BOSS_VISUAL_SCALE)`, `_sprite.scale = Vector2.ONE * vis * tex_scale`, сохраняется в `_base_scale`.
- `scripts/enemies/enemy_base.gd:152` - `frame_w = ширина текстуры / hframes * vis` (пиксельный путь).
- `scripts/enemies/enemy_base.gd:156-158` - HD-путь: `frame_w = body_w из манифеста * vis`, `ArtStyle.shadow(...)` с `foot` и `cx`.
- `scripts/enemies/enemy_base.gd:159` - `_apply_size(radius * mod_size, max(radius * mod_size, frame_w * Balance.ENEMY_BODY_FILL), frame_w)`.
- `scripts/enemies/enemy_base.gd:431-444` - `_apply_size(radius, body_radius, frame_w)`: `k = radius / BASE_RADIUS`; `_sep_radius = body_radius`; твёрдое `CircleShape2D.radius = radius`; hurtbox `RectangleShape2D` = `max(14*k, frame_w*0.6)`; hitbox `12x12*k`.
- `scripts/enemies/enemy_base.gd:355` - `grow()` ограничивает `_base_scale` через `GLUTTON_MAX_SCALE * ENEMY_VISUAL_SCALE`.
- `scripts/autoload/balance.gd:510-511` - `BOSS_VISUAL_SCALE = 0.9`, `ENEMY_VISUAL_SCALE = 0.8`.
- `scripts/autoload/balance.gd:514` - `ENEMY_BODY_FILL = 0.36`.
- `scripts/player/player_controller.gd:63-72` - герой: лист из `CharacterLibrary.sprite_sheet`, в HD `_sprite.scale = ArtStyle.apply(_sprite, look_path)`, `_base_scale_x`, `z_index = HD_HERO_Z`, `add_hero_ring(self, hd.foot, HD_HERO_RING_WIDTH)`.
- `scripts/player/player_controller.gd:78-85` - `hd.foot` для обуви и `ArtStyle.shadow(self, hd.body_w, hd.foot, hd.cx)`.
- `scenes/player/player.tscn:13-17` - коллайдеры героя фиксированные: тело `RectangleShape2D 14x14`, hurtbox `16x16`; от манифеста не зависят.
- `scenes/player/player.tscn:19-20` - магнит `CircleShape2D radius = 36.0` (радиус меняется в коде через `_update_magnet_radius`).
- `scripts/player/player_controller.gd:9` - кадры героя гонит `FrameAnimatorComponent`, масштаб задаётся только через `ArtStyle.apply` и `_sprite.scale`.

## 6. Камера и зум

- `scenes/player/player.tscn:49` - `Camera2D` внутри `Player`.
- `scripts/player/player_controller.gd:11` - `@onready var _camera: Camera2D = $Camera2D`.
- `scripts/player/player_controller.gd:42-50` - сглаживание (`CAMERA_SMOOTH_SPEED`), `_camera.zoom = Vector2.ONE * Balance.CAMERA_ZOOM * (Balance.HD_ZOOM_MULT if ArtStyle.is_hd() else 1.0)`, лимиты по `ARENA_SIZE + ARENA_BORDER_THICKNESS`.
- `scripts/autoload/balance.gd:516` - `CAMERA_ZOOM = 0.8`.
- `scripts/autoload/balance.gd:1171` - `HD_ZOOM_MULT = 0.52`.
- `scripts/autoload/balance.gd:496` - `CAMERA_SMOOTH_SPEED = 9.0`; `:505` - `ARENA_BORDER_THICKNESS = 160.0`; `:6` - `ARENA_SIZE = 1400.0`.
- `scripts/player/player_controller.gd:253-258` - тряска камеры пишется в `_camera.offset`.
- `project.godot:36-42` - `[display]`: `viewport_width=480`, `viewport_height=270`, `window/size/mode=3`, `window_width_override=1280`, `window_height_override=720`, `window/stretch/mode="canvas_items"`.
- `scripts/systems/wave_modifiers.gd:431-434` - зум читается обратно: `get_viewport().get_canvas_transform().get_scale().x` для радиуса тьмы.

## 7. Экраны с мышью и кнопками

Отдельные сцены (переход через `SceneFlow.go`):

- `scripts/ui/main_menu.gd:80-100` - кнопки `pressed.connect`; `:38,46` - фоны с `mouse_filter IGNORE`; сцена `scenes/ui/main_menu.tscn`.
- `scripts/ui/graveyard.gd:214-254` - кнопки; `:489-490` - `pressed` и `mouse_entered` на могилах; `:103,323,332` - `IGNORE`; сцена `scenes/ui/graveyard.tscn`.
- `scripts/ui/victory_cutscene.gd` - ролик победы, сцена `scenes/ui/victory.tscn` (`:7-11` текстуры); кнопок и мыши в скрипте нет.

Модально поверх арены (ноды в `scenes/levels/main.tscn`):

- `scenes/levels/main.tscn:74` + `scripts/ui/level_up_screen.gd:222-232` - кнопки меню оружия в Ларьке (слой 10).
- `scenes/levels/main.tscn:76` + `scripts/ui/pause_menu.gd:39-43,83-84,133-134` - кнопки паузы и вызов настроек (слой 11).
- `scenes/levels/main.tscn:78` + `scripts/ui/death_screen.gd:52,69` - кнопки «ещё раз», «к воротам», «бесконечно» (слой 20).
- `scripts/ui/perk_card.gd:40` - карточка товара Ларька (`pressed.connect`), создаётся внутри `level_up_screen`.
- `scripts/ui/scratch_panel.gd:38` - `mouse_filter STOP`, панель билетов из `scripts/ui/level_up_screen.gd:295`.
- `scripts/ui/roulette_screen.gd:30` - корень с `IGNORE`, рулетка только на клавишах.

Панели-`Control` (не CanvasLayer):

- `scripts/ui/settings_panel.gd:19,38-40` - `z_index = 110`, 11 кнопок; вызывается из `scripts/ui/pause_menu.gd:83-85` и `scripts/ui/main_menu.gd:181`.
- `scripts/ui/bestiary.gd:34` - `mouse_filter STOP`; открывается из `scripts/ui/pause_menu.gd:204` и `scripts/ui/main_menu.gd`.
- `scripts/ui/weapon_book.gd:36,84,148` - `STOP`/`IGNORE`; создаётся в `scripts/ui/graveyard.gd:286`.
- `scripts/ui/kennel_panel.gd:21,70-102` - `STOP` и кнопки; создаётся в `scripts/ui/graveyard.gd:276`.
- `scripts/ui/notes_panel.gd:12` - `mouse_filter STOP`; создаётся в `scripts/ui/graveyard.gd:266`.
- `scripts/ui/seed_panel.gd:17,39-41` - `STOP` и кнопки; создаётся в `scripts/ui/main_menu.gd:167`.
- `scripts/ui/modes_panel.gd:25,38-43` - `STOP` и кнопки; создаётся в `scripts/ui/main_menu.gd:142`.
- `scripts/ui/ui_buttons.gd:32` - вешает `focus_entered/exited`, `mouse_entered/exited` на кнопки.

Только `mouse_filter` без кнопок (клики не ловят):

- `scripts/ui/hud.gd:166,182`, `scripts/ui/wave_banner.gd:42,54,66`, `scripts/ui/commentator.gd:13`, `scripts/ui/dash_meter.gd:13,26`, `scripts/ui/weapon_panel.gd:19,32,39,52`, `scripts/ui/ult_meter.gd:15`, `scripts/ui/wave_mod_badge.gd:11`, `scripts/ui/streak_meter.gd`.

Где в коде арены открываются экраны:

- Повышение уровня: `scripts/ui/level_up_screen.gd:58` (`player_leveled_up`), `:274-275` (очередь), `:283,294,356` (`get_tree().paused = true`).
- Ларёк: `scripts/ui/level_up_screen.gd:33` (`_shop_mode`), `:276-292` (офферы `ShopLibrary.fill_offers`, цены), `:326-329` (режим и закрытый Ларёк).
- Пауза: `scripts/ui/pause_menu.gd:171-201` (открытие по `pause`, `get_tree().paused = true`), экземпляр `scenes/levels/main.tscn:76`.
- Смерть: `scripts/ui/death_screen.gd:97,177-225` (по `EventBus.player_died`, пауза), экземпляр `scenes/levels/main.tscn:78`.
- Победа: `scripts/levels/main_level.gd:31,54-61` (ворота по `run_won`), `scripts/levels/win_gate.gd:52-55` (`SceneFlow.go` в `victory.tscn` или `graveyard.tscn`).
- Настройки: `scripts/ui/settings_panel.gd` (панель), вызовы `scripts/ui/pause_menu.gd:83-85`, `scripts/ui/main_menu.gd:181`.

## 8. Настройки

- `scripts/autoload/settings.gd:5` - `signal changed`.
- `scripts/autoload/settings.gd:7` - `const PATH = "user://settings.cfg"`.
- `scripts/autoload/settings.gd:9-21` - поля: `sfx_volume`, `music_volume`, `fullscreen`, `screen_shake`, `victory_cutscene`, `damage_numbers`, `fx_quality`, `impact`, `show_fps`, `art_style`, `language`; константы `ART_STYLES`, `LANGUAGES`.
- `scripts/autoload/settings.gd:15` - `var fx_quality: int = 2` (0 низкое, 1 среднее, 2 высокое).
- `scripts/autoload/settings.gd:24-41` - `_ready()`: чтение `ConfigFile`, `fx_quality` через `clampi(..., 0, 2)` (строка 34), миграция `art_style == "real"` -> `"new"`.
- `scripts/autoload/settings.gd:44-60` - `save()`: запись всех полей (`video/fx_quality` - строка 53), `cfg.save(PATH)`, `changed.emit()`.
- `scripts/autoload/settings.gd:63-66` - `_apply_window()`: полный экран, кроме headless и `--windowed`.
- `scripts/ui/settings_panel.gd:64` - строка эффектов: `_rows[8].text = "%s: %s" % [tr("SET_FX"), tr(["SET_FX_LOW","SET_FX_MID","SET_FX_HIGH"][Settings.fx_quality])]`.
- `scripts/ui/settings_panel.gd:98` - изменение: `Settings.fx_quality = posmod(Settings.fx_quality + ..., 3)`.
- `scripts/ui/settings_panel.gd:7-13` - `signal closed`, `STEP`, `YELLOW`, `_rows`.
- `translations/ui.csv:200-201` - строки `SET_FX` («ЭФФЕКТЫ») и `SET_FX_LOW`.

## 9. Память и FPS

- `tools/smoke/perf_crowd.tscn:1-7` - сцена-стенд: один `Node` со скриптом `perf_crowd.gd`.
- `tools/smoke/perf_crowd.gd:7` - грузит `res://scenes/levels/main.tscn`.
- `tools/smoke/perf_crowd.gd:12-13` - `PERF_VSYNC=1` оставляет vsync, иначе `VSYNC_DISABLED`.
- `tools/smoke/perf_crowd.gd:14-19` - `Profile.sandbox = true`, `Settings.art_style = "new"`, `impact = 1`, `PERF_FX=0/1/2` пишется в `Settings.fx_quality`.
- `tools/smoke/perf_crowd.gd:24-41` - герой `hobo`, старт волны, очистка оружия, 6 стволов (`mosin`, `pipe_gun`, `mop`, `crossbow`, `lighter`, `slingshot`), 3 `dead_rat`, `wave = 8`.
- `tools/smoke/perf_crowd.gd:43-49` - герой неуязвим 999 с, `ENEMIES=N` (по умолчанию 150) врагов из списка 12 типов.
- `tools/smoke/perf_crowd.gd:46` - `PERF_OFF` - список отключаемых систем: `post,lights,ysort,volume,shadows,impact,props,hud,border` (реализация `_apply_off` на строках 95-141).
- `tools/smoke/perf_crowd.gd:52-53` - `PERF_SEC` (по умолчанию 12), `PERF_ROUNDS` (по умолчанию 1); при нескольких раундах пост включается/выключается через `post_rect` (54-62).
- `tools/smoke/perf_crowd.gd:64-82` - замер: копит длительности кадров, сортирует, считает `fps_avg`, `p10`, `p1`, худший кадр.
- `tools/smoke/perf_crowd.gd:82` - формат вывода: `PERF round=%d post=%d off=%s enemies=%d objects=%d fps_avg=%.1f p10=%.1f p1=%.1f worst_ms=%.1f`.
- `tools/smoke/perf_crowd.gd:87-92` - `_post_rect()`: первый `ColorRect` с материалом в дереве уровня.
- `scripts/ui/fps_counter.gd:68` - `Performance.get_monitor(Performance.OBJECT_NODE_COUNT)` в строке FPS.
- `scripts/autoload/run_events.gd:131-132` - `OBJECT_NODE_COUNT` и `RENDER_TOTAL_DRAW_CALLS_IN_FRAME` для события `spike`.
- `scripts/autoload/run_events.gd:160-163` - `TIME_PROCESS`, `TIME_PHYSICS_PROCESS`, `OBJECT_NODE_COUNT`, `RENDER_TOTAL_DRAW_CALLS_IN_FRAME`, `MEMORY_STATIC`, `RENDER_VIDEO_MEM_USED`.
- `tools/smoke/perf_crowd.gd:82` - `Performance.get_monitor(Performance.OBJECT_NODE_COUNT)`.
- `Performance.RENDER_TEXTURE_MEM_USED` - не найдено ни в коде, ни в тестах; единственное упоминание - план в `docs/BLOCK_Y.md:116`. В коде используется только `RENDER_VIDEO_MEM_USED` (`scripts/autoload/run_events.gd:163`).

## 10. Мышь в бою

- `grep -rn "get_global_mouse_position|get_local_mouse_position|get_viewport().get_mouse_position|Input.get_last_mouse" scripts` - не найдено ни одного вхождения (проверены также `get_mouse_position` и `InputEventMouse`).
- Позиция мыши в `scripts/` не читается нигде: ни в бою, ни в меню. Мышь работает только через встроенный хит-тест `Control`/`Button` (`pressed.connect`, `mouse_entered`), перечисленный в пункте 7.
- Прицеливание и стрельба в бою идут без мыши: `scripts/weapons/weapon_base.gd:74,88-105` - автоатака по ближайшему врагу (`_find_nearest_enemy`).
