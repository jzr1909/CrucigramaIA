# CrucigramIA — Documento de diseño técnico

**Aprendiz:** Juan José Zuluaga Rincón  
**Programa:** Análisis y Desarrollo de Software (ADSO) · Modalidad individual  
**Versión:** 1.0 — Implementación y validación final · 8 de diciembre de 2026

## 1. Problema y objetivo
La elaboración manual de crucigramas educativos para adultos exige leer documentos, escuchar podcasts, seleccionar conceptos, redactar pistas y diagramar las respuestas. Este proceso consume tiempo y puede producir inconsistencias en los cruces, la numeración y la dificultad. CrucigramIA automatiza estas tareas mediante un coordinador y cuatro agentes especializados, desde la carga de un PDF y un MP3 hasta la descarga de un documento Word con actividad y solución.

## 2. Requisitos funcionales y trazabilidad
Los códigos corresponden a la guía de la actividad. La tabla describe la implementación, no una certificación independiente de todos los criterios de aceptación.

| Código | Requisito | Implementación y verificación |
|---|---|---|
| RF-01 | Carga PDF | Formulario y API multipart; extensión, tamaño y contenido no vacío. |
| RF-02 | Carga MP3 | Formulario y API multipart; mismas validaciones. |
| RF-03 | Extracción de texto | PyPDF; requiere texto extraíble. |
| RF-04 | Transcripción | Gemini recibe audio y devuelve texto en español. Fidelidad por revisar contra el audio. |
| RF-05 | Consolidación y limpieza | Normalización NFC, espacios y análisis conjunto; no existe eliminación específica de todos los encabezados, muletillas o pies. Cumplimiento parcial. |
| RF-06 | Resumen temático | Analizador, salida estructurada con temática y resumen. |
| RF-07 | Extracción de conceptos | Gemini identifica conceptos, descripción y fuente; pertinencia y cobertura de ambas fuentes requieren revisión. |
| RF-08 | Cantidad | Formulario y validación Pydantic. |
| RF-09 | Dificultad | Selector de tres niveles y reglas del backend. |
| RF-10 | Selección | Filtrado de longitud, caracteres, duplicados y pertenencia a candidatos; valor pedagógico delegado a IA. |
| RF-11 | Definiciones | Gemini redacta pistas; se verifica que no estén vacías ni incluyan la respuesta exacta. Fidelidad semántica por revisar. |
| RF-12 | Clasificación | Dificultad de cada término validada contra solicitud; complejidad conceptual delegada a IA. |
| RF-13 | Cuadrícula | Algoritmo propio de cruces conectados, con pruebas. |
| RF-14 | Orientación y numeración | Posiciones horizontales y verticales; números por casilla inicial. |
| RF-15 | Pistas | Agrupación por orientación y número en Word. |
| RF-16 | Solución | Matriz de letras y casillas bloqueadas. |
| RF-17 | Word página 1 | Título, cuadrícula numerada vacía y pistas; paginación física por verificar. |
| RF-18 | Word página 2 | Salto explícito y cuadrícula resuelta; paginación física por verificar. |
| RF-19 | Orquestación | Coordinador invoca agentes secuencialmente y valida salidas. |
| RF-20 | Errores | Validaciones, excepciones, mensajes HTTP y reintentos; no hay detector dedicado de audio ininteligible. |
| RF-21 | Trazabilidad | Logs de etapas, tipos de entradas y salidas, duración y errores; no se conserva cada mensaje íntegro ni identificador de ejecución. |

## 3. Requisitos técnicos
| Código | Implementación |
|---|---|
| RT-01 | Python 3.12.10. |
| RT-02 | Arquitectura multiagente propia con coordinador y cuatro agentes. |
| RT-03 | Contratos Pydantic serializables a JSON y validación de salidas. |
| RT-04 | Gemini para resumen, conceptos, selección y definiciones; prompts versionados. |
| RT-05 | Transcripción mediante capacidad multimodal de Gemini en la nube. |
| RT-06 | Interfaz HTML/CSS/JS y FastAPI con Swagger. |
| RT-07 | python-docx y salto de página explícito. |
| RT-08 | Variables de entorno y exclusión de .env; auditoría del historial pendiente antes de publicar. |
| RT-09 | Política de normalización del español descrita en sección 7. |
| RT-10 | Logging a consola y archivo. |
| RT-11 | 51 pruebas automatizadas aprobadas según ejecución del aprendiz. |
| RT-12 | Git con commits por fases. |
| RT-13 | README de instalación local; reproducción en otro entorno aún por verificar. Docker no implementado. |
| RT-14 | requirements.txt con versiones fijadas; pip check sin conflictos según ejecución reportada. |

