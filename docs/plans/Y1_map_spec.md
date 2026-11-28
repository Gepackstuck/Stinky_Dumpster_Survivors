# Задание: карта кода для этапа Ы1 (только чтение)

Исполнитель: deepseek-flash. Заказчик: Claude.

## Цель
Составить короткую карту нужных кусков кода в `docs/plans/Y1_map.md`, чтобы координатор мог писать спецификацию, не читая файлы целиком. Код НЕ менять.

## Общие ограничения
- Создать ровно один файл: `docs/plans/Y1_map.md`. Больше ничего не менять.
- Не коммитить, не пушить, не создавать ветки, не делать `git add`, `stash`, `rebase`.
- Писать факты из кода, ничего не придумывать. Если не нашёл, пиши «не найдено» и что искал.
- Размер карты: не больше 300 строк. Без вставки больших кусков кода: максимум 5 строк на цитату.
- Никакого мата.
- Если задание не сходится с репозиторием, спроси координатора (`ask`).

## Формат карты
Для каждого пункта ниже: заголовок `## <пункт>`, затем маркированный список в формате `путь:строка - что там` (имена функций, сигналов, констант, нод; диапазоны строк). Если пункт касается нескольких файлов, перечисли каждый.

## Что описать
1. **Постобработка мира:** `scripts/effects/hd_atmosphere.gd` и `assets/shaders/post_valheim.gdshader`: где создаётся `CanvasLayer` (слой), `ColorRect`, шейдер, какие uniform-параметры есть и как задаются; как `fx_quality` попадает в шейдер; где bloom (пороги, число выборок); как ставится и снимается эффект.
2. **Слои экрана:** все `CanvasLayer` и их номера `layer` в проекте (`grep -rn "CanvasLayer\|\.layer =\|layer = " scripts scenes`), включая HUD (`scenes/ui/hud.tscn`, `scripts/ui/hud.gd`), `scripts/systems/wave_modifiers.gd`, `scripts/ui/*screen*.gd`, `scripts/autoload/scene_flow.gd`, `scripts/ui/fps_counter.gd`; таблица «файл, номер слоя, что рисует».
3. **Старт арены:** `scripts/levels/main_level.gd`: порядок `_ready`, где вызывается `ArtStyle.prewarm_enemies()`, где `_enter_from_top`, что делает вход героя.
4. **Загрузка текстур:** `scripts/autoload/art_style.gd`: функции `info`, `tex`, `prewarm_enemies`, `is_hd`, `add_halo`; константы `HD_ROOT`, `ROOT`; кэш `_cache`; формат записей `assets/hd/manifest.json` (какие поля: `scale`, `h`, `pixel`, `n`, `v`, `generic` и другие, с примерами двух записей).
5. **Размеры существ:** `scripts/enemies/enemy_base.gd`: `_apply_size`, откуда берётся `frame_w`, `Balance.ENEMY_BODY_FILL`, `_sep_radius`, как масштабируется спрайт (`scale` из манифеста и/или код); аналогично для игрока: `scripts/player/` (радиусы, масштаб спрайта героя).
6. **Камера и зум:** где создаётся камера, `Balance.CAMERA_ZOOM`, `Balance.HD_ZOOM_MULT`, как зум применяется, окно и stretch в `project.godot` (`window/size/*`, `window/stretch/*`).
7. **Экраны с мышью:** список `scripts/ui/*.gd`, где используются мышь или кнопки (`Button`, `mouse_filter`, `InputEventMouse`, `gui_input`, `mouse_entered`, `pressed.connect`), с пометкой, открывается ли экран поверх арены (модально) или это отдельная сцена. Отдельно найди: где в коде арены экран повышения уровня, Ларёк, пауза, экран смерти, победа, настройки.
8. **Настройки:** `scripts/autoload/settings.gd`: все поля, `fx_quality`, как сохраняется; `scripts/ui/settings_panel.gd`: где строка «эффекты».
9. **Память и FPS:** стенд `tools/smoke/perf_crowd.tscn` и скрипт `tools/smoke/perf_crowd.gd`: переменные окружения, что измеряет, формат вывода; есть ли где-то в проекте использование `Performance.get_monitor` и `RENDER_TEXTURE_MEM_USED` (если нет, так и напиши).
10. **Мышь в бою:** `grep -rn "get_global_mouse_position\|get_local_mouse_position\|get_viewport().get_mouse_position\|Input.get_last_mouse" scripts`: перечень всех мест и в каком они файле (пометь, бой это или меню).

## Критерии приёмки
- Все 10 пунктов присутствуют, у каждого есть конкретные `путь:строка`.
- Файл не больше 300 строк.
- `git status --short` показывает только новые файлы в `docs/plans/` и, возможно, `tools/check_stage.sh` (его создаёт другой исполнитель).

## Отчёт
Одним сообщением: путь к карте, число строк в карте, список пунктов, где что-то «не найдено», и вопросы координатору, если появились.
