# Відкат 0.1.1 на 0.1.0

## Що сталось

12 грудня 2026 року запустили опублікований образ `v0.1.1` зі старою командою, у якій `APP_ENV` не задано. Контейнер завершився з кодом 3.

```bash
docker run --rm -p 8000:8000 ghcr.io/100kgtrotila/engineering-culture-2026:v0.1.1
```

```text
Стартує Starter Service, оточення
INFO:     Started server process [1]
INFO:     Waiting for application startup.
ERROR:    Traceback (most recent call last):
  File "/usr/local/lib/python3.12/site-packages/starlette/routing.py", line 661, in lifespan
    async with self.lifespan_context(app) as maybe_state:
               ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/site-packages/fastapi/routing.py", line 265, in merged_lifespan
    async with nested_context(app) as maybe_nested_state:
               ^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/app/src/app/config.py", line 42, in lifespan
    raise RuntimeError(
RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.

ERROR:    Application startup failed. Exiting.
```

## Як зрозуміли

Рядок `RuntimeError: Змінна оточення APP_ENV не задана` вказав на пропущений параметр запуску. Команда з помилкою завершилася за 1,78 секунди після запуску.

## Що зробили

Повернули попередній образ і перевірили `/health` у другому терміналі.

```bash
docker run --rm -p 8000:8000 ghcr.io/100kgtrotila/engineering-culture-2026:v0.1.0
curl http://127.0.0.1:8000/health
```

```json
{"status":"ok","version":"0.1.0"}
```

Від першого запуску `v0.1.1` о 20:33:31.701 до успішного `/health` на `v0.1.0` о 20:33:34.653 минуло **0 хвилин і 2,95 секунди**. Перед вимірюванням обидва образи завантажили з GHCR, тому час завантаження в цю цифру не входить.

## Що далі

Після відкату зупинили контейнер `v0.1.0` і запустили той самий `v0.1.1` з явною конфігурацією. Ця команда стоїть у README.

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/100kgtrotila/engineering-culture-2026:v0.1.1
curl http://127.0.0.1:8000/health
```

```json
{"status":"ok","version":"0.1.1"}
```

## Що зробили б інакше

Під час перевірки PR запустили б зібраний контейнер із робочим набором змінних оточення та перевірили `/health`. Зміна вимагала нової конфігурації, тому в нотатках до релізу окремо показали б повну команду оновлення.
