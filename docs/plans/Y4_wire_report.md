# Отчёт Ы4-подключение: звуки ТВ и приставки в игре

Исполнитель: deepseek-flash. Звуковые файлы не создавались и не трогались.

## Что подключено

1. `scripts/autoload/art_style.gd:131` - `ArtStyle.play_power_on()`: первой строкой `AudioManager.play_sfx(&"tv_on", 0.0)`, до проверки `_grade_mat`.
2. `scripts/ui/room_props.gd:71-79` - `RoomProps.set_console_state(state)`: выход без звука, если состояние не изменилось; при переходе в `&"loading"` - `tape_load` (строка 77), при переходе в `&"chew"` - `tape_chew` (строка 79); `&"idle"` без звука.
3. `scripts/player/player_controller.gd:391-396` - `PlayerController._on_hurt`: после фактического прохода урона (`EventBus.player_hit.emit`) играет `tv_hit` (строка 396) с `pitch_var = 0.0`, только если `Settings.fx_quality > 0` и прошло не меньше `Balance.TV_HIT_SFX_GAP` от прошлого раза. Таймер - `Time.get_ticks_msec()` в `_tv_hit_ms` (`player_controller.gd:37`). Уворот, каска, отпор вонью и удар после конца забега звук не дают (выход раньше).
4. `scripts/autoload/balance.gd:1185` - `const TV_HIT_SFX_GAP: float = 0.25`.

Остальные звуки (`tv_off`, `tv_hum`, `tape_insert`, `tape_eject`, `tape_rewind`, `tape_stop`, `tape_rattle*`, `console_grab`) не подключались. Комментариев не добавлял, `as` не добавлял, новых чисел вне `Balance` нет.

## Проверка

`grep -rn "tv_on\|tape_load\|tape_chew\|tv_hit" scripts`:

```
scripts/ui/room_props.gd:77:			AudioManager.play_sfx(&"tape_load", 0.0)
scripts/ui/room_props.gd:79:			AudioManager.play_sfx(&"tape_chew", 0.0)
scripts/autoload/art_style.gd:131:	AudioManager.play_sfx(&"tv_on", 0.0)
scripts/player/player_controller.gd:37:var _tv_hit_ms: int = 0
scripts/player/player_controller.gd:394:		if now_ms - _tv_hit_ms >= int(Balance.TV_HIT_SFX_GAP * 1000.0):
scripts/player/player_controller.gd:395:			_tv_hit_ms = now_ms
scripts/player/player_controller.gd:396:			AudioManager.play_sfx(&"tv_hit", 0.0)
```

`bash tools/check_stage.sh docs/plans/Y4_allowed.txt`:

```
ПРОШЛО Область изменений
ПРОШЛО Комментарии в добавленном коде
ПРОШЛО Приведение типов as
ПРОШЛО Godot без ошибок
ИТОГ: ПРОШЛО
```

## Что учесть дальше

- `&"chew"` пока никто не выставляет (`main_level.gd` ставит только `loading` и `idle`); ветка готова под Ы5.
- Если параллельный исполнитель ещё не сгенерировал `assets/sfx/tape_load.wav` / `tape_chew.wav` / `tv_on*.wav` / `tv_hit*.wav`, вызовы просто молчат - это ожидаемо, код менять не нужно.
- Прогон Godot рождает `.uid`-заглушки для четырёх старых смоук-скриптов (`tools/smoke/aspect_shots.gd.uid`, `crt_shots`, `perf_crowd`, `power_on_shots`), которых нет в git и нет в allowlist. Они удалены, на момент финального прогона область изменений чистая; если Godot создаст их снова - это не мои правки.
