import json
import logging
import socket
import subprocess
import sys

from fastapi.testclient import TestClient

from app.main import app
from app.observability import JsonFormatter, metrics

client = TestClient(app)


def test_responses_have_unique_request_ids():
    first = client.get("/health")
    second = client.get("/health")

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.headers.get("X-Request-ID")
    assert second.headers.get("X-Request-ID")
    assert first.headers["X-Request-ID"] != second.headers["X-Request-ID"]


def test_metrics_counts_requests_and_separates_4xx_from_5xx():
    metrics.reset()

    client.get("/health")
    client.get("/items")
    client.get("/items/999999")
    client.post("/items", json={"title": ""})

    body = client.get("/metrics").json()
    assert body["requests_total"] >= 4
    assert body["errors_total"] == 0
    assert body["status_codes"]["200"] >= 2
    assert body["status_codes"]["404"] == 1
    assert body["status_codes"]["422"] == 1
    assert isinstance(body["duration_ms_p95"], float)


def test_json_formatter_outputs_utc_iso_and_extra_fields():
    formatter = JsonFormatter()
    record = logging.LogRecord(
        name="app",
        level=logging.WARNING,
        pathname=__file__,
        lineno=1,
        msg="request",
        args=(),
        exc_info=None,
    )
    record.event = "request"
    record.request_id = "abc12345"
    record.method = "GET"
    record.path = "/items/999"
    record.status = 404
    record.duration_ms = 1.23

    parsed = json.loads(formatter.format(record))
    assert parsed["level"] == "warning"
    assert parsed["event"] == "request"
    assert parsed["request_id"] == "abc12345"
    assert parsed["status"] == 404
    assert "+" in parsed["ts"] or parsed["ts"].endswith("Z")


def test_healthcheck_script_fails_on_closed_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]

    done = subprocess.run(
        [sys.executable, "tools/healthcheck.py", f"http://127.0.0.1:{port}"],
        capture_output=True,
        text=True,
    )
    assert done.returncode != 0
