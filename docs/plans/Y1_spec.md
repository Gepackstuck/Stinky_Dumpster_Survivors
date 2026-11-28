# Ы1: рамка телевизора и ЭЛТ (задание исполнителю)

Исполнитель: deepseek-pro. Заказчик и ревьюер: Claude. Карта кода: `docs/plans/Y1_map.md` (читай её первой, номера строк оттуда). План блока: `docs/BLOCK_Y.md` (разделы 2 и 3).

## Что строим и почему именно так
В проекте уже есть полноэкранный проход над всей игрой и интерфейсом: `assets/shaders/horror_grade.gdshader` на `CanvasLayer` 120 (создаётся в `ArtStyle._apply_grade`, `scripts/autoload/art_style.gd:114-130`). Он читает кадр целиком, включая HUD и экраны. Новый проход НЕ добавляем. ЭЛТ и рамку встраиваем в этот же шейдер: в бою картинка уменьшается до 93% и выгибается «бочкой», вокруг рисуется корпус телевизора; на экранах с мышью (пауза, повышение уровня, Ларёк, смерть, настройки) и вне арены всё плавно становится плоским, на весь экран, как сейчас.

## Общие ограничения (обязательны)
- Менять ТОЛЬКО файлы из `docs/plans/Y1_allowed.txt`. Не коммитить, не пушить, не создавать ветки, не делать `git add`, `stash`, `rebase`, `checkout`, `reset`.
- В коде и шейдерах никаких новых комментариев. Существующие комментарии не трогать, не переносить и не переформатировать без необходимости. Строки, которые не надо менять, не менять.
- Нет приведения типов `as` ни в каком виде: типизируй переменные и константы (`const SHADER: Shader = preload(...)`, `var mat: ShaderMaterial = ShaderMaterial.new()`), для получения материала храни ссылку в типизированном поле.
- GDScript типизированный, стиль проекта (`snake_case`), числа настройки только в `Balance` (`scripts/autoload/balance.gd`, рядом с `HD_ZOOM_MULT`, строка около 1171), пути через `res://`.
- Не использовать `await` в `_process`. Не использовать `.map().filter()`, использовать `.reduce`, если нужна свёртка.
- Только HD-стиль (правило 16): классику не трогать.
- Тексты в интерфейсе в этом этапе не добавляются.
- Если что-то не сходится с картой или файлом, остановись и спроси координатора (`ask`).

## 1. Балансные константы (`scripts/autoload/balance.gd`)
Добавить рядом с `HD_ZOOM_MULT` блок констант (тип `float`, если не сказано иначе):
- `CRT_INSET = 0.93` (доля окна, которую занимает картинка в бою)
- `CRT_BARREL = 0.03`
- `CRT_CORNER_RADIUS = 0.10`
- `CRT_SCAN_ALPHA = 0.08`
- `CRT_SCAN_LINES = 270.0`
- `CRT_FLAT_SEC = 0.25`
- `CRT_ROLL_PERIOD = 12.0`
- `CRT_ROLL_SEC = 2.5`
- `CRT_FLICKER = 0.01`
- `CRT_GLARE = 0.035`

## 2. Шейдер (`assets/shaders/horror_grade.gdshader`)
Сохранить всё, что есть сейчас (градация, зерно, хроматика, всплески помех, `pulse_aberration` продолжает работать через uniform `aberration`). Добавить uniform-параметры (имена обязательны):
`float crt_flat = 1.0`, `float inset = 0.93`, `float barrel = 0.0`, `float corner_radius = 0.10`, `float scan = 0.0`, `float scan_lines = 270.0`, `float roll = 0.0`, `float roll_period = 12.0`, `float roll_sec = 2.5`, `float flicker = 0.0`, `float glare = 0.0`.
По умолчанию в шейдере `crt_flat = 1.0`, поэтому без скрипта картинка идентична нынешней.

