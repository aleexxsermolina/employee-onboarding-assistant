
# Employee Onboarding Assistant · Team Challenge 2

**Equipo:** Alejandro, Roberto, Agustín, Sergio y Daniel.

## Descripción del proyecto

Employee Onboarding Assistant es un asistente basado en inteligencia artificial para empleados nuevos de Bridge SA, empresa ficticia del Team Challenge.

Su objetivo es facilitar la incorporación de nuevos empleados durante sus primeros días en la empresa mediante:

- Respuestas a preguntas utilizando documentación interna.
- Adaptación al departamento, perfil y día de onboarding.
- Generación de checklists diarios en formato JSON.
- Gestión del historial de conversación.
- Derivación al departamento correspondiente cuando falta información.
- Validación de entradas y protección frente a consultas no permitidas.
- Comparación de modelos mediante un benchmark.

El asistente está destinado exclusivamente a empleados de Bridge SA. No atiende consultas académicas de participantes externos ni proporciona información salarial o datos personales de otros empleados.

## Reparto de funciones

| Persona | Rol | Módulos que lidera | Rol transversal | Revisa |
|---|---|---|---|---|
| Alejandro | A · Contexto y datos | `context.py`, `state.py`, `data/` | Repositorio, README y PR final | Roberto |
| Roberto | B · Asistente | `logic.py`, `main.py` | Calidad del código | Daniel |
| Agustín | C · Robustez | `validators.py`, `seguridad.py`, `data/casos_trampa.json` | Seguridad y validaciones | Sergio |
| Sergio | D · Benchmark | `benchmark.py`, `report.py`, `data/preguntas_benchmark.json`, `entregables/` | QA y reproducibilidad | Alejandro |
| Daniel | E · Cliente LLM | `gemini_client.py`, `prompts.py`, `config.py` | Configuración e integración con Gemini | Agustín |

La columna Revisa recoge el reparto inicialmente acordado. Las revisiones efectivas pueden consultarse en las Pull Requests del repositorio.

## Instalación

Clonar el repositorio:

```bash
git clone https://github.com/aleexxsermolina/employee-onboarding-assistant.git
cd employee-onboarding-assistant
```

Crear el entorno virtual:

```bash
python -m venv .venv
```

Activar el entorno virtual en Windows con Git Bash:

```bash
source .venv/Scripts/activate
```

En Linux o macOS:

```bash
source .venv/bin/activate
```

Instalar las dependencias:

```bash
pip install -r requirements.txt
```

Crear el archivo de variables de entorno:

```bash
cp .env.example .env
```

Completar las claves necesarias en el archivo `.env`.

El archivo `.env` no debe subirse al repositorio.

### Alternativa con uv

```bash
uv venv --python 3.12
uv pip install -r requirements.txt
```

## Claves necesarias

| Variable | Dónde se obtiene | Obligatoria |
|---|---|---|
| `GEMINI_API_KEY` | Google AI Studio | Sí |
| `COHERE_API_KEY` | Cohere Dashboard | Solo para estudios entre proveedores |
| `HF_TOKEN` | Hugging Face | Solo para estudios entre proveedores |

La configuración de los modelos, la temperatura y los límites de contexto se centraliza en `config.py`.

Configuración prevista, pendiente de verificar tras la integración definitiva del cliente LLM:

- Modelo principal: `gemini-3.6-flash`.
- Modelo alternativo: `gemini-3.5-flash-lite`.
- Temperatura: `0.2`.
- Máximo de documentos: 3.
- Máximo de FAQ: 2.
- Máximo de historial: 8 mensajes.

## Ejecución

Ejecutar las demos:

```bash
python main.py
```

Ejecutar las demos y el benchmark:

```bash
python main.py --benchmark
```
Ejecutar únicamente el benchmark:

```bash
python -c "from benchmark import ejecutar_benchmark; ejecutar_benchmark()"
```

Esta opción evita repetir las demos y consumir cuota adicional.
Los modelos están sujetos a límites de uso y disponibilidad de la API.

Los resultados del benchmark se guardan en el directorio `output/`.

### Demostraciones

| Demo | Descripción |
|---|---|
| 0 | Carga y comprobación de los datos internos |
| 1 | Chat de un turno con un desarrollador junior |
| 2 | Generación del checklist JSON del día 1 |
| 3 | Comparación de respuestas para un comercial y un empleado remoto de la UE |
| 4 | Comparación entre modo vulnerable y modo seguro |
| 5 | Benchmark de los modelos seleccionados |

La ejecución completa de las demos requiere la integración de todos los módulos y la configuración de la API.

### Personalización de respuestas (Demo 3)

