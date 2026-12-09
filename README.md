
# CrucigramIA

## 1. Descripción del proyecto

CrucigramIA es un sistema multiagente basado en inteligencia artificial generativa que permite construir crucigramas educativos automáticamente a partir de documentos PDF y archivos de audio MP3.

El sistema analiza el contenido de ambas fuentes, identifica la temática principal, selecciona conceptos relevantes y genera un crucigrama de acuerdo con la cantidad de palabras y el nivel de dificultad seleccionado por el usuario.

Como resultado, se genera un documento Word que contiene la cuadrícula vacía, las pistas horizontales y verticales y la solución del crucigrama.

## 2. Información del proyecto

- **Aprendiz:** Juan José Zuluaga Rincón
- **Programa:** Tecnólogo en Análisis y Desarrollo de Software (ADSO)
- **Modalidad:** Individual
- **Lenguaje:** Python 3.12.10
- **Estado:** Implementado y en validación final

## 3. Funcionalidades

- Carga de documentos PDF.
- Carga y transcripción de archivos MP3.
- Extracción y limpieza de contenido textual.
- Identificación de la temática principal.
- Extracción de conceptos relevantes.
- Selección de cantidad de palabras.
- Selección del nivel de dificultad.
- Generación automática de palabras y definiciones.
- Construcción y numeración de la cuadrícula.
- Generación de pistas horizontales y verticales.
- Exportación automática a Microsoft Word.
- Descarga del documento desde la interfaz web.
- Registro de ejecución de los agentes.
- Manejo de errores y validación de entradas.

## 4. Tecnologías utilizadas

| Tecnología | Responsabilidad |
|---|---|
| Python 3.12 | Lenguaje principal del sistema. |
| FastAPI | Implementación de la API REST. |
| Uvicorn | Servidor de aplicaciones. |
| Gemini API | Análisis, transcripción y generación de contenido. |
| Google GenAI | Comunicación con Gemini. |
| PyPDF | Extracción de texto de documentos PDF. |
| Pydantic | Definición y validación de contratos. |
| Python-docx | Generación de documentos Word. |
| Python-dotenv | Gestión de variables de entorno. |
| HTML5 | Estructura de la interfaz web. |
| CSS3 | Diseño de la interfaz web. |
| JavaScript | Comunicación entre la interfaz y la API. |
| Pytest | Pruebas automatizadas. |
| Git | Control de versiones. |

## 5. Arquitectura multiagente

El sistema utiliza una arquitectura multiagente de implementación propia, compuesta por un agente coordinador y cuatro agentes especializados.

| Agente | Responsabilidad |
|---|---|
| Coordinador | Controlar la ejecución, validar las respuestas y gestionar los errores. |
| Analizador | Extraer el texto del PDF, transcribir el MP3 e identificar la temática y los conceptos. |
| Constructor de conceptos | Seleccionar palabras y generar definiciones según la dificultad. |
| Generador de crucigramas | Construir la cuadrícula, realizar los cruces y asignar la numeración. |
| Generador de Word | Crear el documento con las pistas y la solución. |

La comunicación se realiza mediante invocaciones directas controladas por el coordinador, utilizando modelos de datos estructurados y validados con Pydantic.

![Arquitectura multiagente](docs/arquitectura.svg)

## 6. Niveles de dificultad

| Nivel | Cantidad de palabras | Longitud | Tipo de pistas |
|---|---|---|---|
| Básico | 8 a 12 | 3 a 7 letras | Directas |
| Medio | 12 a 18 | 5 a 10 letras | Contextuales |
| Avanzado | 18 a 25 | 7 a 15 letras | Indirectas |

El sistema rechaza las solicitudes que no cumplen los rangos establecidos. Si las fuentes no contienen suficientes conceptos adecuados, informa al usuario sin reducir automáticamente la cantidad solicitada.

## 7. Estructura del proyecto

