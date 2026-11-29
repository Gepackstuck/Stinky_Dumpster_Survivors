# Ы14и-1: варианты расцветки врагов (deepseek-flash)

Правила: `docs/plans/WORKER_RULES.md`. Менять ТОЛЬКО: `assets/shaders/hit_flash.gdshader`, `scripts/enemies/enemy_base.gd`, `scripts/autoload/balance.gd` (только добавить константы рядом с `ENEMY_BODY_FILL`, найди через grep). Больше ничего.

## Цель
Масса врагов кажется однообразной: каждый вид всегда одного цвета. Нужно, чтобы каждый обычный враг при появлении получал случайный вариант расцветки (сдвиг оттенка, насыщенности, яркости), 1 из 6 вариантов. Боссов и элиту (у них в `stats` есть ключ `anim_rows`) не трогать, у них должен остаться один узнаваемый цвет.

## Шейдер `hit_flash.gdshader`
Добавить три instance-униформы (по одному значению на узел-спрайт, материал общий):
```
instance uniform float hue_shift = 0.0;
instance uniform float sat_mul = 1.0;
instance uniform float val_mul = 1.0;
```
В `fragment()` в ветке, где считается цвет тела (там где `vec3 rgb = base.rgb;`, до блока объёма), применить: перевести rgb в HSV (написать функции `rgb2hsv` и `hsv2rgb` в самом шейдере, стандартные), `h = fract(h + hue_shift)`, `s = clamp(s * sat_mul, 0, 1)`, `v = clamp(v * val_mul, 0, 1)`, обратно в rgb. Пиксели с очень малой насыщенностью (s < 0.12, чёрные контуры и белки глаз) оставить без сдвига оттенка: делать сдвиг оттенка только если `s > 0.12`. Обводку `outline_color` и ветку `flash_color` (вспышка попадания) не менять. Если все три значения по умолчанию (0, 1, 1), результат должен быть байт в байт прежним: оберни в `if (hue_shift != 0.0 || sat_mul != 1.0 || val_mul != 1.0)`.

## Константы (`balance.gd`)
```
const ENEMY_VARIANTS: Array[Vector3] = [Vector3(0.0, 1.0, 1.0), Vector3(0.05, 1.0, 1.0), Vector3(-0.05, 1.0, 1.0), Vector3(0.0, 0.7, 1.12), Vector3(0.07, 1.15, 0.85), Vector3(-0.07, 0.85, 1.05)]
const ENEMY_VARIANT_BASE_CHANCE: float = 0.3
```
(x оттенок, y насыщенность, z яркость). Вариант 0 это исходный цвет, его шанс `ENEMY_VARIANT_BASE_CHANCE`, остальные пять равновероятны.

## `enemy_base.gd`
В `setup()` рядом с `modulate = Color.WHITE` (около строки 161): если `ArtStyle.is_hd()` и у врага нет `stats["anim_rows"]` и он не `_neutral`: выбрать вариант и вызвать `_sprite.set_instance_shader_parameter(&"hue_shift", v.x)`, `&"sat_mul", v.y`, `&"val_mul", v.z`. Иначе (боссы, элита, враги из пула, которым раньше поставили вариант) выставить значения по умолчанию (0, 1, 1), чтобы вариант не «прилипал» к повторно используемому узлу из пула. Выбор: `randf() < Balance.ENEMY_VARIANT_BASE_CHANCE` даёт вариант 0, иначе случайный из индексов 1-5 (`randi_range(1, 5)`).
Тип `set_instance_shader_parameter` принадлежит `CanvasItem`, `_sprite` это `Sprite2D`.

## Приёмка
1. `--headless --quit` без ошибок.
2. Нет комментариев и ` as `.
3. В отчёте: какие строки изменены (номера), отступления.
