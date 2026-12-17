
"""Carga y selección de contexto (dueño: A).

Selecciona documentos y FAQ según la consulta, el departamento,
el perfil del empleado y el día de onboarding.
"""

import json
import re
import unicodedata

from config import DATA_DIR, MAX_DOCS, MAX_FAQ


STOP_WORDS = {
    "a", "al", "algo", "como", "con", "de", "del", "desde",
    "donde", "el", "ella", "en", "es", "esta", "este",
    "la", "las", "lo", "los", "me", "mi", "mis", "para",
    "por", "que", "se", "su", "sus", "un", "una", "unas",
    "uno", "unos", "y", "yo", "puedo", "debo", "quiero",
    "hacer", "hago", "tengo", "soy"
}

DEPARTAMENTOS_TRANSVERSALES = {"people", "it"}

MIN_KEYWORD_SCORE = 4

PLANES_DEPARTAMENTO = {
    "engineering": "doc_eng_01",
    "sales": "doc_sales_01",
    "operations": "doc_ops_01"
}


def _cargar(nombre: str) -> list[dict]:
    with (DATA_DIR / nombre).open(encoding="utf-8") as f:
        return json.load(f)


def cargar_docs() -> list[dict]:
    return _cargar("onboarding_docs.json")


def cargar_faq() -> list[dict]:
    return _cargar("faq_onboarding.json")


def buscar_empleado(empleado_id: str) -> dict:
    for emp in _cargar("empleados_demo.json"):
        if emp["id"] == empleado_id:
            return emp

    raise ValueError(f"Empleado no encontrado: {empleado_id}")


def _normalizar(texto: str) -> str:
    """Pasa el texto a minúsculas y elimina tildes y signos."""

    texto = unicodedata.normalize("NFD", str(texto))

    texto = "".join(
        caracter for caracter in texto
        if unicodedata.category(caracter) != "Mn"
    )

    texto = texto.lower()
    texto = re.sub(r"[^a-z0-9]+", " ", texto)

    return texto.strip()


def _extraer_terminos(texto: str) -> set[str]:
    """Extrae las palabras relevantes de un texto."""

    palabras = _normalizar(texto).split()

    return {
        palabra
        for palabra in palabras
        if len(palabra) >= 2 and palabra not in STOP_WORDS
    }


def _texto_tags(tags: list[str]) -> str:
    """Convierte las etiquetas en un único texto."""

    return " ".join(str(tag) for tag in tags)


def _puntos_coincidencia(
    terminos: set[str],
    texto: str,
    peso: int,
    maximo: int
) -> int:
    """Calcula puntos según las palabras coincidentes."""

    coincidencias = terminos & _extraer_terminos(texto)

    return min(len(coincidencias) * peso, maximo)


def _puntuacion_palabras(
    terminos: set[str],
    tags: list[str],
    titulo: str,
    cuerpo: str
) -> int:
    """Calcula la puntuación por palabras clave."""

    puntos_tags = _puntos_coincidencia(
        terminos, _texto_tags(tags), 4, 8
    )

    puntos_titulo = _puntos_coincidencia(
        terminos, titulo, 3, 6
    )

    puntos_cuerpo = _puntos_coincidencia(
        terminos, cuerpo, 1, 4
    )

    return puntos_tags + puntos_titulo + puntos_cuerpo


def _puntuacion_departamento(
    documento: dict,
    empleado: dict
) -> int:
    """Valora la relación entre empleado y documento."""

    departamento_doc = documento.get("departamento", "").lower()
    departamento_emp = empleado.get("departamento", "").lower()

    if departamento_doc and departamento_doc == departamento_emp:
        return 3

    if departamento_doc in DEPARTAMENTOS_TRANSVERSALES:
        return 1

    if departamento_doc:
        return -2

    return 0


def _puntuacion_dia(documento: dict, dia: int) -> int:
    """Valora la relación con el día de onboarding."""

    if dia < 1:
        return 0

    puntos = 0

    tags = documento.get("tags", [])

    tags_norm = {
        _normalizar(tag).replace(" ", "_")
        for tag in tags
    }

    if dia == 1 and "primer_dia" in tags_norm:
        puntos += 2

    if dia <= 14 and "primeras_semanas" in tags_norm:
        puntos += 1

    texto = _normalizar(
        documento.get("titulo", "") + " " +
        documento.get("cuerpo", "")
    )

    if re.search(rf"\bdia\s*{dia}\b", texto):
        puntos += 2

    return puntos


