import os
from dataclasses import dataclass


@dataclass(frozen=True)
class TorConfig:
    enabled: bool = False
    host: str = "127.0.0.1"
    control_port: int = 9051
    timeout: float = 1.0
    hs_target_port: int = 5444
    hs_virtual_port: int = 443
    hs_await_timeout: float = 60.0

    @classmethod
    def from_env(cls):
        enabled = os.getenv("CHRONO_TOR_ENABLED", "false").lower()
        host = os.getenv("CHRONO_TOR_HOST", "127.0.0.1")
        port = int(os.getenv("CHRONO_TOR_CONTROL_PORT", "9051"))
        timeout = float(os.getenv("CHRONO_TOR_TIMEOUT", "1.0"))
        hs_target_port = int(os.getenv("CHRONO_TOR_HS_TARGET_PORT", "5444"))
        hs_virtual_port = int(os.getenv("CHRONO_TOR_HS_VIRTUAL_PORT", "443"))
        hs_await_timeout = float(os.getenv("CHRONO_TOR_HS_AWAIT_TIMEOUT", "60"))

        if enabled not in ("true", "false"):
            raise ValueError("Invalid CHRONO_TOR_ENABLED")

        if not host or host not in ("127.0.0.1", "localhost", "::1"):
            raise ValueError("Tor control host must be loopback")

        if not 1 <= port <= 65535:
            raise ValueError("Invalid Tor control port")

        if not 0.1 <= timeout <= 10:
            raise ValueError("Invalid Tor timeout")

        if not 1 <= hs_target_port <= 65535:
            raise ValueError("Invalid Tor hidden service target port")

        if not 1 <= hs_virtual_port <= 65535:
            raise ValueError("Invalid Tor hidden service virtual port")

        if not 5 <= hs_await_timeout <= 300:
            raise ValueError("Invalid Tor hidden service await timeout")

        return cls(
            enabled=enabled == "true",
            host=host,
            control_port=port,
            timeout=timeout,
            hs_target_port=hs_target_port,
            hs_virtual_port=hs_virtual_port,
            hs_await_timeout=hs_await_timeout,
        )