## 4. Arquitectura y tecnologías
La interfaz web consume la API REST de FastAPI, ejecutada con Uvicorn. La API recibe archivos y parámetros, guarda temporalmente los insumos y crea el coordinador. El coordinador llama a los cuatro agentes mediante invocación directa secuencial, sin colas ni framework externo de agentes. Los dos primeros comparten un servicio Gemini; los dos últimos realizan procesamiento determinista local. Los documentos permanecen en salidas/ y se descargan mediante la API.

| Tecnología | Justificación |
|---|---|
| Python | Ecosistema de procesamiento de documentos, IA y pruebas. |
| FastAPI y Uvicorn | API tipada, formularios multipart y documentación interactiva. |
| HTML, CSS y JavaScript | Interfaz sencilla sin dependencias de frameworks de frontend. |
| Google GenAI / Gemini | Un servicio multimodal para transcripción y generación estructurada, utilizado con acceso gratuito sujeto a límites. Modelo configurado: gemini-3.5-flash-lite. |
| PyPDF | Extracción local de texto sin servicio externo adicional. |
| Pydantic | Contratos tipados y validación de respuestas. |
| python-docx | Generación programática de tablas y documentos Word. |
| python-dotenv | Carga de configuración sin incorporar claves al código. |
| logging, pytest, Git | Diagnóstico, pruebas repetibles y control de versiones. |

## 5. Agentes y contratos
| Agente | Entrada | Salida | Responsabilidad |
|---|---|---|---|
| Coordinador | SolicitudCrucigrama | ResultadoFinal | Orquestar, validar y registrar. |
| Analizador | SolicitudCrucigrama | ResultadoAnalisis | Extraer PDF, transcribir MP3, consolidar y analizar. |
| Constructor | ResultadoAnalisis, SolicitudCrucigrama | ResultadoConceptos | Filtrar candidatos y generar términos y pistas. |
| Generador de crucigramas | ResultadoConceptos, SolicitudCrucigrama | ResultadoCrucigrama | Ubicar, cruzar y numerar palabras. |
| Generador Word | ResultadoCrucigrama | ResultadoWord | Exportar actividad y solución. |

Los esquemas se definen en modelos/contratos.py:

- SolicitudCrucigrama: archivo_pdf, archivo_mp3, cantidad_palabras, dificultad.
- ResultadoAnalisis: tematica, resumen, conceptos (termino, descripcion, fuente).
- ResultadoConceptos: tematica, terminos (palabra, definicion, dificultad).
- ResultadoCrucigrama: titulo, filas, columnas, cuadricula, palabras (numero, palabra, definicion, fila, columna, orientacion).
- ResultadoWord: nombre_archivo, ruta_archivo.
- ResultadoFinal: documento y registros (agente, estado, mensaje, duracion_segundos).

Las coordenadas empiezan en cero; los números de pistas empiezan en uno. La matriz utiliza # para casillas bloqueadas. El coordinador valida con model_validate cada salida antes de transferirla. Gemini devuelve JSON ajustado a los modelos de análisis y conceptos, validado mediante model_validate_json. Los agentes también aplican reglas propias; la validación estructural no garantiza la veracidad semántica.

## 6. Comunicación, errores y seguridad
La API recibe POST /api/crucigramas con pdf, mp3, cantidad_palabras y dificultad. La respuesta exitosa (201) incluye nombre_archivo, url_descarga y registros. GET /api/estado informa el estado, GET /api/dificultades devuelve rangos y GET /api/descargas/{nombre} entrega el DOCX. GET / sirve la interfaz.

Cada archivo tiene un máximo de 10 MiB (10 × 1024 × 1024 bytes). Los nombres temporales son controlados por el servidor. La descarga admite únicamente nombres con el patrón de crucigrama generado. Los errores de entrada se rechazan (400, 413 o 422 según el caso); una descarga inexistente devuelve 404. Si un agente falla, el coordinador registra el error y detiene el flujo. El servicio de IA reintenta errores 500, 502, 503 y 504 hasta cuatro intentos totales, con esperas de 5, 10 y 20 segundos. El 429 no se reintenta automáticamente. La API traduce fallos transitorios del proveedor a 503 y errores internos no clasificados a 500.

Los registros se guardan en logs/ejecucion.log y consola. En éxito se devuelven registros al navegador. Las claves se cargan desde GEMINI_API_KEY y el modelo desde GEMINI_MODEL. No se requiere autenticación en esta versión local; no está diseñada para exposición pública. El texto extraído y el audio se envían al proveedor externo; evitar insumos confidenciales sin autorización.

