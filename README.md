# Трекер спільних витрат

[![CI](https://github.com/100kgtrotila/engineering-culture-2026/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/100kgtrotila/engineering-culture-2026/actions/workflows/ci.yml)

## Призначення

Веб-сервіс на FastAPI для фіксації та перегляду спільних витрат у невеликій групі — наприклад, під час спільної поїздки, оренди житла або організації події. Учасники можуть додавати записи про витрати, оновлювати й видаляти їх, фільтрувати за статусом (`new`, `in_progress`, `done`), сортувати за датою створення та отримувати службове текстове зведення. Дані зберігаються у пам'яті процесу, а HTTP API документується через OpenAPI.

Поточні ендпойнти API:

- `GET /health` — перевірка стану сервісу та його версії
- `GET /metrics` — лічильники запитів, 5xx-помилок, розбивка за кодами та `duration_ms_p95`
- `GET /items` — список витрат (`?status=new|in_progress|done`, `?sort=created_at|-created_at`, `?q=текст` — пошук у назві без урахування регістру)
- `POST /items` — створення витрати (`title`, `description`, `status`)
- `GET /items/{item_id}` — деталі витрати за `item_id`
- `PATCH /items/{item_id}` — часткове оновлення витрати
- `DELETE /items/{item_id}` — видалення витрати (`204 No Content`)
- `GET /summary` — текстове зведення записів (заголовок `X-Internal-Key`)
- `GET /reports/summary` — кількість записів за статусами
- `GET /reports/export.csv` — CSV зі списком записів; копія зберігається в `exports/`. Необов'язковий `filename` приймає лише ім'я CSV без шляху (наприклад, `report.csv`); недопустиме ім'я повертає `422`.

## Вимоги

- Python `>= 3.12`
- `make` (Linux / macOS / WSL; на Windows — або WSL / GitHub Codespaces для команд `Makefile`, або прямий запуск через PowerShell без `make`)
- Docker `>= 24` — для запуску контейнерного образу або `make build`

Перед запуском перевірте наявність інструментів:

```bash
python --version   # або python3 --version (потрібно >= 3.12)
make --version     # якщо make не знайдено на Windows, див. блок PowerShell або Codespaces нижче
```

## Запуск

### Варіант 1. Linux / macOS / WSL (через `Makefile`)

```bash
git clone https://github.com/100kgtrotila/engineering-culture-2026.git
cd engineering-culture-2026
cp .env.example .env
APP_ENV=local make run
```

Перший запуск створює `.venv` і встановлює залежності. Сервіс доступний на `http://127.0.0.1:8000`, документація OpenAPI — на `http://127.0.0.1:8000/docs`.

### Варіант 2. Windows PowerShell (без `make`)

```powershell
git clone https://github.com/100kgtrotila/engineering-culture-2026.git
cd engineering-culture-2026
Copy-Item .env.example .env
python -m venv .venv
.venv\Scripts\pip install -e ".[dev]"
$env:APP_ENV = "local"
.venv\Scripts\python -m app
```

### Варіант 3. GitHub Codespaces (у браузері, нічого не встановлюючи)

1. На сторінці репозиторію натисніть **Code → Codespaces → Create codespace on main**.
2. У терміналі Codespaces виконайте `cp .env.example .env && APP_ENV=local make run`.
3. На вкладці **Ports** відкрийте переадресований порт `8000` (або в другому терміналі виконайте перевірку нижче).

Перевірка працездатності в іншому терміналі:

```bash
curl http://127.0.0.1:8000/health
```

Очікувана відповідь:

```json
{"status":"ok","version":"0.1.1"}
```

### Запуск готового образу з релізу

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/100kgtrotila/engineering-culture-2026:v0.1.1
```

## Конфігурація

Конфігурація читається зі змінних оточення у `src/app/config.py` і `src/app/summary.py`. Для локальної роботи скопіюйте `.env.example` у `.env` (файл `.env` додано до `.gitignore` і не потрапляє в Git). Без `APP_ENV` сервіс не стартує.

| Змінна | Призначення | Значення за замовчуванням |
| :--- | :--- | :--- |
| `APP_NAME` | Назва сервісу в OpenAPI | `Starter Service` |
| `APP_ENV` | Середовище запуску (`local`, `dev`, `production`) | Обов'язкова |
| `APP_HOST` | Хост, на якому слухає `uvicorn` | `127.0.0.1` |
| `APP_PORT` | Порт сервера | `8000` |
| `APP_LOG_LEVEL` | Рівень логування | `info` |
| `APP_RELOAD` | Автоперезавантаження (`1`/`true`/`yes` або `0`) | `0` |
| `INTERNAL_API_KEY` | Ключ для `GET /summary` у заголовку `X-Internal-Key` (порожній — `503`) | Порожній |

## Тести

```bash
make test
make lint
```

На Windows без `make` (після створення `.venv` із варіанта 2):

```powershell
.venv\Scripts\python -m pytest
.venv\Scripts\python -m ruff format --check .
.venv\Scripts\python -m ruff check .
```

- `make test` запускає `pytest`; очікується зелений прогін усіх тестів API та `legacy/pricing.py` (`passed`, код виходу `0`).
- `make lint` запускає `ruff format --check .` і `ruff check .` (код виходу `0`, без помилок стилю).
- Контракт `Makefile`: `make lint`, `make test`, `make run`, `make build` (допоміжні: `make install`, `make clean`, `make help`).

## Документація

- Тека документації в репозиторії: [docs/](docs/) ([docs/index.md](docs/index.md), [docs/runbook.md](docs/runbook.md), [docs/slo.md](docs/slo.md), [docs/security.md](docs/security.md), [docs/onboarding.md](docs/onboarding.md), [docs/rollback.md](docs/rollback.md), [docs/ci.md](docs/ci.md), [docs/adr/](docs/adr/)).
- Сайт документації (GitHub Pages): https://100kgtrotila.github.io/engineering-culture-2026/
