FROM python:3.12-slim

WORKDIR /app

# Налаштування запуску передаємо через оточення контейнера.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

# Шар залежностей кешується окремо від коду застосунку.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ ./src/

# Сервісу достатньо прав непривілейованого користувача.
RUN useradd --create-home --uid 1000 app \
    && mkdir /app/exports \
    && chown app:app /app/exports
USER app

# Використовуємо ту саму точку входу, що й make run.
EXPOSE 8000
CMD ["python", "-m", "app"]
