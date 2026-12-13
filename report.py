"""Exportación de resultados del benchmark a CSV e informe Markdown (dueño: D)."""

import csv
from collections import defaultdict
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
    elapsed_ms: int
    prompt_tokens: int | None
    output_tokens: int | None
    total_tokens: int | None
    respuesta: str
    error: str | None = None


def _stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")


def guardar_csv(filas: list[FilaBenchmark], stamp: str | None = None) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / f"benchmark_{stamp or _stamp()}.csv"
    if not filas:
        path.write_text("", encoding="utf-8")
        return path

    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(asdict(filas[0]).keys()))
        writer.writeheader()
        for fila in filas:
            writer.writerow(asdict(fila))
    return path


def _medias_por_modelo(filas: list[FilaBenchmark]) -> dict[str, dict[str, float]]:
    ok = [f for f in filas if not f.error]
    lat: dict[str, list[int]] = defaultdict(list)
    out_tok: dict[str, list[int]] = defaultdict(list)

    for f in ok:
        lat[f.modelo].append(f.elapsed_ms)
        if f.output_tokens is not None:
            out_tok[f.modelo].append(f.output_tokens)

    resumen: dict[str, dict[str, float]] = {}
    for modelo in MODELS:
        resumen[modelo] = {
            "runs_ok": float(len(lat.get(modelo, []))),
            "elapsed_ms_media": mean(lat[modelo]) if lat.get(modelo) else 0.0,
            "output_tokens_media": mean(out_tok[modelo]) if out_tok.get(modelo) else 0.0,
        }
    return resumen


def generar_reporte_md(
    filas: list[FilaBenchmark],
    csv_path: Path,
    stamp: str | None = None,
) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / f"report_{stamp or _stamp()}.md"
    medias = _medias_por_modelo(filas)
    errores = [f for f in filas if f.error]

    lineas = [
        "# Informe de benchmark — Employee Onboarding Assistant (Bridge SA)",
        "",
        f"- Generado: {datetime.now(timezone.utc).isoformat()}",
        f"- Temperatura: {TEMPERATURE}",
        f"- Modelos: {', '.join(MODELS)}",
        f"- CSV: `{csv_path.name}`",
        "",
        "## Latencia media y tokens por modelo",
        "",
        "| Modelo | Runs OK | Latencia media (ms) | Out tokens media |",
        "|--------|---------|---------------------|------------------|",
    ]

    for modelo in MODELS:
        m = medias[modelo]
        lineas.append(
            f"| {modelo} | {int(m['runs_ok'])} | {m['elapsed_ms_media']:.0f} | "
            f"{m['output_tokens_media']:.1f} |"
        )

    lineas.extend(["", "## Errores", ""])
    if errores:
        for e in errores:
            lineas.append(f"- `{e.pregunta_id}` × `{e.modelo}`: {e.error}")
    else:
        lineas.append("Ninguno.")

    lineas.extend(
        [
            "",
            "## Siguiente paso",
            "",
            "- Completa `entregables/matriz_decision.md` puntuando Fidelidad (1–3) y Tono (1–3) por caso.",
            "- Redacta la decisión final en `entregables/recomendacion.md`.",
            "",
        ]
    )

    path.write_text("\n".join(lineas), encoding="utf-8")
    return path