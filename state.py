"""Estado de sesión: empleado, día de onboarding e historial (dueño: A)."""


def inicializar_estado(empleado: dict, dia_onboarding: int = 1) -> dict:
    """TODO (A, D3): helpers para añadir mensajes y recuperar los últimos MAX_HISTORY."""
    return {
        "empleado": empleado,
        "dia_onboarding": dia_onboarding,
        "messages": [],
    }
