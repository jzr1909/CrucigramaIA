
"""
Proyecto: CrucigramIA
Archivo: contratos.py
Responsabilidad: Definir y validar los contratos
de comunicación entre los agentes.
"""

from enum import Enum
from pydantic import BaseModel, Field, model_validator


# Niveles de dificultad disponibles
class Dificultad(str, Enum):
    BASICO = "basico"
    MEDIO = "medio"
    AVANZADO = "avanzado"


# Reglas de dificultad
REGLAS_DIFICULTAD = {
    Dificultad.BASICO: {
        "cantidad_min": 8,
        "cantidad_max": 12,
        "longitud_min": 3,
        "longitud_max": 7
    },
    Dificultad.MEDIO: {
        "cantidad_min": 12,
        "cantidad_max": 18,
        "longitud_min": 5,
        "longitud_max": 10
    },
    Dificultad.AVANZADO: {
        "cantidad_min": 18,
        "cantidad_max": 25,
        "longitud_min": 7,
        "longitud_max": 15
    }
}


# Solicitud inicial del usuario
class SolicitudCrucigrama(BaseModel):
    archivo_pdf: str
    archivo_mp3: str
    cantidad_palabras: int = Field(ge=8, le=25)
    dificultad: Dificultad

    @model_validator(mode="after")
    def validar_solicitud(self):

        if not self.archivo_pdf.lower().endswith(".pdf"):
            raise ValueError("El documento debe ser PDF.")

        if not self.archivo_mp3.lower().endswith(".mp3"):
            raise ValueError("El audio debe ser MP3.")

        reglas = REGLAS_DIFICULTAD[self.dificultad]

        minimo = reglas["cantidad_min"]
        maximo = reglas["cantidad_max"]

        if not minimo <= self.cantidad_palabras <= maximo:
            raise ValueError(
                f"El nivel {self.dificultad.value} permite "
                f"entre {minimo} y {maximo} palabras."
            )

        return self


# Concepto identificado en las fuentes
class Concepto(BaseModel):
    termino: str = Field(min_length=1)
    descripcion: str = Field(min_length=1)
    fuente: str


# Salida del agente analizador
class ResultadoAnalisis(BaseModel):
    tematica: str = Field(min_length=1)
    resumen: str = Field(min_length=1)
    conceptos: list[Concepto] = Field(min_length=1)


# Palabra seleccionada para el crucigrama
class TerminoCrucigrama(BaseModel):
    palabra: str = Field(min_length=3, max_length=15)
    definicion: str = Field(min_length=1)
    dificultad: Dificultad


# Salida del agente constructor de conceptos
class ResultadoConceptos(BaseModel):
    tematica: str
    terminos: list[TerminoCrucigrama] = Field(min_length=1)


# Orientaciones permitidas
class Orientacion(str, Enum):
    HORIZONTAL = "horizontal"
    VERTICAL = "vertical"


# Posición de una palabra en la cuadrícula
class PalabraUbicada(BaseModel):
    numero: int = Field(ge=1)
    palabra: str
    definicion: str
    fila: int = Field(ge=0)
    columna: int = Field(ge=0)
    orientacion: Orientacion


# Salida del agente generador de crucigramas
class ResultadoCrucigrama(BaseModel):
    titulo: str
    filas: int = Field(gt=0)
    columnas: int = Field(gt=0)
    cuadricula: list[list[str]]
    palabras: list[PalabraUbicada]


# Salida del agente generador de Word
class ResultadoWord(BaseModel):
    nombre_archivo: str
    ruta_archivo: str


# Registro de ejecución de cada agente
class RegistroAgente(BaseModel):
    agente: str
    estado: str
    mensaje: str
    duracion_segundos: float = Field(ge=0)


# Resultado final del coordinador
class ResultadoFinal(BaseModel):
    documento: ResultadoWord
    registros: list[RegistroAgente]
