from unittest.mock import patch

from backend.tor.config import TorConfig
from backend.tor.health import check_tor_control


def test_disabled_tor():
    config = TorConfig(enabled=False)

    result = check_tor_control(config)

    assert result["status"] == "disabled"
    assert result["available"] is False


def test_reachable_control_port():
    config = TorConfig(enabled=True)

    with patch("backend.tor.health.socket.create_connection"):
        result = check_tor_control(config)

    assert result["status"] == "reachable"


def test_unreachable_control_port():
    config = TorConfig(enabled=True)

    with patch(
        "backend.tor.health.socket.create_connection",
        side_effect=ConnectionRefusedError,
    ):
        result = check_tor_control(config)

    assert result["status"] == "unreachable"
