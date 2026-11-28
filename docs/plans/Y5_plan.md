# План Ы5: выбор кассеты, меню в комнате, миграция graveyard

Автор: Claude, 2026-11-28. Источник: `docs/BLOCK_Y.md` раздел 8 (карта миграции), код `scripts/ui/graveyard.gd` (856 строк), `main_menu.gd`, `scene_flow.gd`.

## Как graveyard устроен (факты)
- `_ready` (81-112): музыка `menu`, ачивка `heroes_all`, `_ids` из `CharacterLibrary.ids()`, `_fresh = Profile.fresh_unlocks()`, выбранный `Profile.selected`; строит фон, шапку, сетку могил (19), панель досье, кнопку меню; `Profile.announce(_fresh)`; если вернулись с арены (`SceneFlow.from_arena`) герой выходит из ворот.
- Ввод (`_input` 599-652): стрелки и WASD выбор, `N` записки (`NotesPanel`), `P` конура (`KennelPanel`, если `Profile.dog_owned`), `open_book` книга оружия, `dossier` досье, `menu_back` назад в меню, Enter/пробел `_choose`.
- `_choose` (739-765): закрытый герой: статус «ЗАКОПАН НАГЛУХО»; при `Profile.danger_unlocked > 0` открывается выбор опасности (653-720: 6 черепов `assets/ui/danger_<d>.png`, A/D уровень); иначе запись `Profile.selected`, `GameState.character`, `GameState.danger`, `GameState.daily = false`, `Profile.last_danger`, `Profile.save()`, герой идёт к воротам и `SceneFlow.go(GAME_SCENE)`.
- `_refresh` (766-805): данные карточки: `CharacterLibrary.title/tagline/stat_lines/weapon_line/dash_line/trait_line/unlock_text/progress_text/quip/sprite_sheet`, `ArtStyle.show_hero`.

## Подэтапы
| Подэтап | Что | Кто |
|---|---|---|
| Ы5а | Меню и кладбище внутри экрана ТВ по центру 16:9, комната и реквизит по бокам на широких окнах (`ArtStyle.is_tv_scene`, `SafeFrame`), звук `console_grab` на «Играть» | Claude, СДЕЛАНО |
| Ы5б | Новый экран выбора кассеты `scenes/ui/cassette_select.tscn` (ящик 19 кассет, вкладыш с досье, опасность, вставка и старт забега); кнопка «Играть» ведёт на него | Pro код, Flash смоук, Claude ревью и скрипт тестов |
| Ы5в | Возврат с арены (смерть Б: кассета выезжает, победа: перемотка), полка забракованных (записи смертей, `tombstones`), перенос записок, конуры, книги оружия на новый экран, удаление `graveyard.gd` по таблице раздела 8 | позже, ПЛАН после Ы5б |

Правило: старый `graveyard` остаётся, пока Ы5в не повторит все пункты таблицы раздела 8.
