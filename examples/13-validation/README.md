# Валидация и тесты API

Из этой папки в отдельном окружении: `python -m pip install -r requirements.txt`, затем `python -m unittest -v test_api.py`. Два теста проверяют 201/200/204/404 и неверный ввод 422 с повтором 409. TestClient не открывает сетевой порт.
