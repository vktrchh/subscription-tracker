# subscription-tracker

## Локальный запуск через Docker Compose

1. Создать файл `.env` на основе `.env.example`.
2. Задать собственные DJANGO_SECRET_KEY и POSTGRES_PASSWORD.
3. Создать директорию `nginx/certs` и сгенерировать локальный TLS-сертификат:

```bash
openssl req -x509 -newkey rsa:2048 -sha256 -nodes -days 90 -keyout nginx/certs/server.key -out nginx/certs/server.crt -subj "/CN=localhost" -addext "subjectAltName=DNS:localhost,IP:127.0.0.1"
```

4. Запустить приложение:

```bash
docker compose up -d --build
```

Frontend: https://localhost:8443

API: https://localhost:8443/api/v1

MailHog: http://localhost:8025

Для локальной разработки используется самоподписанный сертификат.
Для публичного развёртывания необходим доверенный TLS-сертификат.

Файл `.env` и приватные ключи не добавляются в Git.