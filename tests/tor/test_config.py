import pytest

from backend.tor.config import TorConfig


def test_default_configuration(monkeypatch):
    monkeypatch.delenv("CHRONO_TOR_ENABLED", raising=False)
    config = TorConfig.from_env()

    assert config.enabled is False
    assert config.host == "127.0.0.1"
    assert config.control_port == 9051


def test_enabled_configuration(monkeypatch):
    monkeypatch.setenv("CHRONO_TOR_ENABLED", "true")

    config = TorConfig.from_env()

    assert config.enabled is True


def test_rejects_remote_control_host(monkeypatch):
    monkeypatch.setenv("CHRONO_TOR_HOST", "0.0.0.0")

    with pytest.raises(ValueError):
        TorConfig.from_env()


def test_rejects_invalid_port(monkeypatch):
    monkeypatch.setenv("CHRONO_TOR_CONTROL_PORT", "70000")

    with pytest.raises(ValueError):
        TorConfig.from_env()


def test_rejects_invalid_timeout(monkeypatch):
    monkeypatch.setenv("CHRONO_TOR_TIMEOUT", "30")

    with pytest.raises(ValueError):
        TorConfig.from_env()
