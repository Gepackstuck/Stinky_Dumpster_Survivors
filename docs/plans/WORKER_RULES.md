# Общие правила для воркеров (deepseek-flash)

Это общий блок правил. Каждое задание ссылается на него: «правила из docs/plans/WORKER_RULES.md».

- Менять только файлы, перечисленные в задании. Не коммитить, не пушить, не создавать ветки, не делать `add`, `stash`, `rebase`.
- В коде нет комментариев и приведения типов `as`. GDScript типизированный, `snake_case`, `PascalCase` для классов, числа баланса в `Balance`, пути через `res://`. `.reduce` вместо `.map().filter()`. Не писать `await` в `_process` и `_physics_process`.
- Python только `tools/_venv/py/bin/python -I`.
- Новые тексты через `tr("КЛЮЧ")`, ключи ru и en в отчёт (Claude внесёт в `translations/ui.csv`). Без мата, без оскорблений игрока, без кринжа.
- Только HD-стиль, классику не трогать.
- Проверка Godot: `"$HOME/Library/Application Support/Steam/steamapps/common/Godot Engine/Godot.app/Contents/MacOS/Godot" --headless --quit` без ошибок (кроме «resources still in use at exit»).
- Не сходится с кодом или заданием: остановиться и спросить координатора (`ask`), не импровизировать.
- Отчёт до 6-8 строк: что сделано, отступления, что осталось.
