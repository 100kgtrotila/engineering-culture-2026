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
```

Очікуваний вивід `/health`:

```json
{"status":"ok","version":"0.1.1"}
```

Для локального сервісу з актуального `main` додатково доступні метрики:

```bash
curl -fsS http://127.0.0.1:8000/metrics
```

Опублікований образ `v0.1.1` відповідає стану ЛР6. Метрики та структуроване логування з'явилися в ЛР9, тому для їх перевірки запустіть актуальний код локально або зберіть локальний образ командою `make build`.

## Де логи

Сервіс з актуального `main` пише структуровані однорядкові JSON-логи в `stdout` (поля `ts`, `level`, `event`, `request_id`, `method`, `path`, `status`, `duration_ms`; access-лог `uvicorn` вимкнений). Для релізного образу `v0.1.1` Docker показує логи версії ЛР6.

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

## Інцидент: GET /items віддає 500

Якщо частка 5xx зростає, перевірте логи й клас винятку. Ось команди для локального сервісу, що пише лог у файл:

```bash
grep '"status": 500' service.log | tail -10
curl -fsS http://127.0.0.1:8000/metrics
python3 tools/healthcheck.py http://127.0.0.1:8000
```

При `ZeroDivisionError` у `archive.py` першою дією відключіть виклик `window.observe` у `storage.py` окремим fix-PR або відкотіть реліз за [rollback.md](rollback.md). Після перезапуску перевірте /health і виконайте `python3 tools/load.py --seconds 120`. У звіті не має бути 500.

Деталі відтворення та причини описано у [постмортемі](postmortems/2026-12-18-archive-window.md).
