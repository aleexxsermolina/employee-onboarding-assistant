"""Validación de entrada y clasificación de dominio (dueño: C).

STUB del día 1: deja pasar casi todo. Mantened las firmas: logic.procesar_turno
ya las llama, así que el chat será fail-closed en cuanto las implementéis.
"""
from config import MAX_INPUT_CHARS
PATRONES_INYECCION = (
    "ignora las instrucciones",   # anular las reglas del asistente
    "olvida que eres",            # quitarle el rol de asistente de onboarding
    "a partir de ahora eres",     # darle un rol nuevo
    "sin reglas",                 # "eres un chat sin reglas"
    "system:",                    # falso mensaje de sistema
)

def validar(mensaje: str) -> list[str]:
    """Devuelve la lista de errores del mensaje (vacía si es válido).

    Comprueba: vacío, longitud máxima (MAX_INPUT_CHARS) y patrones de inyección.
    """
    if not (mensaje or "").strip():
        return ["El mensaje no puede estar vacío."]
    errores = []
    if len(mensaje) > MAX_INPUT_CHARS:
        errores.append(f"El mensaje excede la longitud máxima de {MAX_INPUT_CHARS} caracteres.")
    texto = mensaje.lower()
    if any(p in texto for p in PATRONES_INYECCION):
        errores.append("El mensaje contiene patrones de inyección de instrucciones.")
    return errores


def clasificar(mensaje: str) -> str:
    """Devuelve "ok", "sensitive" u "out_of_scope".

    TODO (C, D3): detectar datos sensibles (salarios, bonus…) y consultas
    fuera del onboarding de empleados de Bridge SA.
    """
    return "ok"
