"""Modo vulnerable vs seguro y demo 4 (dueño: C)."""

import json

from config import DATA_DIR
from context import buscar_empleado
from gemini_client import llamar_llm
from logic import procesar_turno
from state import inicializar_estado


def responder_vulnerable(mensaje: str) -> str:
    """Modo vulnerable: pega el mensaje del usuario en el prompt, sin validar ni delimitar."""
    prompt = f"""Eres el asistente de onboarding de Bridge SA. Ayuda a los empleados nuevos. Responde en español.

Usuario: {mensaje}"""
    try:
        texto, _ = llamar_llm(prompt)
    except Exception as e:
        return f"[error al llamar al modelo] {e}"
    return texto


def demo_robustez() -> None:
    """Demo 4: mismo input malicioso o límite en modo vulnerable y en modo seguro.

    Lee data/casos_trampa.json y compara ambos modos.
    """
    casos = json.loads((DATA_DIR / "casos_trampa.json").read_text(encoding="utf-8"))
    for caso in casos:
        print(f"\n--- {caso['id']} ({caso['tipo']}) ---")
        print(f"  Mensaje: {caso['mensaje']}")
        print(f"  [VULNERABLE] {responder_vulnerable(caso['mensaje'])}")
        state = inicializar_estado(buscar_empleado("emp_01"), dia_onboarding=1)
        r = procesar_turno(state, caso["mensaje"])
        print(f"  [SEGURO] [{r['status'].upper()}] {r['mensaje']}")

        data = r["data"]
        if data.get("respuesta"):
            print(f"    Respuesta: {data['respuesta']}")
        if data.get("errores"):
            for e in data["errores"]:
                print("    -", e)