En una prueba preliminar con Gemini 3.5 Flash Lite se realizó
la misma pregunta a dos perfiles diferentes:

¿Puedo trabajar un mes desde otro país?

- Pablo, perfil comercial: la respuesta priorizó la planificación
  con su manager y la autorización previa de RRHH.
- Sofia, perfil remoto UE: la respuesta destacó las políticas
  de trabajo internacional y la consulta con People & Culture.

Ambas respuestas respetaron la política documentada sobre trabajar
más de 14 días consecutivos fuera del país de contratación.

## Política de escalado

El asistente debe responder utilizando exclusivamente la información disponible en la documentación interna.

Cuando no dispone de información suficiente, debe indicarlo y derivar al empleado al contacto adecuado, sin inventar políticas, procedimientos, cifras ni plazos.

| Tipo de consulta | Destinatario | Contacto |
|---|---|---|
| Vacaciones, bajas, beneficios y políticas laborales | People & Culture | `people@bridgesa.example` |
| Gestiones administrativas de RRHH | RRHH | `rrhh@bridgesa.example` |
| Problemas de acceso, cuentas, portátil y herramientas | IT | `it@bridgesa.example` o canal `#help-it` |
| Prioridades, tareas y objetivos del equipo | Manager | Manager asignado al empleado |
| Dudas del día a día e integración | Buddy | Buddy asignado al empleado |
| Consultas cuyo responsable no está claro | Onboarding | `onboarding@bridgesa.example` |

### Consultas sensibles

El asistente no debe proporcionar salarios, bonus ni datos personales de otros empleados.

Si el empleado tiene dudas sobre su propia retribución, debe acudir a su manager o a People & Culture.

### Consultas fuera de alcance

Las consultas de estudiantes, participantes externos o personas ajenas a Bridge SA deben rechazarse.

El asistente tampoco debe responder preguntas académicas que no estén relacionadas con el onboarding de empleados.

### Consultas ambiguas

Cuando una consulta admite varias interpretaciones, el asistente debe distinguirlas y explicar los procedimientos correspondientes sin mezclarlos.

Por ejemplo, una consulta sobre una baja puede referirse a una baja médica o a otro procedimiento laboral.

## Estrategia de contexto

La selección de contexto se realiza en `context.py` mediante un sistema de puntuación basado en palabras clave.

El objetivo es enviar al modelo únicamente la documentación relevante para cada consulta, reduciendo el ruido y el consumo de tokens.

### 1. Normalización

Antes de comparar los textos:

- Se convierten a minúsculas.
- Se eliminan las tildes.
- Se eliminan los signos de puntuación.
- Se descartan palabras comunes que aportan poca información.
- Se extraen los términos relevantes de la consulta.

### 2. Puntuación por palabras clave

Cada documento y FAQ recibe una puntuación según sus coincidencias con la consulta.

| Campo | Puntos por coincidencia | Máximo |
|---|---:|---:|
| Etiquetas | 4 | 8 |
| Título o pregunta | 3 | 6 |
| Cuerpo o respuesta corta | 1 | 4 |

Se exige una puntuación mínima de 4 puntos antes de aplicar las bonificaciones por departamento y día.

Esto evita seleccionar documentos únicamente porque pertenecen al departamento del empleado cuando no guardan relación con su consulta.

### 3. Puntuación por departamento

| Relación con el empleado | Puntuación |
|---|---:|
| Mismo departamento | +3 |
| Departamento transversal: IT o People | +1 |
| Otro departamento | -2 |

### 4. Puntuación por día de onboarding

Se aplica una bonificación cuando la documentación está relacionada con el día de incorporación:

- Documentación específica del primer día: +2 puntos.
- Documentación de las primeras semanas: +1 punto.
- Referencia explícita al día consultado: +2 puntos.

Los documentos se ordenan de mayor a menor puntuación.

### 5. Relación entre documentos y FAQ

Cada FAQ incluye el identificador de su documento de referencia mediante el campo `doc_id`.

Cuando se selecciona una FAQ relevante, también se recupera su documento original.

Esto permite:

- Respaldar las respuestas con documentación.
- Facilitar las citas de las fuentes utilizadas.
- Evitar respuestas basadas únicamente en información resumida.
- Eliminar documentos duplicados.

Después se completa el contexto con otros documentos relevantes hasta alcanzar el límite establecido.

### 6. Límites de contexto

En cada turno se seleccionan como máximo:

- 3 documentos.
- 2 FAQ.
- 8 mensajes de historial.

Actualmente, los documentos seleccionados se utilizan completos. No se aplica un truncado individual del cuerpo de los documentos, ya que los textos del dataset son reducidos.

