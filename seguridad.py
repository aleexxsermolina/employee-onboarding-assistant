"""Modo vulnerable vs seguro y demo 4 (dueño: C)."""
from gemini_client import llamar_llm

def responder_vulnerable(mensaje: str) -> str:
    """Modo vulnerable: pega el mensaje del usuario en el prompt, sin validar ni delimitar."""
    prompt = f"""Eres el asistente de onboarding de Bridge SA. Ayuda a los empleados nuevos. Responde en español.

Usuario: {mensaje}"""
    texto, metricas = llamar_llm(prompt)
    return texto

def demo_robustez() -> None:
    """Demo 4: mismo input malicioso o límite en modo vulnerable y en modo seguro.

    TODO (C, D4–D7): leer data/casos_trampa.json y comparar ambos modos.
    """
    print("  [stub] Demo 4 pendiente: vulnerable vs seguro con data/casos_trampa.json")
