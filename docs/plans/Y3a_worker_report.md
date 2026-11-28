# Отчёт Ы3а (Pro): expand для широких экранов, комната, безопасная зона

## Что сделано

1. **Режим растяжения.** `scripts/autoload/art_style.gd`: `_sync_wide()` вызывается из `_process` и по `get_window().size_changed`. Если текущая сцена — арена (`scene_file_path == ARENA_SCENE`) и аспект окна > 16/9 + `Balance.WIDE_ASPECT_EPS`, ставится `CONTENT_SCALE_ASPECT_EXPAND`, иначе `KEEP`. `wide = max(аспект_окна / (16/9), 1.0)` уходит в uniform шейдера. Узкие (16:10) остаются в KEEP с полосами — осознанное решение.

2. **Безопасная зона.** Новый `scripts/ui/safe_frame.gd` (`class_name SafeFrame`): статический `rect(viewport) -> Rect2` (центральная `Balance.SAFE_BASE_SIZE = 480x270`) и `attach(root)` (TOP_LEFT якорь, позиция/размер по безопасной зоне, пересчёт по `size_changed` через реестр корней, отсоединение по `tree_exiting`). `attach` применён к корневым Control: HUD, баннер волны, экран уровня/Ларёк, пауза, смерть, победа, рулетка, заставка босса, дуэль, всплывашка достижения.

3. **Шейдер.** `assets/shaders/horror_grade.gdshader`: uniform `wide`, `bezel`, `room_tex`, `use_room`. Картинка всегда 16:9: `pos.x *= wide`, SDF `hs = (aspect/wide, 1)`, сэмплируется центральная полоса шириной `1/wide`. Вне картинки: комната `room_tex` (cover по высоте, по центру; без текстуры — прежний градиент), вокруг картинки процедурная рамка корпуса (`bezel = CRT_BEZEL`, в плоском режиме уходит в ноль). При `wide=1` раскладка совпадает с прежней.

4. **Комната.** `tools/paint/room.py` генерирует `assets/hd/ui/room.png` 3840x1080 (32:9): обои в плесени/потёках/трещинах, гнилые доски пола, окно с дождём и крестом слева, лампа на проводе справа, тени по углам, мусор. Центр (под ТВ) без деталей. Приставка/кассеты/ящик не рисовал (Ы3б). Загрузка в шейдер через `TEX.load_tex` в `ArtStyle._apply_crt_params`, манифест не нужен.

5. **Баланс.** В `Balance`: `CRT_BEZEL = 0.012`, `SAFE_BASE_SIZE = Vector2(480, 270)`, `WIDE_ASPECT_EPS = 0.02`.

## Места привязки к краям экрана и что сделано

- `enemy_pointer.gd`, `pile_pointer.gd` — брали `SCREEN = 480x270` и канвас-трансформ; перевёл на `SafeFrame.rect(get_viewport())`: вычитаю `safe.position` при переводе мир→экран, границы `safe.size` (указатель теперь по краю картинки 16:9, а не всего вьюпорта).
- `wave_banner.gd` — хардкод-центрирование `(480 - BANNER_SIZE.x)*0.5` и мини-подписи на x=0; добавил `SafeFrame.rect(...).position.x`.
- `achievements.gd` — всплывашка на x=140; сдвигаю по `SafeFrame.rect(...).position.x` в `_show_next`.
- `victory_cutscene.gd` — фиксированный `size = 480x270`; `SafeFrame.attach(self)`.
- `screen_fx.gd`, `weather_overlay.gd`, `wave_modifiers.gd` — эффекты на весь вьюпорт (виньетка, погода, тьма/фильтры), оставил как есть (по схеме «можно оставить»).
- `weapon_panel.gd` — внутри HUD-корня, отдельная привязка не нужна.

## Экраны, которые не вызвал в смоуке

Экран уровня и экран смерти не снимал в `aspect_shots`: их вызов требует полного потока (`wave_ended`→шоп/событие/лотерея для уровня; `player_died`→итоги для смерти) и паузы, что рисковало уронить гарантированный `ASPECT DONE`. Их корни используют тот же `SafeFrame.attach`, что и пауза (проверена на 3440x1440: фон и панель отцентрованы, по бокам комната).

## Проверки

- `godot --headless --quit` — без ошибок.
- `tools/check_stage.sh docs/plans/Y3a_allowed.txt` — `ИТОГ: ПРОШЛО` (область, комментарии, `as`, Godot).
- `aspect_shots.tscn` (оконный, screen 0): `viewport=480x270 aspect=KEEP wide=1.000` (1280x720), `480x270 KEEP 1.000` (1280x800), `645x270 EXPAND 1.344` (3440x1440), `957x270 EXPAND 1.995` (3440x970), `ASPECT DONE`. Скриншоты `tools/_preview/aspect/*.png` (9 шт., ненулевые), HUD отцентрован (`pos=(82.5,0)` на 3440x1440).

## Вопросы

Нет. Красоту комнаты оценивают Claude и пользователь (я картинку не вижу).
