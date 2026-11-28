# Задание Ы4-подключение: звуки ТВ и приставки в игре

Исполнитель: deepseek-flash. Заказчик: Claude. Параллельно другой Flash генерирует звуки (`tools/gen_audio_tv.py`, `assets/sfx/tv_*.wav`, `tape_*.wav`, `console_grab.wav`): ты их НЕ создаёшь и не трогаешь. Если файла ещё нет, `AudioManager.play_sfx` просто ничего не играет, это нормально.

## Правила
- Менять только: `scripts/autoload/art_style.gd`, `scripts/ui/room_props.gd`, `scripts/player/player_controller.gd`, `scripts/autoload/balance.gd`, `docs/plans/Y4_wire_report.md`. Не коммитить, не делать `add`, `stash`, `rebase`, не создавать ветки.
- Нет комментариев, нет приведения типов `as`, типизация, числа только в `Balance`. Не использовать `await` в `_process` и `_physics_process`. Только HD-стиль. Если задание не сходится с кодом, спросить (`ask`).
- Образец вызова звука: `AudioManager.play_sfx(&"имя")` (`scripts/autoload/audio_manager.gd`, `play_sfx(sfx_name, pitch_var = 0.05, pitch = 1.0)`; варианты `_2`, `_3` выбираются автоматически, если вызывать по базовому имени; проверить в `audio_manager.gd` около строки 172-180).

## Что подключить (имена звуков фиксированы)
1. `ArtStyle.play_power_on()` (`art_style.gd`): в начале вызвать `AudioManager.play_sfx(&"tv_on", 0.0)`.
2. `RoomProps.set_console_state(state)` (`room_props.gd`): при переходе в `&"loading"` играть `tape_load`, при `&"chew"` играть `tape_chew` (только при смене состояния, не каждый кадр); `&"idle"` без звука.
3. `PlayerController._on_hurt` (`player_controller.gd:367`): при получении урона короткие помехи `tv_hit` (метод `play_sfx(&"tv_hit", 0.0)`), но не чаще, чем раз в `Balance.TV_HIT_SFX_GAP` (0.25 с; сделай таймер по `Time.get_ticks_msec()`), и только если `Settings.fx_quality > 0`.
4. Остальные звуки (`tv_off`, `tv_hum`, `tape_insert`, `tape_eject`, `tape_rewind`, `tape_stop`, `tape_rattle*`, `console_grab`) в этом этапе не подключаются: они понадобятся в Ы5 и Ы10. Добавь в `Balance` константы-имена не надо, просто не трогай.
5. Константа `TV_HIT_SFX_GAP = 0.25` в `Balance`.

## Приёмка
- `godot --headless --quit` без ошибок.
- `grep -n "tv_on\|tape_load\|tape_chew\|tv_hit" scripts` показывает ровно эти вызовы.
- `tools/check_stage.sh docs/plans/Y4_allowed.txt` без `--no-godot`: ПРОШЛО по областям комментариев, `as` и Godot (область изменений может показать файлы параллельного исполнителя, они в списке).

## Отчёт одним сообщением
Файлы и строки вызовов, вывод `check_stage.sh`.
