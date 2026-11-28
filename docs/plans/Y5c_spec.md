# Задание Ы5в: возврат с арены на кассеты, полка забракованных, перенос записок, конуры и книги

Исполнитель: deepseek-pro. Заказчик: Claude. Контекст: `docs/plans/Y5_plan.md`, `docs/BLOCK_Y.md` раздел 1 (концовки) и раздел 8 (таблица миграции), код `scripts/ui/cassette_select.gd` (Ы5б), `scripts/ui/graveyard.gd` (читать, НЕ менять и не удалять: удаление делаю я после тебя), `scripts/autoload/scene_flow.gd`.

## Правила (обязательны)
- Менять только файлы из `docs/plans/Y5c_allowed.txt`. Не коммитить, не пушить, не создавать ветки, не делать `add`, `stash`, `rebase`.
- Нет комментариев, нет `as`. Типизация, числа в `Balance`, пути `res://`. Не использовать `await` в `_process`/`_physics_process`. Только HD-стиль. Новые тексты сразу ru и en в `translations/ui.csv`. Без мата, без оскорблений игрока (правило 12).
- Если задание не сходится с кодом, спросить (`ask`).

## Что сделать

### 1. Возврат с арены на экран кассет
- `SceneFlow` (`scripts/autoload/scene_flow.gd`): новое поле `var return_kind: StringName = &""` (`&"death"`, `&"win"`, пусто).
- Места возврата переключить с `res://scenes/ui/graveyard.tscn` на `res://scenes/ui/cassette_select.tscn`, выставляя перед переходом `SceneFlow.from_arena = true` и `SceneFlow.return_kind`: `scripts/ui/death_screen.gd:303-304` (`&"death"`), `scripts/ui/victory_cutscene.gd:6,106` (константа и переход, `&"win"`), `scripts/levels/win_gate.gd:4,54` (`&"win"`, для обеих веток: ролик победы и прямой переход), `scripts/ui/duel_screen.gd:51` (`&""`, без анимации).
- `CassetteSelect`: при входе с `SceneFlow.from_arena == true` выбор ставится на `Profile.selected` (если открыт), `from_arena` сбрасывается, ввод блокируется на время анимации:
  - `&"death"` (смерть Б, зажёвывание): `ArtStyle.room_props().set_console_state(&"chew")` (если не `null`), 1.2 с «зажёванная» выбранная кассета дрожит на месте с лентой, затем звук `tape_eject` и кассета выезжает на своё место в ящике (из-за верхней границы экрана вниз за 0.5 с), приставка `idle`;
  - `&"win"` (перемотка): звук `tape_rewind` на 1.6 с, выбранная кассета стоит, её катушки в окне вращаются (достаточно покачивания и мигания подсветки), затем звук `tape_stop` и кассета «встаёт» на место (короткий отскок);
  - пустой `return_kind`: без анимации.
- `Balance`: `CASSETTE_RETURN_DEATH_SEC = 1.2`, `CASSETTE_RETURN_WIN_SEC = 1.6`, `CASSETTE_EJECT_SEC = 0.5`.

### 2. Полка забракованных
- Панель-оверлей `scripts/ui/reject_shelf.gd` (`class_name RejectShelf extends Control`, сигнал `closed`, по образцу `NotesPanel`): заголовок «ЗАБРАКОВАННЫЕ» (ru/en), для каждого открытого героя, у которого `Profile.stat(StringName("deaths_" + String(id))) >= 1`, мини-кассета `cassette_scrap.png` (масштаб около 0.45; на ней портрет-наклейка не нужна), подпись с именем (`CharacterLibrary.short_title`) и числом смертей; декор по порогам как в `graveyard.gd:495-540` (`Balance.GRAVE_MUSHROOM_DEATHS` грибы `assets/ui/grave_mushroom.png` 3 кадра, `Balance.GRAVE_FLY_DEATHS` мухи `assets/sprites/fx_fly.png` 2 кадра, самому дохлому при `>= Balance.GRAVE_MONUMENT_MIN` памятник `assets/ui/grave_monument.png` 2 кадра); пустое состояние: текст «ПОКА НИ ОДНОЙ ЗАБРАКОВАННОЙ» (ru/en). Закрытие: `menu_back`, клик вне панели или кнопка «НАЗАД». Рамка и цвета как у карточки в `cassette_select.gd`.
- В `CassetteSelect`: открывается клавишей `B` (физический `KEY_B`) и кнопкой «ПОЛКА» (внизу слева над подсказкой, мышь); пока открыта, остальной ввод заблокирован.

### 3. Перенос записок, конуры, книги оружия
В `CassetteSelect._input` повторить из `graveyard.gd:599-640`: `N` записки (`NotesPanel.new()`, `closed` сигнал), `P` конура (`KennelPanel`, только если `Profile.dog_owned`), `open_book` книга оружия (`WeaponBook` через `preload("res://scripts/ui/weapon_book.gd")`, закрытие `menu_back` как в graveyard). Пока открыта любая панель, ввод экрана кассет блокируется, `menu_back` закрывает панель, а не выходит в меню. Подсказка внизу: добавить `N`, `P`, `B`, книга (по `InputMode.hint`, строки в `ui.csv`).

### 4. Звук гула (опционально, если легко)
Не делать, пропустить (`tv_hum` в этом этапе не подключается).

## Критерии приёмки
- `tools/test_stage.sh y5c --full` (я допишу блок) без провалов; `godot --headless --quit` без ошибок.
- Смерть и победа ведут на экран кассет с нужной анимацией, затем ввод работает; повторный выбор и вставка стартуют забег.
- `B`, `N`, `P`, книга оружия открываются и закрываются.
- `scripts/ui/graveyard.gd`, `scenes/ui/graveyard.tscn` не изменены.

## Отчёт (до 10 строк)
Файлы, `check_stage.sh`, вопросы.
