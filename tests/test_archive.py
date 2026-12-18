from types import SimpleNamespace

import app.archive as archive


def test_window_rotates_once_and_keeps_new_samples(monkeypatch):
    now = 0.0
    monkeypatch.setattr(archive, "time", SimpleNamespace(monotonic=lambda: now))
    window = archive.RecentWindow()

    assert window.observe(10) is None
    assert window.observe(20) is None
    assert window.observe(30) == 15.0

    now = archive.WINDOW_SECONDS
    assert window.observe(40) is None
    assert window.observe(50) is None
    assert window.observe(60) == 45.0

    now = 2 * archive.WINDOW_SECONDS
    assert window.observe(70) is None
    assert window.observe(80) is None
    assert window.observe(90) == 75.0


def test_rotation_resets_incomplete_sample_group(monkeypatch):
    now = 0.0
    monkeypatch.setattr(archive, "time", SimpleNamespace(monotonic=lambda: now))
    window = archive.RecentWindow()

    assert window.observe(10) is None
    assert window.observe(20) is None
    now = archive.WINDOW_SECONDS
    assert window.observe(30) is None
    assert window.observe(40) is None
    assert window.observe(50) == 35.0
