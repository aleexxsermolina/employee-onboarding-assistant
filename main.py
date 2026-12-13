"""Punto de entrada: demos numeradas del Team Challenge (dueño: B).

Con el esqueleto del día 1 todas las demos se ejecutan sin API (stubs).
"""

import json
import sys

from benchmark import ejecutar_benchmark
from context import buscar_empleado, cargar_docs, cargar_faq
from logic import generar_checklist, procesar_turno
from seguridad import demo_robustez
from state import inicializar_estado


def titulo(texto: str) -> None:
    print("\n" + "=" * 60)
    print(texto)
    print("=" * 60)


def imprimir_resultado(r: dict) -> None:
    print(f"[{r['status'].upper()}] {r['mensaje']}")
    data = r.get("data", {})
    if r["status"] == "error":
        for e in data.get("errores", []):
            print("  -", e)
    elif "checklist" in data:
        print(json.dumps(data["checklist"], ensure_ascii=False, indent=2))
    else:
        print(data.get("respuesta", ""))
        if data.get("derivar_a"):
            print(f"  derivar_a={data['derivar_a']}")
        print(f"  docs_usados={data.get('docs_usados')}")
    imprimir_metricas(data.get("metricas"))


def imprimir_metricas(metricas: dict | None) -> None:
    """Latencia y tokens de la llamada al modelo (nada si no hubo llamada)."""
    if not metricas:
        return
    print(
        f"  metricas: {metricas.get('elapsed_ms')} ms | tokens "
        f"prompt={metricas.get('prompt_tokens')} salida={metricas.get('output_tokens')} "
        f"total={metricas.get('total_tokens')}"
    )


def main() -> None:
    titulo("0) Verificación de estructura (sin API)")
    print(f"  Docs: {len(cargar_docs())} | FAQ: {len(cargar_faq())}")

    titulo("1) Chat — dev junior (Laura, día 1)")
    state = inicializar_estado(buscar_empleado("emp_01"), dia_onboarding=1)
    imprimir_resultado(procesar_turno(state, "¿A qué canales de Slack tengo que unirme hoy?"))

    titulo("2) Checklist JSON — Laura (emp_01), día 1")
    imprimir_resultado(generar_checklist(buscar_empleado("emp_01"), dia=1))

    titulo("3) Mismo mensaje — comercial vs remoto UE")
    for emp_id in ("emp_02", "emp_03"):
        state = inicializar_estado(buscar_empleado(emp_id), dia_onboarding=2)
        imprimir_resultado(procesar_turno(state, "¿Puedo trabajar un mes desde otro país?"))

    titulo("4) Vulnerable vs seguro")
    demo_robustez()

    if "--benchmark" in sys.argv:
        titulo("5) Benchmark")
        filas = ejecutar_benchmark()
        print(f"  Filas: {len(filas)}")


if __name__ == "__main__":
    main()
