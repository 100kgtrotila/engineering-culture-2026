# Трекер спільних витрат

[![CI](https://github.com/100kgtrotila/engineering-culture-2026/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/100kgtrotila/engineering-culture-2026/actions/workflows/ci.yml)

Веб-сервіс на FastAPI для фіксації та перегляду спільних витрат у невеликій групі — наприклад, під час спільної поїздки, оренди житла або організації події. Учасники можуть додавати записи про витрати, вказувати опис і статус розрахунку (`new`, `in_progress`, `done`), а також переглядати повний список або окремий запис за ідентифікатором.

Сервіс зберігає дані у пам'яті процесу та надає HTTP API з автоматичною документацією OpenAPI.

## Вимоги

- Python 3.12 або новіший
- `make` (Linux / macOS / WSL / Git Bash)
- Docker — для складання контейнерного образу через `make build`

Якщо локально не встановлено `make` або Python 3.12+, проєкт можна запустити у **GitHub Codespaces** (`Code → Codespaces → Create codespace on main`): оточення з Python, `make` і залежностями налаштовується автоматично.

## Запуск

Клонуйте репозиторій і запустіть сервіс однією командою:

```bash
git clone https://github.com/100kgtrotila/engineering-culture-2026.git
cd engineering-culture-2026
APP_ENV=local make run
```

Перший запуск автоматично створить віртуальне оточення `.venv` і встановить залежності. Після старту сервіс доступний за адресою `http://127.0.0.1:8000`, а інтерактивна документація API — за адресою `http://127.0.0.1:8000/docs`.

Перевірка працездатності в іншому вікні термінала:

```bash
curl http://127.0.0.1:8000/health
```

Очікувана відповідь:

```json
{"status":"ok","version":"0.1.1"}
```

## Запуск з релізу

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/100kgtrotila/engineering-culture-2026:v0.1.1
```

Перевірте стан сервісу на `http://127.0.0.1:8000/health`.

## Поточні ендпойнти API

- `GET /health` — перевірка стану сервісу та його версії
- `GET /items` — отримати список витрат (підтримує `?status=new|in_progress|done` та `?sort=created_at|-created_at`)
- `POST /items` — створити новий запис про витрату (`title`, `description`, `status`)
- `GET /items/{item_id}` — отримати деталі однієї витрати за `item_id`
- `PATCH /items/{item_id}` — частково оновити витрату (`title`, `description`, `status`)
- `DELETE /items/{item_id}` — видалити витрату за `item_id` (`204 No Content`)
- `GET /summary` — текстове зведення записів (потребує заголовка `X-Internal-Key`)

## Тести та перевірка коду

```bash
make test
make lint
```

- `make test` запускає `pytest` для перевірки API та модулів сервісу.
- `make lint` запускає `ruff format --check .` і `ruff check .` для перевірки форматування, стилю та імпортів.

## Контракт Makefile

У проєкті зафіксовані чотири базові цілі:

- `make lint` — статичні перевірки коду
- `make test` — запуск автотестів
- `make run` — локальний запуск сервісу з автоперезавантаженням
- `make build` — складання Docker-образу

Допоміжні цілі: `make install`, `make clean`, `make help`.

## Змінні оточення

Конфігурація читається зі змінних оточення у `src/app/config.py`. Для локального запуску скопіюйте `.env.example` у `.env` і за потреби задайте потрібні значення:

```bash
cp .env.example .env
```

Файл `.env` додано до `.gitignore` і не потрапляє в Git. Задайте `APP_ENV=local` у `.env` для локального запуску. Для інших змінних значення за замовчуванням наведено в таблиці.

| Змінна | Призначення | Значення за замовчуванням |
| :--- | :--- | :--- |
| `APP_NAME` | Назва сервісу у заголовку OpenAPI та виводі при старті | `Starter Service` |
| `APP_ENV` | Назва середовища запуску (`local`, `dev`, `production` тощо) | Обов'язкова |
| `APP_HOST` | Хост, на якому слухає `uvicorn` | `127.0.0.1` |
| `APP_PORT` | Порт, на якому слухає `uvicorn` | `8000` |
| `APP_LOG_LEVEL` | Рівень логування сервера | `info` |
| `APP_RELOAD` | Автоперезавантаження при зміні коду (`1`/`true`/`yes` або `0`) | `0` |
| `INTERNAL_API_KEY` | Ключ доступу до `GET /summary` у заголовку `X-Internal-Key` (порожній — вимкнено, `503`) | Порожній |

## Поточні обмеження сервісу

- Дані витрат зберігаються в пам'яті процесу та очищуються після перезапуску.
- Логування в `src/app/main.py` реалізоване через `print`.
- Авторизація та розширена валідація доступу відсутні.
