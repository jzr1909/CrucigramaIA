"""
Proyecto: CrucigramIA
Archivo: main.py
Responsabilidad: Exponer la API REST
y conectar la interfaz con los agentes.
"""

import logging
import re

from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi import (
    FastAPI,
    UploadFile,
    File,
    Form,
    HTTPException
)

from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from pydantic import ValidationError

from agentes.analizador import AgenteAnalizador
from agentes.conceptos import AgenteConstructorConceptos
from agentes.crucigrama import AgenteGeneradorCrucigrama
from agentes.generador_word import AgenteGeneradorWord
from agentes.coordinador import AgenteCoordinador

from modelos.contratos import (
    SolicitudCrucigrama,
    REGLAS_DIFICULTAD
)

from servicios.servicio_ia import ServicioIA


BASE_DIR = Path(__file__).resolve().parent

CARPETA_STATIC = BASE_DIR / "static"
CARPETA_SALIDAS = BASE_DIR / "salidas"

CARPETA_SALIDAS.mkdir(
    parents=True,
    exist_ok=True
)

MAX_PDF = 10 * 1024 * 1024
MAX_MP3 = 10 * 1024 * 1024

logger = logging.getLogger("CrucigramIA")

app = FastAPI(
    title="CrucigramIA",
    description="Generador inteligente de crucigramas",
    version="1.0.0"
)

app.mount(
    "/static",
    StaticFiles(directory=CARPETA_STATIC),
    name="static"
)


def crear_coordinador():

    servicio_ia = ServicioIA()

    return AgenteCoordinador(
        AgenteAnalizador(servicio_ia),
        AgenteConstructorConceptos(servicio_ia),
        AgenteGeneradorCrucigrama(),
        AgenteGeneradorWord(CARPETA_SALIDAS)
    )


def guardar_archivo(
    archivo,
    destino,
    extension,
    limite
):

    nombre = archivo.filename or ""

    if Path(nombre).suffix.lower() != extension:

        raise HTTPException(
            status_code=400,
            detail=f"Se requiere un archivo {extension}."
        )

    cantidad = 0

    with destino.open("wb") as salida:

        while bloque := archivo.file.read(1024 * 1024):

            cantidad += len(bloque)

            if cantidad > limite:

                raise HTTPException(
                    status_code=413,
                    detail="El archivo supera los 10 MB."
                )

            salida.write(bloque)

    if cantidad == 0:

        raise HTTPException(
            status_code=400,
            detail="El archivo está vacío."
        )


@app.get("/")
def inicio():

    return FileResponse(
        CARPETA_STATIC / "index.html"
    )


@app.get("/api/estado")
def consultar_estado():

    return {
        "estado": "activo",
        "sistema": "CrucigramIA",
        "version": "1.0.0"
    }


@app.get("/api/dificultades")
def consultar_dificultades():

    return {
        dificultad.value: reglas
        for dificultad, reglas
        in REGLAS_DIFICULTAD.items()
    }


@app.post("/api/crucigramas", status_code=201)
def generar_crucigrama(
    pdf: UploadFile = File(...),
    mp3: UploadFile = File(...),
    cantidad_palabras: int = Form(...),
    dificultad: str = Form(...)
):

    try:

        with TemporaryDirectory() as temporal:

            carpeta = Path(temporal)

            ruta_pdf = carpeta / "documento.pdf"
            ruta_mp3 = carpeta / "audio.mp3"

            solicitud = SolicitudCrucigrama(
                archivo_pdf=str(ruta_pdf),
                archivo_mp3=str(ruta_mp3),
                cantidad_palabras=cantidad_palabras,
                dificultad=dificultad
            )

            guardar_archivo(
                pdf,
                ruta_pdf,
                ".pdf",
                MAX_PDF
            )

            guardar_archivo(
                mp3,
                ruta_mp3,
                ".mp3",
                MAX_MP3
            )

            coordinador = crear_coordinador()

            resultado = coordinador.ejecutar(
                solicitud
            )

            nombre = resultado.documento.nombre_archivo

            return {
                "mensaje": "Crucigrama generado correctamente.",
                "nombre_archivo": nombre,
                "url_descarga": f"/api/descargas/{nombre}",
                "registros": [
                    registro.model_dump()
                    for registro in resultado.registros
                ]
            }

    except HTTPException:

        raise

    except ValidationError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        ) from error

    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        ) from error

    except RuntimeError as error:

        causa = error

        while causa.__cause__ is not None:
            causa = causa.__cause__

        if getattr(causa, "code", None) in (
            429, 500, 502, 503, 504
        ):

            raise HTTPException(
                status_code=503,
                detail=(
                    "El servicio de inteligencia artificial "
                    "no está disponible temporalmente."
                )
            ) from error

        if isinstance(causa, ValueError):

            raise HTTPException(
                status_code=422,
                detail=str(causa)
            ) from error

        logger.exception("Error durante la generación")

        raise HTTPException(
            status_code=500,
            detail="No fue posible generar el crucigrama."
        ) from error

    except Exception as error:

        logger.exception("Error inesperado")

        raise HTTPException(
            status_code=500,
            detail="Ocurrió un error interno."
        ) from error

    finally:

        pdf.file.close()
        mp3.file.close()


@app.get("/api/descargas/{nombre}")
def descargar_documento(nombre: str):

    if not re.fullmatch(
        r"crucigrama_[a-f0-9]{12}\.docx",
        nombre
    ):

        raise HTTPException(
            status_code=400,
            detail="Nombre de archivo inválido."
        )

    ruta = CARPETA_SALIDAS / nombre

    if not ruta.is_file():

        raise HTTPException(
            status_code=404,
            detail="Documento no encontrado."
        )

    return FileResponse(
        path=ruta,
        filename=nombre,
        media_type=(
            "application/vnd.openxmlformats-"
            "officedocument.wordprocessingml.document"
        )
    )