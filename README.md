# CrucigramIA

## Descripción

CrucigramIA es un sistema multiagente basado en inteligencia artificial generativa que permite construir crucigramas educativos automáticamente a partir de documentos PDF y archivos de audio MP3.

El sistema permite seleccionar la cantidad de palabras y el nivel de dificultad del crucigrama, generando un documento Word con las pistas, la cuadrícula vacía y su respectiva solución.

## Información del proyecto

- **Aprendiz:** Juan José Zuluaga Rincón
- **Programa:** Análisis y Desarrollo de Software (ADSO)
- **Modalidad:** Individual
- **Lenguaje:** Python 3.12
- **Estado:** En desarrollo

## Tecnologías

- Python
- FastAPI
- OpenAI
- Whisper
- PyPDF
- Pydantic
- Python-docx
- Git y GitHub

## Instalación

Crear el entorno virtual e instalar las dependencias definidas en el archivo requirements.txt.

## Arquitectura

El sistema estará compuesto por un agente coordinador y cuatro agentes especializados, encargados del análisis de contenido, la construcción de conceptos, la generación del crucigrama y la exportación a Word.