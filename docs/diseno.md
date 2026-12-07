# CrucigramIA — Documento de diseño
**Aprendiz:** Juan José Zuluaga Rincón  
**Programa:** ADSO · Modalidad individual  
**Versión:** 0.2 — Diseño inicial

## 1. Problema y objetivo
La elaboración manual de crucigramas educativos a partir de documentos y podcasts consume tiempo y puede producir inconsistencias en pistas, cruces y dificultad. Se propone automatizar el proceso mediante agentes especializados, desde la carga de un PDF y un MP3 hasta la exportación de un Word con cuadrícula vacía, pistas y solución.

## 2. Alcance y requisitos
| Requisitos de la guía | Componente previsto | Estado |
|---|---|---|
| RF-01–02, 08–09 | Interfaz y solicitud | Validación inicial de parámetros |
| RF-03–07 | Analizador | Pendiente |
| RF-10–12 | Constructor de conceptos | Pendiente |
| RF-13–16 | Generador de crucigramas | Pendiente |
| RF-17–18 | Generador Word | Pendiente |
| RF-19–21 | Coordinador y registros | Implementación inicial |
| RT-01–03 | Python 3.12, agentes propios, Pydantic | Base implementada |
| RT-04–05 | IA generativa y reconocimiento de voz | Pendiente |
| RT-06–07 | FastAPI y python-docx | Pendiente |
| RT-08–10 | Variables de entorno, normalización y logs | Configuración y diseño inicial |
| RT-11–14 | pytest, Git, README, dependencias versionadas | En desarrollo |

## 3. Arquitectura y tecnologías
Se adopta una arquitectura multiagente de implementación propia, con invocación directa secuencial. Python 3.12 facilita la compatibilidad; Pydantic valida contratos; PyPDF extraerá texto; OpenAI y Whisper se proponen para análisis y transcripción; FastAPI expondrá la interfaz; python-docx generará Word; pytest y Git apoyan pruebas y trazabilidad. Los modelos externos están sujetos a disponibilidad y credenciales.

## 4. Contratos de comunicación
| Agente | Entrada | Salida |
|---|---|---|
| Coordinador | SolicitudCrucigrama | ResultadoFinal |
| Analizador | SolicitudCrucigrama | ResultadoAnalisis |
| Constructor | ResultadoAnalisis, SolicitudCrucigrama | ResultadoConceptos |
| Generador de crucigramas | ResultadoConceptos, SolicitudCrucigrama | ResultadoCrucigrama |
| Generador Word | ResultadoCrucigrama | ResultadoWord |

Los contratos son objetos Pydantic serializables a JSON. SolicitudCrucigrama contiene archivo_pdf, archivo_mp3, cantidad_palabras y dificultad. ResultadoAnalisis contiene tematica, resumen y conceptos (termino, descripcion, fuente). ResultadoConceptos contiene tematica y terminos (palabra, definicion, dificultad). ResultadoCrucigrama contiene titulo, filas, columnas, cuadricula y palabras ubicadas (numero, palabra, definicion, fila, columna, orientacion). ResultadoWord contiene nombre_archivo y ruta_archivo. ResultadoFinal contiene documento y registros (agente, estado, mensaje, duracion_segundos).

El coordinador valida la solicitud y cada salida mediante model_validate antes de invocar el siguiente agente. Ante una excepción registra el error y detiene el flujo. Los logs actuales registran tipos de entrada y salida y duración, no contenido completo. Se prevé incorporar identificadores de ejecución, validaciones semánticas y reintentos limitados para fallos transitorios de IA; los errores de entrada no se reintentarán.

## 5. Reglas de negocio
| Nivel | Cantidad | Longitud | Pistas |
|---|---|---|---|
| Básico | 8–12 | 3–7 | Directas |
| Medio | 12–18 | 5–10 | Contextuales |
| Avanzado | 18–25 | 7–15 | Indirectas |

Ambos archivos son obligatorios. Se rechazan cantidades incompatibles y se informa si faltan conceptos. Las respuestas serán mayúsculas, sin tildes ni diéresis, conservando Ñ; se rechazan expresiones compuestas y duplicados. Las pistas deben sustentarse en las fuentes. Todas las palabras deben estar conectadas mediante cruces válidos. El Word debe contener dos páginas. Estas reglas de contenido se implementarán en fases posteriores; actualmente se validan extensiones y cantidades.

## 6. Prompts y servicios externos
Pendiente de implementación: prompts versionados para resumen, extracción, selección y definiciones, con respuestas estructuradas y evidencia de las fuentes. Las credenciales se cargarán mediante variables de entorno, sin incluir claves reales en Git.

## 7. Pruebas y limitaciones
El aprendiz confirmó siete pruebas exitosas: solicitud válida, cantidad incorrecta, PDF inválido, MP3 inválido, ejecución exitosa simulada, salida inválida y error simulado. No demuestran todavía el flujo completo. Quedan pendientes pruebas de archivos reales, cuadrícula, correspondencia de pistas y Word. Los PDF escaneados podrán requerir OCR; se informará cuando no exista texto extraíble. También deberán gestionarse límites de audio, contexto, disponibilidad de servicios y espacio editorial.

## 8. Diagramas
Consultar arquitectura.svg y secuencia.svg. Representan el diseño objetivo, no una integración completa ya ejecutada.
