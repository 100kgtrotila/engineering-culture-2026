"""Структуроване JSON-логування та лічильники метрик сервісу."""

from __future__ import annotations

import json
import logging
import math
import sys
from datetime import UTC, datetime

_EXTRA_KEYS = (
    "event",
    "request_id",
    "method",
    "path",
    "status",
    "duration_ms",
    "error",
    "item_id",
    "app_name",
    "app_env",
)


class JsonFormatter(logging.Formatter):
    """Форматує кожен запис логу в один рядок JSON із часом у UTC."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, object] = {
            "ts": datetime.now(UTC).isoformat(),
            "level": record.levelname.lower(),
            "event": getattr(record, "event", record.getMessage()),
        }
        for key in _EXTRA_KEYS:
            if key == "event":
                continue
            value = getattr(record, key, None)
            if value is not None:
                payload[key] = value
        return json.dumps(payload, ensure_ascii=False)


class MetricsStore:
    """In-memory лічильники запитів, 5xx-помилок і тривалості відповідей."""

    def __init__(self) -> None:
        self._requests_total = 0
        self._errors_total = 0
        self._status_codes: dict[str, int] = {}
        self._durations_ms: list[float] = []

    def record(self, status: int, duration_ms: float) -> None:
        self._requests_total += 1
        if status >= 500:
            self._errors_total += 1
        code = str(status)
        self._status_codes[code] = self._status_codes.get(code, 0) + 1
        self._durations_ms.append(duration_ms)

    def p95_ms(self) -> float:
        if not self._durations_ms:
            return 0.0
        ordered = sorted(self._durations_ms)
        index = min(len(ordered) - 1, math.ceil(0.95 * len(ordered)) - 1)
        return round(ordered[index], 2)

    def snapshot(self) -> dict[str, object]:
        return {
            "requests_total": self._requests_total,
            "errors_total": self._errors_total,
            "status_codes": dict(sorted(self._status_codes.items())),
            "duration_ms_p95": self.p95_ms(),
        }

    def reset(self) -> None:
        self._requests_total = 0
        self._errors_total = 0
        self._status_codes.clear()
        self._durations_ms.clear()


def configure_logging(level: str = "info") -> logging.Logger:
    """Налаштовує логер сервісу на вивід JSON-рядків у stdout."""
    app_logger = logging.getLogger("app")
    app_logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    app_logger.propagate = False
    if not app_logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonFormatter())
        app_logger.addHandler(handler)
    return app_logger


metrics = MetricsStore()