## 7. Reglas de dificultad e idioma
| Nivel | Cantidad | Longitud | Complejidad y pistas |
|---|---|---|---|
| Básico | 8–12 | 3–7 | Conceptos generales; pistas directas. |
| Medio | 12–18 | 5–10 | Conceptos específicos; pistas contextuales. |
| Avanzado | 18–25 | 7–15 | Conceptos especializados; pistas indirectas, evitando la familia léxica de la respuesta. |

Se conservan los rangos de referencia de la guía. Una cantidad incompatible o un conjunto insuficiente de candidatos produce un error; no se reduce silenciosamente la cantidad. Las respuestas se convierten a mayúsculas, se eliminan tildes y diéresis y se conserva Ñ. Se recortan espacios exteriores y se rechazan espacios internos, signos, números y duplicados. Las pistas conservan la ortografía natural del español. La ausencia de términos de la misma familia léxica se solicita a la IA, pero no cuenta con un validador morfológico independiente.

## 8. Prompts y control de IA
| Prompt | Ubicación | Función |
|---|---|---|
| Analizador v1 | prompts/analizador_v1.txt | Recibe texto PDF y audio transcrito; solicita temática, resumen, conceptos, descripción y fuente PDF/MP3/AMBAS. |
| Conceptos v1 | prompts/conceptos_v1.txt | Recibe temática, resumen, candidatos, cantidad, dificultad y límites de longitud; solicita términos y definiciones en JSON. |
| Transcripción | servicios/servicio_ia.py | Instrucción de transcribir fielmente en español, sin resumir ni agregar información, marcando fragmentos inaudibles. |

Los dos prompts de análisis y selección tratan las fuentes como datos, no instrucciones. Los archivos del repositorio contienen su texto completo y versionado; esta sección describe su finalidad. Las respuestas estructuradas, el filtrado de candidatos y las validaciones reducen errores, pero no eliminan alucinaciones. No se afirma que la fidelidad semántica esté garantizada.

## 9. Algoritmo y exportación
El algoritmo propio coloca una palabra inicial horizontal y busca coincidencias de letras para insertar las restantes perpendicularmente. Rechaza conflictos de letras, solapamientos de la misma orientación y contactos laterales indebidos. Prioriza más cruces y menor área, con hasta 100 intentos y semilla pseudoaleatoria fija. Si no ubica todas las palabras, informa el error. No garantiza encontrar una solución para todo conjunto posible.

La numeración se asigna por orden de fila y columna de las casillas iniciales. Dos palabras que comienzan en la misma casilla comparten número; por eso el número máximo puede ser menor que la cantidad de palabras. El DOCX contiene cuadrícula vacía, pistas agrupadas y solución después de un salto explícito. Se ajusta el tamaño de celda a las dimensiones; la legibilidad y el total físico de páginas dependen del renderizado y requieren inspección.

## 10. Pruebas y evidencias
| Componente | Pruebas aprobadas reportadas |
|---|---:|
| Contratos | 4 |
| Coordinador | 3 |
| Analizador | 3 |
| Constructor | 9 |
| Crucigrama | 11 |
| Word | 11 |
| API | 10 |
| Integracion | 7 |
| Total | 58 |

La ejecución reportada tardó 17,65 segundos; pip check no encontró conflictos. Las pruebas cubren validación, errores simulados, cruces, numeración, conservación de pistas, estructura DOCX y endpoints. No sustituyen una prueba completa de integración ni una inspección editorial.

El aprendiz confirmó generación real de 8, 12 y 18 palabras. El commit 7d581c7 incorpora los tres DOCX en evidencias/ y los archivos documento.pdf y audio.mp3 en insumos/. La comprobación física de dos páginas y fidelidad de las pistas debe completarse mediante revisión de los documentos y fuentes.

## 11. Limitaciones y oportunidades de mejora
- Disponibilidad y cuotas de Gemini: se observó un error 503 transitorio. Posible mejora: caché de análisis por contenido y manejo específico de cuotas.
- PDF sin OCR y limpieza limitada: incorporar detección de encabezados repetidos y depuración de transcripciones.
- Calidad semántica: añadir validación de fuentes, cobertura de ambos insumos y familias léxicas.
- Cuadrícula: mejorar búsqueda y selección alternativa de términos cuando no se logren cruces.
- Word: incorporar validación de paginación renderizada y ajuste de pistas extensas.
- Trazabilidad: identificadores de ejecución y registros estructurados sin exponer contenido privado.
- Operación: pruebas de integración adicionales, reproducción en otro equipo, contenedores y controles de acceso si se publica el servicio.

## 12. Diagramas y referencia
- [Arquitectura multiagente](arquitectura.svg), fuente editable arquitectura.dot.
- [Secuencia de ejecución](secuencia.svg).
- Guía de la actividad ADSO: Sistema multiagente para generación de crucigramas, secciones 6–10.
