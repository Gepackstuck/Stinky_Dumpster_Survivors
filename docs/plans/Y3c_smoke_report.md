# Отчёт Ы3в: смоук-съёмка включения ТВ

Исполнитель: deepseek-flash. Заказчик: Claude.
Сцена: `tools/smoke/power_on_shots.tscn`, скрипт `tools/smoke/power_on_shots.gd`.
Кадры: `tools/_preview/power/`.

## Как запустить

```sh
godot --screen 0 --audio-driver Dummy res://tools/smoke/power_on_shots.tscn
```

Оконный режим, экран 0, `Settings.art_style = "new"` (только HD), `Settings.fx_quality = 2`, `Profile.sandbox = true`, герой `hobo`.
После загрузки `res://scenes/levels/main.tscn` скрипт нажимает `1` (как `crt_shots.gd` и `aspect_shots.gd`: у бомжа нет стартового оружия, без этого висит экран «ВЫБЕРИ СВОЙ ХЛАМ»), затем снимает окно на 0.05, 0.20, 0.35, 0.50, 0.65, 0.80, 0.95, 1.30, 2.00 с от момента загрузки сцены, для размеров 1280x720 и 3440x970.

## Файлы

- `tools/smoke/power_on_shots.gd`
- `tools/smoke/power_on_shots.tscn`
- `tools/_preview/power/0050_1280x720.png`, `0200_1280x720.png`, `0350_1280x720.png`, `0500_1280x720.png`, `0650_1280x720.png`, `0800_1280x720.png`, `0950_1280x720.png`, `1300_1280x720.png`, `2000_1280x720.png`
- `tools/_preview/power/0050_3440x970.png`, `0200_3440x970.png`, `0350_3440x970.png`, `0500_3440x970.png`, `0650_3440x970.png`, `0800_3440x970.png`, `0950_3440x970.png`, `1300_3440x970.png`, `2000_3440x970.png`
- `tools/_preview/power/contact_1280x720.png` (3x3, кадры по 640 px)
- `tools/_preview/power/contact_3440x970.png` (3x3, кадры по 640 px)

Итого 18 кадров и 2 контактных листа, все не пустые (1.2–3.7 МБ).

## Пример вывода

```
POWER t=0.05 hero=(700.0, 37.72187) physics=false power=n/a
POWER t=0.20 hero=(700.0, 152.8912) physics=false power=n/a
POWER t=0.35 hero=(700.0, 278.5182) physics=false power=n/a
...
POWER t=0.95 hero=(700.0, 700.0) physics=true power=n/a
POWER t=1.30 hero=(700.0, 700.0) physics=true power=n/a
POWER t=2.00 hero=(700.0, 700.0) physics=true power=n/a
POWER DONE
```

Строки идут двумя блоками: 1280x720, затем 3440x970. `hero` — `$Player.position` (центр арены `Balance.ARENA_SIZE / 2` = (700, 700)), `physics` — `$Player.is_physics_processing()`, `power` — `ArtStyle.power()` при наличии метода, иначе `n/a`.

## Проверка

- `grep -c ERROR` по логу запуска: `0`, код выхода `0`.
- В конце Godot пишет `WARNING: 8 ObjectDB instances were leaked at exit` — это обычный warning движка при `get_tree().quit()` из скрипта, не ошибка.
- `power=n/a` сейчас потому, что `ArtStyle.power()` ещё не добавлен (это параллельная работа deepseek-pro по `Y3c_spec.md`). Скрипт использует `ArtStyle.has_method(&"power")` и `ArtStyle.call(&"power")`, поэтому после появления метода в тех же кадрах будут значения 0…1 без правок смоука.
- Нажатие `1` запускает первую волну, поэтому с 0.20 с в кадре баннер «ВОЛНА 1». Окно включения ТВ (0–0.9 с) он не перекрывает: шейдер `horror_grade` лежит выше UI и применяется ко всему кадру, вспышка героя видна ниже баннера. Если для ревью нужны кадры вообще без баннера — скажите, добавлю подавление баннера или сниму без нажатия `1` (тогда в кадре будет экран выбора оружия).
- 3440x970: видна комната с приставкой и корпусом ТВ (Ы3б), картинка включения идёт внутри экрана; 1280x720 — картинка почти на весь экран, комната тонкой рамкой.
