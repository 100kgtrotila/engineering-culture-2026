# Onboarding

## Звіт, який написав я

Запасний проєкт курсу: https://github.com/LyahovchukSergiy/sensor-log
Звіт: https://github.com/LyahovchukSergiy/sensor-log/issues/26
Час проходу: близько 1 хвилини (39 секунд). У чистому клоні перевірено встановлення залежностей, збірку та запуск контейнера, `/healthz` і `/readings`. Виявлено відсутній lockfile, неправильний порядок створення конфігурації та збірки, незадокументовану змінну токена і розбіжність портів. Після уточнення команд сервіс запустився.

Попередня додаткова перевірка README одногрупника: https://github.com/pavloSlovikovskyi/engineering-culture-2026_slovikovskyi/issues/36 (6 хвилин).

Оскільки таблиця ротації для ЛР8 недоступна, звіт для валідатора оформлено в запасному проєкті курсу.

## Зауваження про мій README

Звіт: https://github.com/100kgtrotila/engineering-culture-2026/issues/57

1. `APP_ENV=local make run` падав у Windows Git Bash через відсутність `make`. Додано попередню перевірку `python --version` і `make --version` та пояснення щодо вибору середовища.
2. Не вистачало окремої інструкції запуску без `make` на Windows. Додано перевірений блок команд для Windows PowerShell (`.venv\Scripts\pip`, `$env:APP_ENV = "local"`, `.venv\Scripts\python -m app`) і команди тестів/лінтера без `make`.
3. Шлях запуску в GitHub Codespaces був описаний одним рядком. Розгорнуто покроковий сценарій від відкриття Codespace до перевірки переадресованого порту `8000` і `/health`.
