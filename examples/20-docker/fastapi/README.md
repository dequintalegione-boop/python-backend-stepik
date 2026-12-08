# FastAPI в контейнере

Из этой папки в официальном Docker:

```sh
docker build -t booking-api:dev .
docker run --rm -p 127.0.0.1:8000:8000 booking-api:dev
```

Открой http://127.0.0.1:8000/health, ожидаемый ответ: `{"status":"ok"}`. Uvicorn слушает все интерфейсы **в контейнере**, но публикация порта ограничена loopback хоста. Остановить контейнер: Ctrl+C. Не направляй учебный сервер в публичную сеть.

Прямой локальный запуск: `python -m pip install -r requirements.txt`, затем `python -m uvicorn main:app --host 127.0.0.1 --port 8000`. Указаны версии прямых зависимостей; полная воспроизводимость требует lock-файла и фиксации базового образа по digest.
