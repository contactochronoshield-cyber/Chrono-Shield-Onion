from unittest.mock import MagicMock, patch

import pytest

from backend.tor.config import TorConfig
from backend.tor.hidden_service import start_onion_service, stop_onion_service


def _config(enabled=True):
    return TorConfig(enabled=enabled, host="127.0.0.1", control_port=9051, timeout=1.0)


def test_disabled_raises():
    with pytest.raises(RuntimeError):
        start_onion_service(_config(enabled=False), target_port=5444)


@patch("backend.tor.hidden_service.Controller")
def test_creates_ephemeral_service(mock_controller_cls):
    mock_controller = MagicMock()
    mock_controller_cls.from_port.return_value = mock_controller
    mock_response = MagicMock()
    mock_response.service_id = "abcdef"
    mock_controller.create_ephemeral_hidden_service.return_value = mock_response

    controller, service_id = start_onion_service(_config(), target_port=5444, virtual_port=443)

    assert service_id == "abcdef"
    assert controller is mock_controller
    mock_controller.authenticate.assert_called_once()
    mock_controller.create_ephemeral_hidden_service.assert_called_once()


@patch("backend.tor.hidden_service.Controller")
def test_auth_failure_closes_controller(mock_controller_cls):
    mock_controller = MagicMock()
    mock_controller_cls.from_port.return_value = mock_controller
    mock_controller.authenticate.side_effect = Exception("auth failed")

    with pytest.raises(Exception):
        start_onion_service(_config(), target_port=5444)

    mock_controller.close.assert_called_once()


@patch("backend.tor.hidden_service.Controller")
def test_publish_failure_closes_controller(mock_controller_cls):
    mock_controller = MagicMock()
    mock_controller_cls.from_port.return_value = mock_controller
    mock_controller.create_ephemeral_hidden_service.side_effect = Exception("timeout")

    with pytest.raises(Exception):
        start_onion_service(_config(), target_port=5444)

    mock_controller.close.assert_called_once()


def test_stop_removes_and_closes():
    mock_controller = MagicMock()
    stop_onion_service(mock_controller, "abcdef")
    mock_controller.remove_ephemeral_hidden_service.assert_called_once_with("abcdef")
    mock_controller.close.assert_called_once()