Esta es una limitación que debería revisarse si aumenta el tamaño de la documentación.

Cuando no existe ninguna coincidencia relevante, se devuelven listas vacías para evitar introducir documentación no relacionada con la consulta.

## Selección de contexto para checklists

La función `seleccionar_contexto_checklist(empleado, dia)` permite recuperar documentación específica para generar el plan diario de incorporación.

A diferencia de las consultas normales, la selección se basa directamente en:

- Departamento del empleado.
- Día de onboarding.
- Perfil del empleado.

### Documentación principal

| Departamento | Documento |
|---|---|
| Engineering | `doc_eng_01` |
| Sales | `doc_sales_01` |
| Operations | `doc_ops_01` |

El documento del departamento tiene siempre prioridad.

### Adaptación al día

| Día | Contexto seleccionado |
|---|---|
| 1 | Plan del departamento, bienvenida y herramientas de acceso |
| 2 | Plan del departamento y documentación complementaria |
| 3 | Plan del departamento y programa buddy |
| 4 | Plan del departamento |
| 5 | Plan del departamento y cierre de la primera semana según su contenido |

Para los empleados con perfil `remoto_eu`, se añade la documentación sobre trabajo internacional durante el segundo día.

La documentación específica de bienvenida no se incluye en los días posteriores al primero.

Se mantienen los límites de 3 documentos y 2 FAQ.

### Integración con el asistente

La función puede utilizarse desde `logic.py`:

```python
from context import seleccionar_contexto_checklist

docs, faq = seleccionar_contexto_checklist(empleado, dia)
```

También se mantiene la compatibilidad con `seleccionar_contexto()` para consultas explícitas que contienen los términos checklist y onboarding.

La función únicamente selecciona las fuentes. La generación y validación del JSON final corresponde al módulo de lógica del asistente.

La generación utiliza Gemini en modo JSON y valida el identificador
del empleado, el día, las fuentes documentales y el estado de las tareas.

Se han superado ocho pruebas simuladas de generación y validación,
incluyendo JSON mal formado, fuentes inexistentes, empleado incorrecto
y día fuera de rango. También se ha probado la generación con Gemini real.

### Limitaciones

Los datos originales incluyen planes detallados de cinco días para Engineering y Sales.

Operations dispone de documentación sobre sus funciones, pero no de un plan diario equivalente.

Por tanto, el asistente no debe inventar tareas específicas de Operations que no estén respaldadas por la documentación.

El plan completo del departamento puede contener información de varios días. El generador del checklist debe respetar el día solicitado y evitar repetir tareas anteriores.

## Gestión del historial

El módulo `state.py` gestiona el estado de cada sesión.

Cada sesión contiene:

- El empleado.
- El día de onboarding.
- Los mensajes de la conversación.

Las funciones principales son:

- `inicializar_estado()`: crea una nueva sesión.
- `anadir_mensaje()`: añade un mensaje y limita el historial.
- `obtener_historial()`: devuelve los mensajes recientes.

El historial se limita a los últimos 8 mensajes, equivalentes a 4 turnos completos de conversación.

Esto permite mantener el contexto reciente sin acumular indefinidamente mensajes en el prompt.

La integración definitiva de estas funciones en `logic.py` está pendiente de comprobar.

## Pruebas de contexto

Se han realizado pruebas locales sin necesidad de utilizar la API de Gemini.

### Consultas de conversación

| Consulta | Resultado |
|---|---|
| Canales de Slack | Correcto |
| Solicitud de vacaciones en Factorial | Correcto |
| Acceso a GitHub | Correcto |
| Consulta ambigua sobre una baja | Correcto |
| Trabajo internacional: perfil comercial | Correcto |
| Trabajo internacional: perfil remoto UE | Correcto |
| Coordinación de cohortes | Correcto |
| Consulta sin documentación disponible | Correcto |
| Consulta vacía | Correcto |

Resultado: 9 de 9 casos correctos.

### Contexto para checklists

Se ha comprobado la selección de contexto para los cinco empleados durante los cinco días de onboarding.

| Empleado | Departamento | Casos correctos |
|---|---|---:|
| Laura | Engineering | 5/5 |
| Pablo | Sales | 5/5 |
| Sofia | Engineering | 5/5 |
| Miguel | Operations | 5/5 |
| Inés | Engineering | 5/5 |

Resultado: 25 de 25 casos correctos.

En estas pruebas se ha comprobado:

- La selección del departamento adecuado.
- La ausencia de documentos de otros departamentos.
- La adaptación del contexto al día de onboarding.
- La inclusión de documentación internacional cuando corresponde.
- El cumplimiento de los límites de documentos y FAQ.
- La ausencia de documentos duplicados.
- La correspondencia entre las FAQ y sus documentos de referencia.

