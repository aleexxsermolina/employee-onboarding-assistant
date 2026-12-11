"""Cliente del LLM (dueño: B).

STUB del día 1: devuelve datos de prueba sin llamar a la API, para que el resto
del equipo pueda trabajar desde el primer día. Mantened la firma.
"""

from config import MODEL, TEMPERATURE


def llamar_llm(
    prompt: str,
    *,
    model: str = MODEL,
    temperature: float = TEMPERATURE,
    json_mode: bool = False,
) -> tuple[str, dict]:
    """Llama al modelo y devuelve (texto, metricas).

    metricas: {"elapsed_ms", "prompt_tokens", "output_tokens", "total_tokens"}.
    Con json_mode=True el texto debe ser un JSON válido.

    TODO (B, D2): sustituir el stub por la llamada real a Gemini (google-genai),
    con la clave cargada desde .env y midiendo latencia y tokens.
    """
    metricas = {
        "elapsed_ms": 0,
        "prompt_tokens": None,
        "output_tokens": None,
        "total_tokens": None,
    }
    if json_mode:
        return "{}", metricas
    return f"[stub {model}] Respuesta de prueba a un prompt de {len(prompt)} caracteres.", metricas
