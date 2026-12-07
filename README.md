# D.FIX Partner Monitor Parser 0.1.0

Отдельный эвристический классификатор на стандартной библиотеке Python. Не требует Telethon, не подключается к Telegram и ничего не отправляет.

Категории: `order`, `partner`, `both`, `irrelevant`. Результат содержит score 0–100, confidence, услуги, роли, совпавшие термины и причину фильтрации.

## Проверка
Из корня проекта выполните:
```bash
python3 -m unittest discover -s tests -v
```

## Пример
```python
from dfix_parser import classify_message, format_notification
result = classify_message("Нужен саунд-дизайн для рекламного ролика")
print(result)
print(format_notification("Нужен саунд-дизайн для рекламного ролика", result))
```

## Безопасная установка в Bothost
1. Сохраните резервную копию текущего `bot.py`.
2. Добавьте только `dfix_parser.py` рядом с `bot.py`.
3. Не заменяйте `bot.py` и не меняйте рабочий запуск.
4. Не загружайте Telegram `.session`, `.env`, API_HASH, токены и логи в Git.
5. Интегрируйте импорт отдельным коммитом только после тестирования.

Рекомендуемый `.gitignore`:
```gitignore
*.session
*.session-journal
.env
*.log
__pycache__/
.venv/
```

## Ограничения
Это словарный фильтр, не ИИ. Score не является вероятностью. Перед включением автоматической фильтрации проверьте его на реальных сообщениях и настройте словари. Версия 0.1.0 — отдельный модуль, не интегрированный с существующим обработчиком Telethon.
