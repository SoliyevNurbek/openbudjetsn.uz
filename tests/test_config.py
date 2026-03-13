import os

from app.core.config import get_settings, is_owner


def test_owner_ids_can_be_changed_via_env(monkeypatch):
    monkeypatch.setenv("OWNER_IDS", "100,200")
    settings = get_settings()

    assert settings.owner_ids == [100, 200]
    assert is_owner(100) is True
    assert is_owner(200) is True
    assert is_owner(300) is False

    monkeypatch.setenv("OWNER_IDS", "200")
    settings = get_settings()

    assert settings.owner_ids == [200]
    assert is_owner(100) is False
    assert is_owner(200) is True


def test_owner_ids_empty_result(monkeypatch):
    monkeypatch.setenv("OWNER_IDS", "")

    settings = get_settings()
    assert settings.owner_ids == []
    assert is_owner(100) is False
