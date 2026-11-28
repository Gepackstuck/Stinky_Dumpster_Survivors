# Задание Ы5б: экран выбора кассеты

Исполнитель: deepseek-pro. Заказчик: Claude. Контекст: `docs/plans/Y5_plan.md` (прочитать целиком), `docs/BLOCK_Y.md` раздел 8 («Выбор героя»), раздел 2 решения 4, 5, 10, 12. Параллельно Flash пишет смоук `tools/smoke/cassette_shots.*` (его файлы не трогать).

## Правила (обязательны)
- Менять только файлы из `docs/plans/Y5b_allowed.txt`. Не коммитить, не пушить, не создавать ветки, не делать `add`, `stash`, `rebase`.
- Нет комментариев, нет приведения типов `as` (приведения через типизированные переменные, `get_node_or_null` в типизированную переменную). Типизация, числа в `Balance`, пути `res://`. Не использовать `await` в `_process` и `_physics_process`. Только HD-стиль. Новые тексты сразу в `translations/ui.csv` (ru и en, по образцу соседних строк; ключи через `tr`). Без мата, без оскорблений игрока, без кринжа (правило 12).
- `scripts/ui/graveyard.gd` НЕ менять и не удалять (остаётся до Ы5в). Читать его для логики.
- Если задание не сходится с кодом, спросить (`ask`).

## Что сделать
Новый экран `scenes/ui/cassette_select.tscn` + `scripts/ui/cassette_select.gd` (`class_name CassetteSelect extends Control`, корень Control во весь экран, `SafeFrame.attach(self)` в `_ready`; координаты в рамке 480x270). Добавить сцену в `ArtStyle.TV_SCENES` (`scripts/autoload/art_style.gd`). В `scripts/ui/main_menu.gd` кнопка «Играть» (около строки 99) ведёт на `res://scenes/ui/cassette_select.tscn` вместо `GRAVEYARD_SCENE`; остальные ветки (Продолжить, ежедневка, режимы, возврат из арены) НЕ менять.

Экран (в стиле «Кислотный Кринж» и сеттинга: ящик, пластиковые кассеты, ТВ-экран; рисовать готовыми PNG кассет `assets/hd/ui/cassettes/cassette_<id>.png`, `_sel.png`, `_lock.png`, загрузка через `TEX.load_tex`, фон меню как у `main_menu.gd` (ground) допустим):
1. Слева ящик с кассетами: сетка 5 колонок x 4 ряда на 19 героев в порядке `CharacterLibrary.ids()`, кассеты масштабом около 0.75 (подбери так, чтобы вся сетка влезла слева примерно в 260x170 рамки). Выбранная рисуется как `_sel` и покачивается (±1 px, период 1.2 с), закрытый (`!Profile.is_unlocked(id)`) как `_lock`. Новые открытия (`Profile.fresh_unlocks()`) помечаются жёлтой точкой на корешке.
2. Справа вкладыш (карточка) выбранного: имя (`CharacterLibrary.title`), подпись `tagline`, портрет `ArtStyle.show_hero` по образцу `graveyard.gd` (`_refresh`), плюсы и минусы `stat_lines`, оружие `weapon_line`, рывок `dash_line`, фишка `trait_line`; для закрытого: условие `unlock_text` и `progress_text` и подпись «СТЁРТО» без портрета.
3. Внизу ряд опасности: если `Profile.danger_unlocked > 0`, значки `assets/ui/danger_<d>.png` (как в `_open_picker`, `graveyard.gd:653-720`), переключение клавишами `move_left/right` при фокусе на ряде (фокус переключается `move_up/down` между сеткой и рядом); начальное значение `Profile.last_danger`, ограничено `Profile.danger_unlocked`.
4. Ввод: клавиши и геймпад (`move_*`, `ui_left/right/up/down`, `ui_accept`, `menu_back` назад в `res://scenes/ui/main_menu.tscn`); мышь как дополнение: наведение выбирает кассету, клик по выбранной вставляет, отдельная кнопка «ВСТАВИТЬ» (клик). Звуки: `tape_rattle` при смене выбора (вызывать `play_sfx(&"tape_rattle")`), `console_grab` при подтверждении, `tape_insert` при вставке; закрытая кассета при подтверждении: короткий отказ (дрожание), без перехода.
5. Вставка (выбор закрытого героя запрещён): `Profile.selected = id`, `Profile.save()`, `GameState.character = id`, `GameState.danger = выбранная`, `GameState.daily = false`, `Profile.last_danger = danger` (логика `graveyard.gd:739-765`); кассета съезжает вниз за рамку за `Balance.CASSETTE_INSERT_SEC = 0.5`, на экране появляется значок PLAY (нарисовать пиксельный треугольник кодом из `Polygon2D`/`Label` с символом из шрифта или нарисованной текстурой; без ColorRect-заглушек), затем `SceneFlow.go("res://scenes/levels/main.tscn", Vector2.DOWN)`; в комнате `ArtStyle.room_props().set_console_state(&"loading")` если не `null`. Ввод на время вставки блокируется.
6. Музыка `menu` как в `graveyard.gd:82`. При входе `Profile.announce(Profile.fresh_unlocks())` и ачивка `heroes_all` как в `graveyard.gd:82-84`.
7. Константы в `Balance`: `CASSETTE_INSERT_SEC`, `CASSETTE_GRID_COLS = 5`, `CASSETTE_SCALE = 0.75`, `CASSETTE_BOB_PX = 1.0`, `CASSETTE_BOB_PERIOD = 1.2`.

## Критерии приёмки
- `tools/test_stage.sh y5b --full` (я допишу блок; ты можешь запустить без `--full`) без провалов.
- `godot --headless --quit` без ошибок.
- «Играть» из меню открывает экран; можно выбрать кассету клавиатурой, мышью; открытый герой стартует забег; закрытый не стартует; Esc возвращает в меню.
- Старый `graveyard` остаётся рабочим (возврат с арены).

## Отчёт (до 10 строк)
Файлы, выводы `check_stage.sh`, вопросы.
