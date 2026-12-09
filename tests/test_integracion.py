
from docx import Document
from docx.oxml.ns import qn
import pytest

from agentes.coordinador import AgenteCoordinador
from agentes.analizador import AgenteAnalizador
from agentes.conceptos import AgenteConstructorConceptos
from agentes.crucigrama import AgenteGeneradorCrucigrama
from agentes.generador_word import AgenteGeneradorWord

from modelos.contratos import (
    SolicitudCrucigrama,
    ResultadoAnalisis,
    ResultadoConceptos,
)


DATOS = [
    ("MODULO", "Agrupa responsabilidades del sistema."),
    ("CAPA", "Separa funciones de la aplicación."),
    ("CLIENTE", "Solicita recursos a un servidor."),
    ("RUTA", "Identifica la ubicación de un recurso."),
    ("SESION", "Conserva el contexto del usuario."),
    ("CACHE", "Almacena información temporal."),
    ("ENTIDAD", "Representa un objeto del dominio."),
    ("CIFRADO", "Protege información mediante transformación."),
]


class ServicioIASimulado:

    def transcribir_audio(self, ruta):
        return "Contenido sobre arquitectura de software."

    def generar_estructurado(self, prompt, modelo_salida):

        if modelo_salida is ResultadoAnalisis:

            return ResultadoAnalisis.model_validate({
                "tematica": "Arquitectura de software",
                "resumen": "Conceptos de arquitectura de software.",
                "conceptos": [
                    {
                        "termino": palabra,
                        "descripcion": definicion,
                        "fuente": "AMBAS"
                    }
                    for palabra, definicion in DATOS
                ]
            })

        if modelo_salida is ResultadoConceptos:

            return ResultadoConceptos.model_validate({
                "tematica": "Arquitectura de software",
                "terminos": [
                    {
                        "palabra": palabra,
                        "definicion": definicion,
                        "dificultad": "basico"
                    }
                    for palabra, definicion in DATOS
                ]
            })

        raise ValueError("Modelo de salida no reconocido.")


@pytest.fixture
def solicitud():

    return SolicitudCrucigrama(
        archivo_pdf="insumos/documento.pdf",
        archivo_mp3="insumos/audio.mp3",
        cantidad_palabras=8,
        dificultad="basico"
    )


@pytest.fixture
def coordinador(tmp_path):

    servicio = ServicioIASimulado()

    return AgenteCoordinador(
        AgenteAnalizador(servicio),
        AgenteConstructorConceptos(servicio),
        AgenteGeneradorCrucigrama(),
        AgenteGeneradorWord(tmp_path)
    )


@pytest.fixture
def resultado(coordinador, solicitud):

    return coordinador.ejecutar(solicitud)


def test_flujo_completo(resultado):

    assert resultado.documento.nombre_archivo.endswith(".docx")
    assert len(resultado.registros) == 4


def test_documento_generado(resultado):

    from pathlib import Path

    archivo = Path(resultado.documento.ruta_archivo)

    assert archivo.exists()
    assert archivo.stat().st_size > 0


def test_registros_de_ejecucion(resultado):

    assert len(resultado.registros) == 4

    for registro in resultado.registros:

        assert registro.duracion_segundos >= 0
        assert registro.agente
        assert registro.mensaje


def test_estructura_documento(resultado):

    documento = Document(resultado.documento.ruta_archivo)

    assert len(documento.tables) == 3


def test_salto_de_pagina(resultado):

    documento = Document(resultado.documento.ruta_archivo)

    saltos = [
        elemento
        for elemento in documento.element.iter(qn("w:br"))
        if elemento.get(qn("w:type")) == "page"
    ]

    assert len(saltos) == 1


def test_correspondencia_pistas(resultado):

    documento = Document(resultado.documento.ruta_archivo)

    tabla_pistas = documento.tables[1]

    texto_pistas = "\n".join(
        celda.text
        for fila in tabla_pistas.rows
        for celda in fila.cells
    )

    for palabra, definicion in DATOS:

        assert definicion in texto_pistas


def test_error_detiene_flujo(coordinador, solicitud, tmp_path):

    solicitud.archivo_pdf = str(tmp_path / "inexistente.pdf")

    with pytest.raises(RuntimeError):

        coordinador.ejecutar(solicitud)

    assert not list(tmp_path.glob("*.docx"))
