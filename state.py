
"""Estado de sesión: empleado, día de onboarding e historial."""

from config import MAX_HISTORY


def inicializar_estado(empleado: dict, dia_onboarding: int = 1) -> dict:
    """Inicializa el estado de una sesión."""

    return {
        "empleado": empleado,
        "dia_onboarding": dia_onboarding,
        "messages": []
    }


def anadir_mensaje(state: dict, role: str, text: str) -> None:
    """Añade un mensaje y mantiene como máximo MAX_HISTORY mensajes."""

    if role not in ("user", "assistant"):
        raise ValueError("Rol de mensaje no válido")

    state["messages"].append({
        "role": role,
        "text": text
    })

    state["messages"] = state["messages"][-MAX_HISTORY:]


def obtener_historial(state: dict) -> list[dict]:
    """Devuelve los últimos MAX_HISTORY mensajes."""

    return state.get("messages", [])[-MAX_HISTORY:]
