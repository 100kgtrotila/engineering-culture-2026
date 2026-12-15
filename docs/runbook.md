# Runbook

## Як запустити

Локально:

```bash
APP_ENV=local make run
```

Із контейнерного образу:

```bash
docker run -d --name expenses -p 8000:8000 -e APP_ENV=production ghcr.io/100kgtrotila/engineering-culture-2026:v0.1.1
```

## Як перевірити, що сервіс живий

```bash
python3 tools/healthcheck.py http://127.0.0.1:8000
curl -fsS http://127.0.0.1:8000/health
curl -fsS http://127.0.0.1:8000/metrics
```

Очікуваний вивід `/health`:

```json
{"status":"ok","version":"0.1.1"}
```

## Де логи

Сервіс пише структуровані однорядкові JSON-логи в `stdout` (поля `ts`, `level`, `event`, `request_id`, `method`, `path`, `status`, `duration_ms`; access-лог `uvicorn` вимкнений).

Локальний запуск із записом у файл і пошуком помилок:

```bash
APP_ENV=local make run > service.log 2>&1
grep '"status": 404' service.log | head -5
grep '"level": "error"' service.log | head -5
```

Для запущеного контейнера:

```bash
docker logs -f --tail 100 expenses
```

## Як відкотити реліз

Повний перевірений порядок описано в [docs/rollback.md](rollback.md). Початкова команда перемикання контейнера на попередній тег `v0.1.0`:

```bash
docker rm -f expenses && docker run -d --name expenses -p 8000:8000 -e APP_ENV=production ghcr.io/100kgtrotila/engineering-culture-2026:v0.1.0
```
