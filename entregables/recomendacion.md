# Recomendación — Employee Onboarding Assistant

## Caso de uso

El asistente ayuda a los empleados nuevos de Bridge SA a resolver dudas
sobre herramientas, cultura y políticas internas. Adapta las respuestas
al departamento, perfil y día de incorporación, y contempla la generación
de checklists diarios en formato JSON.

No proporciona información salarial ni datos confidenciales, no atiende
consultas externas y deriva las preguntas sin información suficiente.

## ¿Por qué un LLM de texto?

Un LLM generativo permite interpretar preguntas en lenguaje natural,
adaptar las respuestas al perfil del empleado y generar salidas
estructuradas en JSON.

La selección de contexto, el control del historial y las validaciones
de seguridad se resuelven mediante lógica tradicional, sin necesidad
de llamar al modelo.

## Modelo recomendado

Recomendamos **gemini-3.5-flash-lite** para el chat en tiempo real.

El benchmark se ha realizado sobre el pipeline real del asistente,
con 10 casos, 2 modelos y una temperatura de 0.2.

| Métrica | Gemini 3.6 Flash | Gemini 3.5 Flash Lite |
|---|---:|---:|
| Generaciones satisfactorias | 9 | 9 |
| Rechazos sin llamada | 1 | 1 |
| Errores de API | 0 | 0 |
| Latencia media | 88.769,2 ms | 4.404,7 ms |
| Latencia mediana | 45.718 ms | 4.842 ms |
| Tokens de entrada medios | 692,8 | 692,8 |
| Tokens de salida medios | 177,1 | 169,1 |
| Tokens totales medios | 2.110,7 | 861,9 |

Flash Lite resulta aproximadamente 20,2 veces más rápido en
latencia media durante esta prueba y consume un 59,2 % menos de
tokens totales.

Los rechazos sin llamada se excluyen del cálculo de las medias.

## Modelo alternativo

Gemini 3.6 Flash puede considerarse para consultas complejas o ambiguas
en las que se priorice la calidad sobre la velocidad.

No se ha realizado un benchmark específico de generación de checklists
con ambos modelos, por lo que no podemos establecer una recomendación
concluyente para esa funcionalidad.

## Trade-off principal

Flash Lite ofrece una experiencia más ágil y un menor consumo de tokens.
Flash ha mostrado ventajas al interpretar algunas consultas ambiguas,
pero con tiempos de respuesta considerablemente superiores.

## ¿Qué pasaría si duplicáramos el tráfico?

Manteniendo el mismo patrón de consultas, aproximadamente se duplicaría
el consumo de tokens y la cantidad de peticiones.

Los límites de la API podrían provocar errores de cuota o mayores tiempos
de espera. El bloqueo previo de consultas no permitidas y la selección
acotada de contexto permiten reducir llamadas y consumo innecesario.

## Riesgos y limitaciones

- Solo se ha realizado una ejecución por caso y modelo.
- La latencia media de Flash está afectada por una respuesta de 336,65 s.
- Algunos casos recuperan documentación poco relevante.
- Se han detectado citas incorrectas en alguna respuesta.
- La petición de claves bancarias se deriva, pero no se bloquea
  antes de llamar al modelo.

Antes de un despliegue real sería necesario ampliar las pruebas,
mejorar los controles de seguridad y repetir las mediciones.

## Bonus: resumen del historial

Resumir turnos antiguos permitiría conservar el contexto de conversaciones
largas. Sin embargo, requeriría llamadas adicionales y podría perder
información importante.

Actualmente se limita el contexto conversacional a cuatro turnos.
No se implementa resumen automático.

## Evidencias

- [CSV del benchmark](../output/benchmark_20261217_214719.csv)
- [Informe de resultados](../output/report_20261217_214719.md)
- [Matriz de decisión](matriz_decision.md)