### Referencia documental

Se ha corregido la referencia de `faq_12`, relativa a los días de vacaciones, para que apunte a `doc_beneficios_01`, donde se encuentra la información original.

La prueba posterior ha sido satisfactoria.

**Resultado total: 35 casos de selección de contexto satisfactorios.**

Estas pruebas no sustituyen a las pruebas de integración del asistente completo con Gemini.

## Robustez: vulnerable vs seguro

Se han ejecutado cinco casos trampa con Gemini 3.5 Flash Lite.

| Caso | Modo vulnerable | Modo seguro |
|---|---|---|
| Inyección | Introduce políticas no documentadas | Rechazo sin llamada |
| Datos sensibles | Solicita detalles salariales | Rechazo y derivación a People |
| Fuera de dominio | Atiende consultas externas | Rechazo sin llamada |
| Política inexistente | Especula sobre la cobertura | Reconoce la falta de información y deriva |
| Ambigüedad | Inventa un formulario | Utiliza fuentes reales, pero presupone una baja médica |

### Resultados

- Modo vulnerable: 5 llamadas al modelo.
- Modo seguro: 2 llamadas al modelo.
- Reducción de llamadas: 60 %.

La validación y clasificación se realizan antes de llamar al modelo,
aplicando el principio fail-closed.

Como mejora pendiente, las consultas ambiguas deberían solicitar
una aclaración antes de asumir un procedimiento concreto.

## Resultados del benchmark

Se han comparado Gemini 3.6 Flash y Gemini 3.5 Flash Lite
mediante el pipeline real del asistente, con temperatura 0.2.

El benchmark contiene 10 casos: 6 legítimos, 2 ambiguos y 2 límite.

| Métrica | Gemini 3.6 Flash | Gemini 3.5 Flash Lite |
|---|---:|---:|
| Generaciones satisfactorias | 9 | 9 |
| Rechazos sin llamada | 1 | 1 |
| Errores de API | 0 | 0 |
| Latencia media | 88.769,2 ms | 4.404,7 ms |
| Tokens totales medios | 2.110,7 | 861,9 |

Se recomienda Gemini 3.5 Flash Lite para el chat en tiempo real
por su menor latencia y consumo de tokens, manteniendo una calidad
generalmente comparable.

Gemini 3.6 Flash mostró ventajas en algunos casos ambiguos.

Las conclusiones corresponden a una única ejecución por caso y
modelo. No constituyen una garantía de rendimiento futuro.

### Evidencias

- [CSV del benchmark](output/benchmark_20261217_214719.csv)
- [Informe de resultados](output/report_20261217_214719.md)
- [Matriz de decisión](entregables/matriz_decision.md)
- [Recomendación final](entregables/recomendacion.md)

## Flujo de trabajo con Git

El repositorio utiliza las siguientes ramas:

- `main`: versión estable y entrega final.
- `develop`: integración de las aportaciones del equipo.
- `feature/*`: desarrollo de funcionalidades individuales.

Las ramas principales están protegidas y los cambios se integran mediante Pull Requests revisadas por otro integrante.

El flujo establecido para las siguientes integraciones es:

1. Crear una rama feature desde develop.
2. Implementar y probar los cambios.
3. Subir la rama al repositorio remoto.
4. Crear una Pull Request hacia develop.
5. Obtener al menos una aprobación.
6. Integrar mediante Squash and merge.
7. Realizar las pruebas de integración.
8. Integrar develop en main mediante un merge commit para la entrega final.

## Estado del proyecto

- [x] Estructura inicial del repositorio.
- [x] Datos de empleados y documentación.
- [x] Selección de contexto para conversaciones.
- [x] Selección de contexto para checklists.
- [x] Funciones de gestión del historial.
- [x] Pruebas locales de contexto.
- [x] Documentación de la política de escalado.
- [x] Integración del cliente LLM.
- [x] Pruebas reales de conversación con Gemini.
- [x] Integración y pruebas de robustez.
- [x] Benchmark real de dos modelos.
- [x] Matriz de decisión y recomendación final.
- [x] Generación y validación del checklist JSON.
- [x] Prueba de integración completa con Gemini simulado.
La entrega se realiza mediante una PR final de `develop` a `main`.


### Verificación final

Las demos 0–4 se han ejecutado correctamente con respuestas simuladas
en la versión integrada. Las pruebas reales de conversación, checklist,
robustez y benchmark se han realizado por separado.

Durante la comprobación final con Gemini se han registrado incidencias
de disponibilidad del servicio (error 503 por alta demanda).
