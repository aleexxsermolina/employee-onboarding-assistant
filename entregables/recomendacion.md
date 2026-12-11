# Recomendación — Employee Onboarding Assistant

## Caso de uso

TODO: describe en 2–3 frases qué hace vuestro asistente para empleados nuevos de Bridge SA y qué **no** hace.

## ¿Por qué un LLM de texto y no otra familia de modelo?

TODO: justificad en 2–3 frases por qué el problema pide un LLM generativo de texto (entrada y salida en lenguaje natural o JSON, documentación cambiante, sin datos etiquetados) y no un clasificador, un modelo de embeddings solo o un modelo de imagen/voz. Indicad si alguna parte se resuelve **sin modelo** (p. ej. las reglas de rechazo).

## Modelo recomendado para producción

TODO: nombre del modelo Gemini para **chat en tiempo real**.

## Modelo alternativo (opcional)

TODO: si usáis otro modelo para generar checklists en batch, indicad cuál y por qué.

## Trade-off principal

TODO: qué ganáis y qué perdéis (latencia, calidad, fidelidad a docs, coste en tokens).

## ¿Qué pasaría si duplicáramos el tráfico?

TODO: reflexión cualitativa (tokens × volumen, sin calcular precio exacto).

## Riesgo o condición

TODO: en qué caso **no** usaríais ese modelo o qué validaríais antes de desplegar.

## Bonus (opcional) · Resumen del historial

TODO: si la conversación supera los 4 turnos, ¿resumiríais los turnos antiguos con el propio LLM en lugar de descartarlos? Explicad qué ganáis (contexto largo con pocos tokens) y qué arriesgáis (coste de una llamada extra, pérdida de detalle, datos sensibles en el resumen). Si lo implementáis, enseñad un ejemplo.
