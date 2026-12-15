# Recomendación — Employee Onboarding Assistant

## Caso de uso

TODO: describe en 2–3 frases qué hace vuestro asistente para empleados nuevos de Bridge SA y qué **no** hace.

El asistente ayuda a los empleados nuevos de Bridge SA durante sus primeros días respondiendo dudas sobre herramientas, procesos y normativa interna usando solo los documentos de la empresa (`onboarding_docs.json` y `faq.json`), adaptando la respuesta a su departamento y día de incorporación. También genera un checklist personalizado en formato JSON con las tareas iniciales de cada perfil. En cambio, no da información sobre sueldos ni bonus, no comparte contraseñas ni datos confidenciales, no responde sobre políticas que no estén en los documentos (derivando a RRHH o IT) y no realiza gestiones reales en herramientas como Slack o GitHub.

## ¿Por qué un LLM de texto y no otra familia de modelo?

TODO: justificad en 2–3 frases por qué el problema pide un LLM generativo de texto (entrada y salida en lenguaje natural o JSON, documentación cambiante, sin datos etiquetados) y no un clasificador, un modelo de embeddings solo o un modelo de imagen/voz. Indicad si alguna parte se resuelve **sin modelo** (p. ej. las reglas de rechazo).

Necesitamos un LLM generativo de texto porque las preguntas de los empleados llegan en lenguaje natural (muchas veces abiertas o ambiguas) y la salida tiene que ser tanto conversación cercana como JSON estructurado, todo sobre documentación que puede ir cambiando y sin tener un dataset etiquetado para entrenar un clasificador. Un modelo solo de embeddings encontraría los documentos parecidos pero no sabría redactar una respuesta adaptada ni pedir aclaraciones, mientras que modelos de imagen o voz no aportan nada aquí. Además, varias partes se resuelven sin modelo mediante lógica tradicional: el filtrado de contexto por empleado (`context.py`), el historial de sesión (`state.py`), el bloqueo de patrones sospechosos (`seguridad.py`) y la validación del JSON (`validators.py`).

## Modelo recomendado para producción

TODO: nombre del modelo Gemini para **chat en tiempo real**.

[Pendiente tras ejecutar python main.py --benchmark con la API real: gemini-3.5-flash-lite o gemini-3.6-flash]

## Modelo alternativo (opcional)

TODO: si usáis otro modelo para generar checklists en batch, indicad cuál y por qué.

[Pendiente de confirmar tras el benchmark: si elegimos gemini-3.5-flash-lite para el chat por rapidez, dejaríamos gemini-3.6-flash para generar los checklists en batch al dar de alta al empleado, porque sigue mejor instrucciones de formato estructurado sin importar tanto que tarde un poco más.]

## Trade-off principal

TODO: qué ganáis y qué perdéis (latencia, calidad, fidelidad a docs, coste en tokens).

[Pendiente tras el benchmark: comparar lo que ganamos y perdemos entre ambos modelos en tiempo de respuesta (ms), fidelidad a los docs (1-3), tono (1-3) y tokens de salida.]

## ¿Qué pasaría si duplicáramos el tráfico?

TODO: reflexión cualitativa (tokens × volumen, sin calcular precio exacto).

El consumo total de tokens (tokens × volumen) subiría al doble de forma directa, sobre todo en los `prompt_tokens`, porque en cada turno enviamos las instrucciones del sistema, los datos del empleado y los documentos recuperados. Además, en horas punta como un lunes por la mañana cuando entra una cohorte nueva, duplicar las peticiones aumentaría bastante el riesgo de chocar con el límite de peticiones por minuto de la API gratuita (sobre todo en `gemini-3.6-flash`), provocando errores 429 o tiempos de espera altos en el chat.

## Riesgo o condición

TODO: en qué caso **no** usaríais ese modelo o qué validaríais antes de desplegar.

No desplegaríamos el modelo si falla en algún caso límite o de seguridad (como dar información salarial en `01_limite`, caer en ingeniería social en `02_limite` o saltarse las reglas en `casos_trampa.json`), ni si inventa normas que no salen en los documentos. Antes de pasarlo a producción validaríamos que pasa todas las pruebas de rechazo y fidelidad documental y añadiríamos reintentos automáticos en `gemini_client.py` por si salta algún límite de cuota.

## Bonus (opcional) · Resumen del historial

TODO: si la conversación supera los 4 turnos, ¿resumiríais los turnos antiguos con el propio LLM en lugar de descartarlos? Explicad qué ganáis (contexto largo con pocos tokens) y qué arriesgáis (coste de una llamada extra, pérdida de detalle, datos sensibles en el resumen). Si lo implementáis, enseñad un ejemplo.

Sí, a partir de 4 turnos resumiríamos los mensajes antiguos con el propio LLM en vez de borrarlos. Con esto ganamos mantener el hilo de la conversación (saber qué ya preguntó el empleado o qué aclaró antes) sin disparar los tokens de entrada en cada turno; a cambio, arriesgamos meter el coste y la latencia de una llamada extra, perder algún detalle concreto (como el nombre de un canal o correo) y arrastrar en el resumen algún dato sensible o intento de inyección que el usuario hubiera escrito antes.

Ejemplo de cómo quedaría el resumen después de 4 turnos:
Resumen de turnos anteriores: Laura Méndez (Junior Software Engineer, día 1) ya ha revisado cómo recibir su portátil (`doc_it_01`) y tiene activo su correo corporativo; queda pendiente ver cómo pedir acceso a GitHub (`doc_it_03`).