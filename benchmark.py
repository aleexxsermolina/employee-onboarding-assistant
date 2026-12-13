"""Benchmark: cada caso × cada modelo (dueño: D)."""

import json
import time
from dataclasses import asdict
from datetime import datetime, timezone

from config import DATA_DIR, MODELS, TEMPERATURE
from gemini_client import llamar_llm
from report import FilaBenchmark, _stamp, generar_reporte_md, guardar_csv

PREGUNTAS_PATH = DATA_DIR / "preguntas_benchmark.json"
PAUSA_FLASH_SEGUNDOS = 13


def cargar_preguntas() -> list[dict]:
    with PREGUNTAS_PATH.open(encoding="utf-8") as f:
        return json.load(f)


def ejecutar_benchmark() -> list[dict]:
    """Ejecuta data/preguntas_benchmark.json con cada modelo de MODELS.

    Devuelve una fila por caso y modelo (latencia, tokens, respuesta, error)
    y guarda el CSV y el informe Markdown en output/.
    """
    preguntas = cargar_preguntas()
    filas: list[FilaBenchmark] = []
    total_llamadas = len(preguntas) * len(MODELS)
    llamada_actual = 0

    for p in preguntas:
        pid = p["id"]
        prompt = p["prompt"]
        for modelo in MODELS:
            llamada_actual += 1
            ts = datetime.now(timezone.utc).isoformat()
            try:
                texto, m = llamar_llm(prompt, model=modelo, temperature=TEMPERATURE)
                elapsed_ms = int(m.get("elapsed_ms") or 0)
                filas.append(
                    FilaBenchmark(
                        timestamp=ts,
                        pregunta_id=pid,
                        modelo=modelo,
                        elapsed_ms=elapsed_ms,
                        prompt_tokens=m.get("prompt_tokens"),
                        output_tokens=m.get("output_tokens"),
                        total_tokens=m.get("total_tokens"),
                        respuesta=texto,
                    )
                )
                print(f"  OK  {pid} × {modelo} ({elapsed_ms} ms)")

                # Evita error 429 (~5 RPM) en gemini-3.6-flash cuando se usa la API real
                if (
                    modelo == "gemini-3.6-flash"
                    and not texto.startswith("[stub ")
                    and llamada_actual < total_llamadas
                ):
                    time.sleep(PAUSA_FLASH_SEGUNDOS)

            except Exception as exc:  # noqa: BLE001
                filas.append(
                    FilaBenchmark(
                        timestamp=ts,
                        pregunta_id=pid,
                        modelo=modelo,
                        elapsed_ms=0,
                        prompt_tokens=None,
                        output_tokens=None,
                        total_tokens=None,
                        respuesta="",
                        error=str(exc),
                    )
                )
                print(f"  ERR {pid} × {modelo}: {exc}")

    stamp = _stamp()
    csv_path = guardar_csv(filas, stamp=stamp)
    md_path = generar_reporte_md(filas, csv_path, stamp=stamp)
    print(f"\n  CSV generado:     {csv_path}")
    print(f"  Informe generado: {md_path}")

    return [asdict(f) for f in filas]