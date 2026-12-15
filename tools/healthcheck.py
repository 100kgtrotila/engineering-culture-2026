#!/usr/bin/env python3
"""Перевірка доступності сервісу за ендпойнтом /health.

Приймає базову адресу сервісу першим аргументом (наприклад, http://127.0.0.1:8000),
дописує /health і завершується з кодом 0 при HTTP 200 або 1 при помилці/таймауті.
"""

from __future__ import annotations

import sys
import urllib.error
import urllib.request

TIMEOUT_SECONDS = 5.0


def main() -> int:
    if len(sys.argv) < 2 or not sys.argv[1].strip():
        sys.stderr.write("Використання: python3 tools/healthcheck.py <base_url>\n")
        return 1

    base = sys.argv[1].rstrip("/")
    url = f"{base}/health"
    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT_SECONDS) as response:
            if response.status == 200:
                return 0
            sys.stderr.write(f"healthcheck failed: HTTP {response.status}\n")
            return 1
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, OSError) as exc:
        sys.stderr.write(f"healthcheck failed: {exc}\n")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
