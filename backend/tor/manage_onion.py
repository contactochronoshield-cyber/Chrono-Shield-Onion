"""CLI: publica el listener de enrolamiento/canary como onion service efímero.

Uso:
    CHRONO_TOR_ENABLED=true python -m backend.tor.manage_onion

Requiere Tor corriendo localmente con ControlPort habilitado
(ver docs/tor-layer.md). No publica el mesh mTLS ni el dashboard
administrativo: esos canales se quedan fuera de Tor.
"""
import logging
import signal
import sys
import time

from .config import TorConfig
from .hidden_service import start_onion_service, stop_onion_service

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ChronoTorCLI")


def main():
    config = TorConfig.from_env()
    if not config.enabled:
        print("CHRONO_TOR_ENABLED no está en 'true'. Nada que publicar.")
        sys.exit(1)

    controller, service_id = start_onion_service(config)
    print(f"Onion service activo: http://{service_id}.onion:{config.hs_virtual_port}/canary")
    print("Presiona Ctrl+C para detenerlo.")

    def _shutdown(signum, frame):
        print("Deteniendo onion service...")
        stop_onion_service(controller, service_id)
        sys.exit(0)

    signal.signal(signal.SIGINT, _shutdown)
    signal.signal(signal.SIGTERM, _shutdown)
    while True:
        time.sleep(3600)


if __name__ == "__main__":
    main()
