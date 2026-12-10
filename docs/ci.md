# Пайплайн CI

## Дефект 1. CI не запускався для pull request

Початкова конфігурація запускала CI лише після push у `main`. На першому коміті PR #21 відпрацювали окремі workflow курсу, а перевірки `lint`, `test` і `build` не з'явилися.

Додали подію `pull_request` у `.github/workflows/ci.yml`. Вона запустила всі три job ще до злиття. [Початкова перевірка курсу](https://github.com/100kgtrotila/engineering-culture-2026/actions/runs/48614088371) · [Перший прогін CI на PR](https://github.com/100kgtrotila/engineering-culture-2026/actions/runs/48614362252)

## Дефект 2. Лінтер запускався без коду репозиторію

На першому прогоні CI job `lint` впав у `setup-python`. Кеш pip шукав `pyproject.toml` або `requirements.txt`, але робочий каталог job ще був порожній.

Додали `actions/checkout` перед `actions/setup-python` у job `lint`. Тепер job отримує код і може виконати `make lint`. [Помилка на кроці setup-python](https://github.com/100kgtrotila/engineering-culture-2026/actions/runs/48614362252) · [Прогін із виправленим lint](https://github.com/100kgtrotila/engineering-culture-2026/actions/runs/48614466267)

## Дефект 3. Job test лишався зеленим після падіння тесту

Тимчасовий тест із хибним твердженням дав `1 failed, 46 passed`. Команда `make test` завершилася з помилкою, але job `test` мав статус success через `continue-on-error: true`. Job `build`, який теж запускає тести для звіту покриття, упав.

Прибрали `continue-on-error` і повторили прогін із тим самим тимчасовим тестом. Після перевірки видалили цей тест із гілки. [Зелений test із падінням у журналі](https://github.com/100kgtrotila/engineering-culture-2026/actions/runs/48614466267/job/149395392753) · [Прогін після виправлення](https://github.com/100kgtrotila/engineering-culture-2026/actions/runs/48614637128/job/149396008665)
