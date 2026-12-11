"""Validación de entrada y clasificación de dominio (dueño: C).

STUB del día 1: deja pasar casi todo. Mantened las firmas: logic.procesar_turno
ya las llama, así que el chat será fail-closed en cuanto las implementéis.
"""


def validar(mensaje: str) -> list[str]:
    """Devuelve la lista de errores del mensaje (vacía si es válido).

    TODO (C, D2): vacío, longitud máxima (MAX_INPUT_CHARS) y patrones de inyección.
    """
    if not (mensaje or "").strip():
        return ["El mensaje no puede estar vacío."]
    return []


def clasificar(mensaje: str) -> str:
    """Devuelve "ok", "sensitive" u "out_of_scope".

    TODO (C, D3): detectar datos sensibles (salarios, bonus…) y consultas
    fuera del onboarding de empleados de Bridge SA.
    """
    return "ok"