```text
CrucigramIA/
├── agentes/
│   ├── coordinador.py
│   ├── analizador.py
│   ├── conceptos.py
│   ├── crucigrama.py
│   └── generador_word.py
├── modelos/
│   └── contratos.py
├── servicios/
│   ├── servicio_ia.py
│   ├── procesador_archivos.py
│   ├── normalizador.py
│   └── registro.py
├── prompts/
│   ├── analizador_v1.txt
│   └── conceptos_v1.txt
├── static/
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── tests/
├── docs/
├── evidencias/
├── insumos/
├── salidas/
├── logs/
├── main.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 8. Requisitos previos

- Python 3.12.
- Git.
- Conexión a Internet.
- Una clave de acceso a Gemini API.
- Un navegador web.
- Microsoft Word o un procesador de texto compatible con DOCX.

## 9. Instalación

Descargar o clonar el repositorio y abrir una terminal en la carpeta raíz del proyecto.

### Crear el entorno virtual

```powershell
py -3.12 -m venv .venv
```

### Activar el entorno virtual en Windows

```powershell
.\.venv\Scripts\Activate.ps1
```

### Instalar las dependencias

```powershell
python -m pip install -r requirements.txt
```

### Verificar las dependencias

```powershell
python -m pip check
```

## 10. Configuración de Gemini

Obtener una clave de acceso desde Google AI Studio:

https://aistudio.google.com/apikey

Crear el archivo de configuración:

```powershell
Copy-Item .env.example .env
```

Configurar las siguientes variables dentro del archivo `.env`:

```env
GEMINI_API_KEY=SU_CLAVE_DE_ACCESO
GEMINI_MODEL=gemini-3.5-flash-lite
```

La clave real no debe compartirse ni almacenarse en el repositorio Git.

El archivo `.env` se encuentra excluido mediante `.gitignore`.

La disponibilidad del modelo depende del servicio de Gemini y de los límites de la cuenta utilizada.

## 11. Ejecución del sistema

Iniciar el servidor:

```powershell
python -m uvicorn main:app --reload
```

Abrir la aplicación desde el navegador:

http://127.0.0.1:8000

La documentación interactiva de la API está disponible en:

http://127.0.0.1:8000/docs

## 12. Instrucciones de uso

1. Cargar un documento PDF.
2. Cargar un archivo de audio MP3.
3. Seleccionar el nivel de dificultad.
4. Indicar la cantidad de palabras.
5. Presionar el botón Generar crucigrama.
6. Esperar la ejecución de los agentes.
7. Descargar el documento Word.
8. Consultar los registros de ejecución.

Cada archivo de entrada tiene un límite de 10 MB.

## 13. Endpoints de la API REST

| Método | Ruta | Descripción |
|---|---|---|
| GET | / | Interfaz web. |
| GET | /api/estado | Estado del sistema. |
| GET | /api/dificultades | Reglas de dificultad. |
| POST | /api/crucigramas | Generación del crucigrama. |
| GET | /api/descargas/{nombre} | Descarga del documento Word. |

## 14. Pruebas automatizadas

Ejecutar todas las pruebas:

```powershell
python -m pytest -v
```

Resultado obtenido durante el desarrollo:

| Componente | Pruebas aprobadas |
|---|---:|
| Contratos | 4 |
| Coordinador | 3 |
| Analizador | 3 |
| Constructor de conceptos | 9 |
| Generador de crucigramas | 11 |
| Generador de Word | 11 |
| API REST | 10 |
| Integracion | 7 |
| Total | 58 |

Las pruebas utilizan datos controlados y servicios simulados cuando corresponde, evitando depender de la disponibilidad de Gemini.

## 15. Evidencias de funcionamiento

Los documentos generados mediante el sistema se encuentran en:

- `evidencias/basico/crucigrama_basico.docx`
- `evidencias/medio/crucigrama_medio.docx`
- `evidencias/avanzado/crucigrama_avanzado.docx`

Los archivos utilizados como entrada se encuentran en la carpeta `insumos/`.

## 16. Registros de ejecución

El sistema registra la ejecución de los agentes, los tiempos de procesamiento, los resultados y los errores encontrados.

Los registros se almacenan en:

```text
logs/ejecucion.log
```

## 17. Limitaciones

- Dependencia de la disponibilidad del servicio Gemini.
- Límites de consumo de la API gratuita.
- Tamaño máximo de 10 MB por archivo.
- Los documentos PDF deben contener texto extraíble.
- No se implementa reconocimiento óptico de caracteres (OCR).
- La calidad de los conceptos depende del contenido de las fuentes.
- El algoritmo puede rechazar conjuntos de palabras que no logren conectarse.
- La aplicación está diseñada inicialmente para ejecución local.
- La paginación final del Word debe verificarse en un procesador de texto compatible.

## 18. Documentación técnica

- [Documento de diseño](docs/diseno.md)
- [Diagrama de arquitectura](docs/arquitectura.svg)
- [Diagrama de secuencia](docs/secuencia.svg)

## 19. Autor

Juan José Zuluaga Rincón.

Aprendiz del programa Análisis y Desarrollo de Software (ADSO).

Servicio Nacional de Aprendizaje - SENA.
