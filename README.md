# Python Backend с нуля: от первой функции до своего API

Материалы [курса на Stepik](https://stepik.org/course/310671/syllabus): примеры, мини-проекты, конфигурации и тесты. Это дополнение к урокам, а не публикация ответов к заданиям. Сам [учебный план](COURSE_OUTLINE.md) сохранён отдельно.

К большинству начальных примеров достаточно Python 3.11+. Для сторонних инструментов ориентируйся на README нужной папки. Приватный репозиторий доступен только тем, кому уже выдан доступ. Задания в Stepik не требуют доступа к GitHub.

| Модуль | Что открыть |
| --- | --- |
| 01. Старт | [Ввод и вывод](examples/01-start/hello_booking.py) |
| 02. Типы и строки | [Цена в копейках и f-строка](examples/02-values/receipt.py) |
| 03. Условия и циклы | [Свободные места](examples/03-control-flow/availability.py) |
| 04. Коллекции | [Список без повторов](examples/04-collections/roster.py) |
| 05. Функции | [Функция проверки мест](examples/05-functions/booking_rules.py) |
| 06. Модули и окружение | [Импорт и запуск примера](examples/06-modules/README.md) |
| 07. Файлы, JSON и ошибки | [Сохранение и чтение](examples/07-json/storage.py) |
| 08. Классы | [Модели занятий](examples/08-classes/models.py) |
| 09. Консольный проект | [Команды и сохранение](examples/09-console/README.md) |
| 10. Тесты | [Параметризация pytest](examples/10-tests/test_booking_rules.py) |
| 11. HTTP | [Запрос и ответ с заголовками](examples/11-http/request-response.md) |
| 12. FastAPI | [Маршруты и запуск](examples/12-fastapi/README.md) |
| 13. Валидация | [Проверка API через TestClient](examples/13-validation/test_api.py) |
| 14. SQL | [Таблицы, внешний ключ и JOIN](examples/14-sql/joins.sql) |
| 15. PostgreSQL | [Транзакции и EXPLAIN](examples/15-postgresql/README.md) |
| 16. ORM | [SQLAlchemy, тесты API и Alembic](examples/16-orm/README.md) |
| 17. Вход и права | [Пароль, соль и сравнение](examples/17-auth/passwords.py) |
| 18. Асинхронность | [TaskGroup](examples/18-async/check_slots.py) |
| 19. Redis | [Команды TTL](examples/19-redis/redis-demo.txt), [cache-aside](examples/19-redis/cache_aside.py) |
| 20. Docker и Compose | [Первый образ](examples/20-docker/README.md), [FastAPI + PostgreSQL](examples/20-docker/compose/README.md) |
| 21. Архитектура | [Локальная транзакция с outbox](examples/21-architecture/outbox.py) |
| 22. RabbitMQ | [Локальная публикация и ACK](examples/22-rabbitmq/README.md) |
| 23. Kafka | [Локальный прогон Kafka и отчёт](examples/23-kafka/README.md) |
| 24. Наблюдаемость | [Журнал с request_id](examples/24-observability/logs.py) |
| 25. Деплой | [Локальные Nginx и HTTPS](examples/25-deploy/README.md) |
| 26. Итоговый проект | [Запуск, сценарий, ограничения и тесты](examples/26-booking-project/README.md) |

[Исходники схем Graphviz](illustrations/README.md) можно перерисовать или изменить. В примерах только вымышленные данные. Не отправляй в Git учебные базы, файлы .env, пароли и закрытые ключи.
