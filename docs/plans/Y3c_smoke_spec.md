# Задание: смоук-съёмка включения ТВ (Ы3в)

Исполнитель: deepseek-flash. Заказчик: Claude. Параллельно deepseek-pro пишет код в `scripts/autoload/art_style.gd`, `balance.gd`, `horror_grade.gdshader`, `main_level.gd`: их НЕ трогать и не запускать до его готовности ничего, что их ломает (твоя сцена соберётся и без его кода, но кадры станут осмысленными после его работы).

## Файлы (только они)
`tools/smoke/power_on_shots.tscn`, `tools/smoke/power_on_shots.gd`, `tools/_preview/power/*`, `docs/plans/Y3c_smoke_report.md`. Не коммитить, не делать `add`, `stash`, `rebase`, не создавать ветки. Без комментариев в коде, без `as`. Только HD-стиль.

## Что сделать
По образцу `tools/smoke/crt_shots.gd` и `tools/smoke/aspect_shots.gd` (оконный режим, экран 0, `fx_quality = 2`, профиль песочницы, герой `hobo`, как они запускают арену и нажимают `1`): загрузить `res://scenes/levels/main.tscn` и снять окно через заданные задержки после загрузки сцены (в секундах реального времени): 0.05, 0.20, 0.35, 0.50, 0.65, 0.80, 0.95, 1.30, 2.00. Файлы `tools/_preview/power/<мс>_<ширина>x<высота>.png` (мс = задержка*1000, 4 цифры). Размеры окна: 1280x720 и 3440x970. На каждый кадр печатать строку `POWER t=<сек> hero=<позиция> physics=<true/false> power=<значение>`; `power` читать через `ArtStyle.power()`, если метод существует (проверка `ArtStyle.has_method(&"power")`), иначе печатать `n/a`. Состояние физики героя: `$Player.is_physics_processing()`. В конце печатать `POWER DONE`.
Дополнительно собрать контактный лист `tools/_preview/power/contact_<размер>.png`: все 9 кадров в сетке 3x3, каждый уменьшен до 640 px по ширине.

## Приёмка
Сцена запускается командой `godot --screen 0 --audio-driver Dummy res://tools/smoke/power_on_shots.tscn` без `ERROR`, файлы созданы и не пустые.

## Отчёт
Путь, список файлов, пример вывода `POWER ...`.