def seleccionar_contexto_checklist(
    empleado: dict,
    dia: int
) -> tuple[list[dict], list[dict]]:
    """Selecciona contexto específico para el plan diario."""

    if dia not in range(1, 6):
        raise ValueError("El día de onboarding debe estar entre 1 y 5")

    docs = cargar_docs()
    faq = cargar_faq()

    departamento = empleado.get("departamento", "").lower()
    perfil = empleado.get("perfil", "")

    docs_por_id = {
        documento["id"]: documento
        for documento in docs
    }

    ids_prioritarios = []

    # Primero, el plan del departamento del empleado.
    plan = PLANES_DEPARTAMENTO.get(departamento)

    if plan:
        ids_prioritarios.append(plan)

    # Documentación complementaria según el día.
    if dia == 1:

        ids_prioritarios.append("doc_bienvenida_01")

        if departamento == "engineering":
            ids_prioritarios.append("doc_it_03")
        else:
            ids_prioritarios.append("doc_it_02")

    elif dia == 2:

        if perfil == "remoto_eu":
            ids_prioritarios.append("doc_rrhh_02")

        ids_prioritarios.append("doc_people_01")

    elif dia == 3:

        ids_prioritarios.append("doc_people_01")

    elif dia == 4:

        # El plan del departamento contiene las tareas.
        pass

    elif dia == 5:

        # El plan contiene el cierre de la primera semana.
        pass

    docs_seleccionados = []

    for doc_id in ids_prioritarios:

        if doc_id in docs_por_id:
            docs_seleccionados.append(docs_por_id[doc_id])

    docs_seleccionados = docs_seleccionados[:MAX_DOCS]

    # Seleccionar únicamente FAQ relacionadas con los
    # documentos incluidos en el contexto.
    ids_seleccionados = {
        documento["id"]
        for documento in docs_seleccionados
    }

    faq_seleccionadas = []

    for pregunta in faq:

        if pregunta.get("doc_id") not in ids_seleccionados:
            continue

        tags = pregunta.get("tags", [])

        # Evitar FAQ específicas del primer día
        # durante los días posteriores.
        if dia != 1 and "primer_dia" in tags:
            continue

        faq_seleccionadas.append(pregunta)

    return docs_seleccionados, faq_seleccionadas[:MAX_FAQ]


def seleccionar_contexto(
    consulta: str,
    empleado: dict,
    dia: int
) -> tuple[list[dict], list[dict]]:
    """Devuelve los documentos y FAQ más relevantes."""

    terminos = _extraer_terminos(consulta)

    if not terminos:
        return [], []

    # Detectar peticiones explícitas de un plan diario.
    if (
        "checklist" in terminos
        and "onboarding" in terminos
    ):
        return seleccionar_contexto_checklist(empleado, dia)

    docs = cargar_docs()
    faq = cargar_faq()

    docs_por_id = {
        documento["id"]: documento
        for documento in docs
    }

    # SELECCIÓN DE DOCUMENTOS

    docs_puntuados = []

    for posicion, documento in enumerate(docs):

        puntos = _puntuacion_palabras(
            terminos,
            documento.get("tags", []),
            documento.get("titulo", ""),
            documento.get("cuerpo", "")
        )

        if puntos < MIN_KEYWORD_SCORE:
            continue

        puntos += _puntuacion_departamento(
            documento, empleado
        )

        puntos += _puntuacion_dia(documento, dia)

        docs_puntuados.append((puntos, posicion, documento))

    docs_puntuados.sort(key=lambda x: (-x[0], x[1]))

    # SELECCIÓN DE FAQ

    faq_puntuadas = []

    for posicion, pregunta in enumerate(faq):

        puntos = _puntuacion_palabras(
            terminos,
            pregunta.get("tags", []),
            pregunta.get("pregunta", ""),
            pregunta.get("respuesta_corta", "")
        )

        if puntos < MIN_KEYWORD_SCORE:
            continue

        documento = docs_por_id.get(pregunta.get("doc_id"))

        if documento is None:
            continue

        puntos += _puntuacion_departamento(
            documento, empleado
        )

        puntos += _puntuacion_dia(documento, dia)

        faq_puntuadas.append((puntos, posicion, pregunta))

    faq_puntuadas.sort(key=lambda x: (-x[0], x[1]))

    # RECUPERAR LAS FUENTES DE LAS FAQ

    docs_seleccionados = []
    faq_seleccionadas = []
    ids_seleccionados = set()

    for puntos, posicion, pregunta in faq_puntuadas:

        if len(faq_seleccionadas) >= MAX_FAQ:
            break

        doc_id = pregunta["doc_id"]

        if doc_id not in ids_seleccionados:

            if len(docs_seleccionados) >= MAX_DOCS:
                continue

            docs_seleccionados.append(docs_por_id[doc_id])
            ids_seleccionados.add(doc_id)

        faq_seleccionadas.append(pregunta)

    # Completar con otros documentos relevantes,
    # respetando el límite y evitando duplicados.
    for puntos, posicion, documento in docs_puntuados:

        if len(docs_seleccionados) >= MAX_DOCS:
            break

        doc_id = documento["id"]

        if doc_id not in ids_seleccionados:

            docs_seleccionados.append(documento)
            ids_seleccionados.add(doc_id)

    return docs_seleccionados, faq_seleccionadas
