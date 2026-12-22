"""Publica un onion service efímero (v3) para el listener de enrolamiento/canary.

Requiere un proceso Tor corriendo localmente con ControlPort habilitado
(ver docs/tor-layer.md). Este módulo no instala ni arranca Tor: solo habla
con su puerto de control vía la librería `stem`.
"""
import logging

from stem.control import Controller

logger = logging.getLogger("ChronoTor")


def start_onion_service(config, target_port=None, virtual_port=None, key_type="NEW",
                         key_content="ED25519-V3", password=None):
    """Crea un onion service efímero que expone target_port local como virtual_port.

    Devuelve (controller, service_id). El llamador debe mantener `controller`
    vivo y llamar a stop_onion_service al terminar. El servicio es efímero:
    la llave vive en memoria del proceso de Tor y no persiste si Tor se
    reinicia, así que la dirección .onion cambia en cada publicación.
    """
    if not config.enabled:
        raise RuntimeError("La capa Tor está deshabilitada (CHRONO_TOR_ENABLED=false)")

    target_port = target_port or config.hs_target_port
    virtual_port = virtual_port or config.hs_virtual_port

    controller = Controller.from_port(address=config.host, port=config.control_port)
    try:
        if password:
            controller.authenticate(password=password)
        else:
            controller.authenticate()
    except Exception:
        controller.close()
        raise

    try:
        response = controller.create_ephemeral_hidden_service(
            {virtual_port: target_port},
            key_type=key_type,
            key_content=key_content,
            await_publication=True,
            timeout=config.hs_await_timeout,
        )
    except Exception:
        controller.close()
        raise

    onion_address = f"{response.service_id}.onion"
    logger.info(
        "Onion service publicado: %s (puerto virtual %s -> local %s)",
        onion_address, virtual_port, target_port,
    )
    return controller, response.service_id


def stop_onion_service(controller, service_id):
    """Retira el onion service efímero y cierra la conexión de control."""
    controller.remove_ephemeral_hidden_service(service_id)
    controller.close()
