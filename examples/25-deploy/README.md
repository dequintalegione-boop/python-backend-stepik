# Локальная лабораторная с Nginx и HTTPS

Официальные Nginx, OpenSSL, curl и [демо FastAPI](../20-docker/fastapi/README.md). Этот пример не настраивает публичные DNS и сертификаты. Запусти FastAPI из его папки с `--host 127.0.0.1 --port 18104`. В новой терминальной вкладке из этой папки:

```sh
mkdir -p logs
nginx -p "$PWD/" -c nginx.conf -t
nginx -p "$PWD/" -c nginx.conf -g 'daemon off;'
```

Перейди на `http://127.0.0.1:18080/health`. Ожидается HTTP 200 и JSON `{"status":"ok"}`. Останови локальный Nginx через Ctrl+C. Для HTTPS в этой же папке сгенерируй отдельную учебную пару файлов:

```sh
openssl req -x509 -newkey rsa:2048 -nodes -days 1 -subj '/CN=127.0.0.1' -addext 'subjectAltName=IP:127.0.0.1' -keyout key.pem -out cert.pem
chmod 600 key.pem
nginx -p "$PWD/" -c nginx-tls.conf -t
nginx -p "$PWD/" -c nginx-tls.conf -g 'daemon off;'
```

Проверяй в другом терминале: `curl --cacert cert.pem https://127.0.0.1:18443/health`. Не отключай проверку сертификата и не отправляй приватный ключ в Git. Сертификат подходит только локальному примеру. Для публичного проекта нужен доверенный сертификат на свой домен и настройка продления.