Алгоритм `fragment()`:
1. `aspect = SCREEN_PIXEL_SIZE.y / SCREEN_PIXEL_SIZE.x` (отношение ширины к высоте окна).
2. Эффективные значения: `k = 1.0 - crt_flat`; `inset_e = mix(1.0, inset, k)`; `barrel_e = barrel * k`; `corner_e = corner_radius * k`; `scan_e = scan * k`; `roll_e = roll * k`; `glare_e = glare * k`.
3. Координата картинки: `pos = (SCREEN_UV - 0.5) * 2.0 / inset_e` (диапазон [-1,1] соответствует краям картинки).
4. «Бочка» по схеме crt-lottes: `pos *= vec2(1.0 + pos.y * pos.y * barrel_e, 1.0 + pos.x * pos.x * barrel_e)`. Затем `uv = pos * 0.5 + 0.5`.
5. Маска скруглённого прямоугольника в аспект-корректных координатах: `pa = pos * vec2(aspect, 1.0)`, `hs = vec2(aspect, 1.0)`, `d = abs(pa) - hs + vec2(corner_e)`, `sdf = length(max(d, vec2(0.0))) + min(max(d.x, d.y), 0.0) - corner_e`. Внутри картинки при `sdf < 0.0`, и одновременно `uv` внутри [0,1] по обеим осям.
6. Вне картинки (корпус): не читать `screen_tex`, вернуть цвет корпуса и выйти. Цвет корпуса (процедурный пластик): `bezel_a = vec3(0.10, 0.095, 0.085)` у верха, `bezel_b = vec3(0.04, 0.04, 0.035)` у низа, смешать по `SCREEN_UV.y`; к ним добавить мягкий блик `+= 0.06 * smoothstep(0.6, 0.0, distance(SCREEN_UV, vec2(0.12, 0.10)))`; затемнить у края картинки: `col *= 1.0 - 0.6 * (1.0 - smoothstep(0.0, 0.05, sdf))` (здесь `sdf` положительный снаружи). Альфа 1.
7. Внутри картинки: цвет читается как сейчас (три выборки хроматики), но по координате `uv` вместо `SCREEN_UV`. Параметр `edge` для хроматики считать от `uv`, как сейчас. Применить текущую градацию, зерно (зерно по `SCREEN_UV`, как сейчас).
8. Линии развёртки: `c *= 1.0 - scan_e * (0.5 - 0.5 * cos(uv.y * scan_lines * 6.2831853))`.
9. Дрожание яркости: `c *= 1.0 + flicker * sin(TIME * 314.159) * k`.
10. Полоса прокрутки: фаза `ph = mod(TIME, roll_period) / roll_sec`; пока `ph < 1.0` положение полосы `y = ph` (сверху вниз, `uv.y` от 0 до 1), яркость `c += roll_e * 0.05 * smoothstep(0.12, 0.0, abs(uv.y - ph))`.
11. Блик стекла: `c += glare_e * clamp(0.7 - (pos.x * 0.5 + pos.y * 0.5 + 0.5), 0.0, 1.0)` (слабее к центру, в левом верхнем углу максимум `glare_e`).
12. Мягкий край картинки: `c *= smoothstep(0.0, 0.006, -sdf)` чтобы край не рвался.
При `crt_flat == 1.0` результат должен быть байт-в-байт тот же, что у прежнего шейдера (проверка: `inset_e = 1`, `barrel_e = 0`, `corner_e = 0`, поэтому `pos` покрывает [-1,1], `sdf` не положительный внутри, `uv = SCREEN_UV`). Для этого `step`/`mix` подобрать так, чтобы при `k = 0` ни маска, ни масштаб ничего не меняли (на границе пикселя не должно появляться 1-пиксельной рамки: учти, что `sdf` у самого края равен 0).

## 3. Управление из скрипта (`scripts/autoload/art_style.gd`)
Все новые поля и функции типизированы, без `as`.
1. Поле `_crt_flat: float = 1.0`. Константа `ARENA_SCENE: String = "res://scenes/levels/main.tscn"`.
2. Функция `_apply_crt_params()`: задаёт в `_grade_mat` uniform-ы по `Settings.fx_quality` (0, 1, 2):
   - Всегда: `inset = Balance.CRT_INSET`, `corner_radius = Balance.CRT_CORNER_RADIUS`, `scan_lines = Balance.CRT_SCAN_LINES`, `roll_period = Balance.CRT_ROLL_PERIOD`, `roll_sec = Balance.CRT_ROLL_SEC`.
   - Уровень 0: `barrel = 0`, `scan = 0`, `roll = 0`, `flicker = 0`, `glare = 0`.
   - Уровень 1: `barrel = Balance.CRT_BARREL`, `scan = Balance.CRT_SCAN_ALPHA`, `roll = 0`, `flicker = 0`, `glare = Balance.CRT_GLARE`.
   - Уровень 2: как уровень 1, плюс `roll = 1.0`, `flicker = Balance.CRT_FLICKER`.
