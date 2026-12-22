import socket


def check_tor_control(config):
    if not config.enabled:
        return {
            "enabled": False,
            "available": False,
            "status": "disabled",
        }

    try:
        with socket.create_connection(
            (config.host, config.control_port),
            timeout=config.timeout,
        ):
            return {
                "enabled": True,
                "available": True,
                "status": "reachable",
            }
    except (OSError, TimeoutError):
        return {
            "enabled": True,
            "available": False,
            "status": "unreachable",
        }
