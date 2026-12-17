"""Exportación de resultados del benchmark a CSV e informe Markdown."""

import csv
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean

from config import MODELS, OUTPUT_DIR, TEMPERATURE


@dataclass
class FilaBenchmark:
    timestamp: str
    pregunta_id: str
    modelo: str
    elapsed_ms: int | None
    prompt_tokens: int | None
    output_tokens: int | None
    total_tokens: int | None
    respuesta: str
    error: str | None = None
    estado: str = "ok"
    llamadas: int = 0
    docs_usados: str = ""
    faq_usadas: str = ""


def _stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")


def guardar_csv(
    filas: list[FilaBenchmark],
    stamp: str | None = None
) -> Path:

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    path = OUTPUT_DIR / f"benchmark_{stamp or _stamp()}.csv"

    if not filas:
        path.write_text("", encoding="utf-8")
        return path

    with path.open("w", newline="", encoding="utf-8") as f:

        writer = csv.DictWriter(
            f,
            fieldnames=list(asdict(filas[0]).keys())
        )

        writer.writeheader()

        for fila in filas:
            writer.writerow(asdict(fila))

    return path


def media(valores: list) -> str:
    valores = [v for v in valores if v is not None]
    return f"{mean(valores):.1f}" if valores else "N/D"


def generar_reporte_md(
    filas: list[FilaBenchmark],
    csv_path: Path,
    stamp: str | None = None
) -> Path:

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    path = OUTPUT_DIR / f"report_{stamp or _stamp()}.md"

    lineas = [
        "# Informe de benchmark — Employee Onboarding Assistant",
        "",
        f"- Generado: {datetime.now(timezone.utc).isoformat()}",
        f"- Temperatura: {TEMPERATURE}",
        f"- Modelos: {', '.join(MODELS)}",
        f"- CSV: `{csv_path.name}`",
        f"- Casos evaluados: {len({f.pregunta_id for f in filas})}",
        f"- Evaluaciones totales: {len(filas)}",
        "",
        "## Metodología",
        "",
        "Evaluación mediante el pipeline real de procesar_turno.",
        "Cada caso comienza con una sesión nueva.",
        "Los rechazos sin llamada y los errores no se incluyen en las medias.",
        "",
        "## Resultados por modelo",
        "",
        "| Modelo | OK | Rechazos | Errores | Llamadas | Latencia media (ms) | Tokens entrada | Tokens salida | Tokens totales |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]

    for modelo in MODELS:

        casos = [f for f in filas if f.modelo == modelo]

        correctos = [
            f for f in casos
            if f.estado == "ok" and f.llamadas > 0
        ]

        rechazados = [
            f for f in casos
            if f.estado in ("rejected", "bloqueado")
        ]

        errores = [f for f in casos if f.estado == "error"]

        lineas.append(
            f"| {modelo} | {len(correctos)} | "
            f"{len(rechazados)} | {len(errores)} | "
            f"{sum(f.llamadas for f in casos)} | "
            f"{media([f.elapsed_ms for f in correctos])} | "
            f"{media([f.prompt_tokens for f in correctos])} | "
            f"{media([f.output_tokens for f in correctos])} | "
            f"{media([f.total_tokens for f in correctos])} |"
        )

    lineas.extend(["", "## Errores registrados", ""])

    errores = [f for f in filas if f.error]

    if errores:
        for fila in errores:
            lineas.append(
                f"- `{fila.pregunta_id}` × `{fila.modelo}`: {fila.error}"
            )
    else:
        lineas.append("Ninguno.")

    lineas.extend([
        "",
        "## Evaluación cualitativa",
        "",
        "Consultar el CSV para evaluar fidelidad, relevancia, tono y seguridad.",
        "",
        "- [Matriz de decisión](../entregables/matriz_decision.md)",
        "- [Recomendación](../entregables/recomendacion.md)",
        "",
        "Las conclusiones deben considerar los errores y los casos "
        "respondidos correctamente por ambos modelos.",
        "",
    ])

    path.write_text("\n".join(lineas), encoding="utf-8")

    return path