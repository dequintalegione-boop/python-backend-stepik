# ORM и миграции по отдельности

Установи зависимости из requirements.txt в новом окружении. Из этой папки `python query_slots.py` показывает выборку, `python -m pytest -q` проверяет API. Отдельно в папке `migrations-demo` выполни `alembic upgrade head`, затем `alembic current` и учебный `alembic downgrade base`. Миграционный пример создаёт отдельную учебную SQLite-базу. Не применяй downgrade к своей рабочей базе.
