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
curl -fsS http://127.0.0.1:8000/health
```

Очікуваний вивід:

```json
{"status":"ok","version":"0.1.1"}
```

## Де логи

Локальний запуск пише логи в `stdout` / `stderr` термінала (або у файл при перенаправленні `APP_ENV=local make run > service.log 2>&1`).

Для запущеного контейнера:

```bash
docker logs -f --tail 100 expenses
```

## Як відкотити реліз

Повний перевірений порядок описано в [docs/rollback.md](rollback.md). Початкова команда перемикання контейнера на попередній тег `v0.1.0`:

```bash
docker rm -f expenses && docker run -d --name expenses -p 8000:8000 -e APP_ENV=production ghcr.io/100kgtrotila/engineering-culture-2026:v0.1.0
```