3. Вызывать `_apply_crt_params()` в конце создания `_grade` и по сигналу `Settings.changed` (если подписка на этот сигнал в `art_style.gd` уже есть, использовать её, не плодить вторую).
4. `_process(delta)` (если у ArtStyle уже есть `_process`, дополнить): целевое значение `target = 0.0`, если ТО и ДРУГОЕ верно: дерево не на паузе (`get_tree().paused == false`) и текущая сцена - арена (`get_tree().current_scene != null` и её `scene_file_path == ARENA_SCENE`); иначе `target = 1.0`. `_crt_flat = move_toward(_crt_flat, target, delta / Balance.CRT_FLAT_SEC)`. Передать `crt_flat` в `_grade_mat` (с проверкой `_grade_mat != null`). Если ArtStyle имеет `process_mode`, отличный от «всегда», вызывающий `_process` на паузе не срабатывает: убедись, что при паузе процесс продолжается (`process_mode = Node.PROCESS_MODE_ALWAYS` на ArtStyle допустим).
5. Классический режим: не трогать (`_grade` в нём не создаётся).

## 4. Память: замер (`tools/smoke/perf_crowd.gd`)
К строке вывода `PERF` (формат на строке 82 карты) в конец добавить два поля без изменения порядка существующих: ` tex_mb=%.1f vram_mb=%.1f`, где `tex_mb = Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0`, `vram_mb = Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0` (значения брать в конце замера).

## 5. Витрина `tools/smoke/crt_shots.tscn` и `crt_shots.gd`
Сцена с одним `Node` и скриптом. Окно 1280x720. Сценарий для каждого `fx` из `[0, 1, 2]`:
- Выставить `Settings.fx_quality = fx` и `Settings.changed.emit()` (как в `perf_crowd.gd:14-19`, там же `Profile.sandbox = true`, `Settings.art_style = "new"`).
- Запустить арену как в `perf_crowd.gd` (герой `hobo`, 120 врагов, 6 стволов, неуязвимость, волна 8: скопировать подход оттуда, не выдумывая), подождать 4 секунды, сохранить кадр `get_tree().root.get_texture().get_image()` в `tools/_preview/crt/combat_fx<fx>.png`.
- Открыть паузу (событие `pause`, как в `scripts/ui/pause_menu.gd:171-201`), подождать 0.6 секунды (чтобы `_crt_flat` дошёл до 1), сохранить `tools/_preview/crt/pause_fx<fx>.png`, закрыть паузу, подождать 0.6 секунды и убедиться, что экран снова в режиме боя.
- Вывести в `stdout` строки `CRT_SHOT <имя файла> flat=<значение _crt_flat>`; для этого сделать у ArtStyle публичный геттер `crt_flat() -> float`.
- После всех трёх уровней `get_tree().quit()`.
Скрипт без комментариев и без `as`.

## 6. Критерии приёмки
1. `tools/check_stage.sh docs/plans/Y1_allowed.txt` печатает `ИТОГ: ПРОШЛО` (если скрипта ещё нет, `godot --headless --quit` без ошибок и отсутствие комментариев/`as` в добавленном коде проверь вручную).
2. Игра запускается (`godot --headless --quit` без `SCRIPT ERROR`).
3. `tools/smoke/crt_shots.tscn` в оконном режиме создаёт шесть файлов `tools/_preview/crt/combat_fx{0,1,2}.png`, `pause_fx{0,1,2}.png`; для боя в stdout `flat` близок к 0, для паузы к 1.
4. При `crt_flat = 1.0` картинка не отличается от прежней (сравни один кадр паузы с кадром до изменений, если есть, или опиши, как убедился).
5. `perf_crowd` печатает поля `tex_mb` и `vram_mb`.
6. Классический режим не затронут.

## 7. Как запускать Godot
Путь: `$HOME/Library/Application Support/Steam/steamapps/common/Godot Engine/Godot.app/Contents/MacOS/Godot`. Для сцен с кадрами и замеров: оконный режим на экране MacBook, звук выключен: `--path <корень проекта> --windowed --screen 1 --resolution 1280x720 --audio-driver Dummy res://tools/smoke/crt_shots.tscn`. Для проверки синтаксиса: `--headless --quit`.

## 8. Отчёт
Список изменённых файлов (`git status --short`), вывод `check_stage.sh`, вывод `crt_shots` (строки `CRT_SHOT`), одна строка `PERF` с новыми полями, расхождения с заданием и как поступил. Таблица «пункт задания, файл:строка».
