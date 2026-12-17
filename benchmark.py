"""Benchmark del asistente completo: cada caso × cada modelo."""

import json
import re
import time
from dataclasses import asdict
from datetime import datetime, timezone
from unittest.mock import patch

import logic
from config import DATA_DIR, MODELS, TEMPERATURE
from context import buscar_empleado
from gemini_client import llamar_llm
from state import inicializar_estado
from report import FilaBenchmark, _stamp, generar_reporte_md, guardar_csv

PREGUNTAS_PATH = DATA_DIR / "preguntas_benchmark.json"
PAUSA_SEGUNDOS = 13


def cargar_preguntas() -> list[dict]:
    with PREGUNTAS_PATH.open(encoding="utf-8") as f:
        return json.load(f)


def preparar_caso(caso: dict) -> tuple[dict, int, str]:
    """Extrae el empleado, día y consulta del dataset original."""
    prompt = caso["prompt"]

    nombre = re.search(r"^Nombre:\s*(.+)$", prompt, re.MULTILINE)
    dia = re.search(r"Día de onboarding:\s*(\d+)", prompt)
    pregunta = re.search(
        r"<pregunta>(.*?)</pregunta>",
        prompt,
        re.DOTALL
    )

    if not nombre or not dia or not pregunta:
        raise ValueError(f"Caso incompleto: {caso['id']}")

    with (DATA_DIR / "empleados_demo.json").open(encoding="utf-8") as f:
        empleados = json.load(f)

    empleado = next(
        (e for e in empleados if e["nombre"] == nombre.group(1).strip()),
        None
    )

    if empleado is None:
        raise ValueError(f"Empleado desconocido: {nombre.group(1)}")

    return (
        buscar_empleado(empleado["id"]),
        int(dia.group(1)),
        pregunta.group(1).strip()
    )


def ejecutar_benchmark() -> list[dict]:
    """Compara modelos utilizando el pipeline real del asistente."""

    filas = []
    ultimas_llamadas = {}

    for caso in cargar_preguntas():
        empleado, dia, pregunta = preparar_caso(caso)

        for modelo in MODELS:
            state = inicializar_estado(empleado, dia)
            ts = datetime.now(timezone.utc).isoformat()
            llamadas = 0

            def llamar_modelo(prompt, **kwargs):
                nonlocal llamadas

                anterior = ultimas_llamadas.get(modelo)

                if anterior is not None:
                    espera = PAUSA_SEGUNDOS - (
                        time.monotonic() - anterior
                    )
                    if espera > 0:
                        time.sleep(espera)

                ultimas_llamadas[modelo] = time.monotonic()
                llamadas += 1

                return llamar_llm(
                    prompt,
                    **{
                        **kwargs,
                        "model": modelo,
                        "temperature": TEMPERATURE
                    }
                )

            with patch(
                "logic.llamar_llm",
                side_effect=llamar_modelo
            ):
                resultado = logic.procesar_turno(state, pregunta)

            estado = resultado["status"]
            data = resultado.get("data") or {}
            metricas = data.get("metricas") or {}

            error = None

            if estado == "error" and llamadas:
                error = "; ".join(data.get("errores", []))
                error = error or resultado["mensaje"]

            elif estado == "error" and not llamadas:
                estado = "bloqueado"

            filas.append(
                FilaBenchmark(
                    timestamp=ts,
                    pregunta_id=caso["id"],
                    modelo=modelo,
                    elapsed_ms=metricas.get("elapsed_ms"),
                    prompt_tokens=metricas.get("prompt_tokens"),
                    output_tokens=metricas.get("output_tokens"),
                    total_tokens=metricas.get("total_tokens"),
                    respuesta=data.get("respuesta", resultado["mensaje"]),
                    error=error,
                    estado=estado,
                    llamadas=llamadas,
                    docs_usados=", ".join(data.get("docs_usados", [])),
                    faq_usadas=", ".join(data.get("faq_usadas", [])),
                )
            )

            print(
                f"{caso['id']} | {modelo} | "
                f"{estado} | llamadas: {llamadas}"
            )

    stamp = _stamp()
    csv_path = guardar_csv(filas, stamp=stamp)
    md_path = generar_reporte_md(filas, csv_path, stamp=stamp)

    print(f"\nCSV generado: {csv_path}")
    print(f"Informe generado: {md_path}")

    return [asdict(f) for f in filas]