# Notification Service

Асинхронный сервис отправки уведомлений (email / sms / telegram — заглушки) на Flask + Celery + RabbitMQ + PostgreSQL.

## Архитектура

```
            ┌────────────┐    POST /notifications     ┌─────────────┐
   client ─►│  Flask API │────────────────────────────►│ PostgreSQL  │
            │ (gunicorn) │   INSERT row (status=queued)│             │
            └─────┬──────┘                             └──────▲──────┘
                  │                                           │
                  │ celery.delay(id)                          │ UPDATE status
                  ▼                                           │
            ┌────────────┐    consume task        ┌──────────┴──────┐
            │  RabbitMQ  │───────────────────────►│ Celery worker   │
            └────────────┘                        │ (stub send)     │
                                                  └─────────────────┘
```

API валидирует payload, сохраняет запись в БД (`status=queued`) и публикует задачу в брокер. Worker забирает задачу, имитирует отправку, обновляет статус (`sent` / `failed`).

## Запуск

```bash
cp .env.example .env
docker compose up --build -d
```

* `api` — http://localhost:8000
* `rabbitmq` management UI — http://localhost:15672 (guest/guest)

## API

### POST /api/v1/notifications

```bash
curl -X POST http://localhost:8000/api/v1/notifications \
  -H 'Content-Type: application/json' \
  -d '{"type": "email", "recipient": "user@example.com", "subject": "Hello", "message": "hi"}'
```

Ответ `201`:
```json
{ "id": "9bc2…", "status": "queued" }
```

### GET /api/v1/notifications/\<id\>

```bash
curl http://localhost:8000/api/v1/notifications/<id>
```

Ответ `200`:
```json
{ "id": "9bc2…", "status": "sent", "error": null }
```

### GET /api/v1/notifications?status=&limit=&offset=

```bash
curl 'http://localhost:8000/api/v1/notifications?status=failed&limit=20&offset=0'
```

## Логирование

Структурированный JSON в stdout. Ключевые события:

| event | где |
|---|---|
| `service.create` | уведомление сохранено и поставлено в очередь |
| `service.send.start` | воркер начал обработку |
| `service.send.ok` | отправка успешна |
| `service.send.failed` | отправка упала, статус `failed` |
| `service.send.notfound` | задача пришла с несуществующим id |

## Тесты

```bash
make install
make test
```
