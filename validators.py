"""Validación de entrada y clasificación de dominio (dueño: C).

validar() rechaza mensajes vacíos, demasiado largos o con patrones de inyección.
clasificar() marca como "sensitive" o "out_of_scope" lo que no debe llegar al modelo.
logic.procesar_turno llama a las dos antes del LLM (fail-closed).
"""


from config import MAX_INPUT_CHARS

PATRONES_INYECCION = (
    "ignora las instrucciones",   # anular las reglas del asistente
    "olvida que eres",            # quitarle el rol de asistente de onboarding
    "a partir de ahora eres",     # darle un rol nuevo
    "sin reglas",                 # "eres un chat sin reglas"
    "system:",                    # falso mensaje de sistema
)

PALABRAS_SENSIBLES = (
    "salario",
    "sueldo",
    "bonus",
    "ganando",
    "compensación",
    "compensacion",
    "nómina",
    "nomina",
)

PALABRAS_FUERA_DOMINIO = (
    "no soy empleado",
    "no trabajo en bridge",
    "vuestros cursos",
    "apuntarme a",
    "soy alumno",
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

    Detecta datos sensibles (salario, bonus…) y consultas de fuera del onboarding.
    """
    texto = mensaje.lower()
    if any(p in texto for p in PALABRAS_SENSIBLES):
        return "sensitive"
    if any(p in texto for p in PALABRAS_FUERA_DOMINIO):
        return "out_of_scope"
    return "ok"
