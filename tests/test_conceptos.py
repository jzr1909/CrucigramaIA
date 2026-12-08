"""
Proyecto: CrucigramIA
Archivo: test_conceptos.py
Responsabilidad: Verificar la selección,
normalización y validación de conceptos.
"""

import pytest

from agentes.conceptos import AgenteConstructorConceptos

from modelos.contratos import (
    SolicitudCrucigrama,
    ResultadoAnalisis,
    ResultadoConceptos
)

from servicios.normalizador import Normalizador


PALABRAS = [
    "Módulo",
    "Capa",
    "Cliente",
    "Ruta",
    "Sesión",
    "Caché",
    "Entidad",
    "Cifrado",
    "Prueba",
    "Diseño"
]


class ServicioIASimulado:

    def generar_estructurado(self, prompt, modelo_salida):

        return modelo_salida.model_validate({
            "tematica": "Arquitectura de software",
            "terminos": [
                {
                    "palabra": palabra,
                    "definicion": f"Descripción educativa número {i + 1}.",
                    "dificultad": "basico"
                }
                for i, palabra in enumerate(PALABRAS)
            ]
        })


def crear_solicitud():

    return SolicitudCrucigrama(
        archivo_pdf="insumos/documento.pdf",
        archivo_mp3="insumos/audio.mp3",
        cantidad_palabras=10,
        dificultad="basico"
    )


def crear_analisis():

    return ResultadoAnalisis.model_validate({
        "tematica": "Arquitectura de software",
        "resumen": "Fundamentos de arquitectura.",
        "conceptos": [
            {
                "termino": palabra,
                "descripcion": "Concepto de arquitectura.",
                "fuente": "PDF"
            }
            for palabra in PALABRAS
        ]
    })


def test_normalizacion_tildes():

    assert Normalizador.normalizar_palabra(
        "Módulo"
    ) == "MODULO"


def test_conservar_enie():

    assert Normalizador.normalizar_palabra(
        "Diseño"
    ) == "DISEÑO"


def test_normalizacion_dieresis():

    assert Normalizador.normalizar_palabra(
        "Pingüino"
    ) == "PINGUINO"


def test_palabra_compuesta():

    assert not Normalizador.es_palabra_valida(
        "BASE DE DATOS"
    )


def test_construccion_exitosa():

    agente = AgenteConstructorConceptos(
        servicio_ia=ServicioIASimulado()
    )

    resultado = agente.ejecutar(
        crear_analisis(),
        crear_solicitud()
    )

    assert isinstance(resultado, ResultadoConceptos)
    assert len(resultado.terminos) == 10
    assert resultado.terminos[0].palabra == "MODULO"


def test_conceptos_insuficientes():

    agente = AgenteConstructorConceptos(
        servicio_ia=ServicioIASimulado()
    )

    analisis = crear_analisis()
    analisis.conceptos = analisis.conceptos[:3]

    with pytest.raises(
        ValueError,
        match="Conceptos insuficientes"
    ):
        agente.ejecutar(
            analisis,
            crear_solicitud()
        )


def test_palabras_duplicadas():

    agente = AgenteConstructorConceptos(
        servicio_ia=ServicioIASimulado()
    )

    analisis = crear_analisis()
    solicitud = crear_solicitud()

    candidatos = agente.filtrar_conceptos(
        analisis,
        solicitud
    )

    resultado = agente.servicio_ia.generar_estructurado(
        "",
        ResultadoConceptos
    )

    resultado.terminos[1].palabra = (
        resultado.terminos[0].palabra
    )

    with pytest.raises(
        ValueError,
        match="Palabra duplicada"
    ):
        agente.validar_resultado(
            resultado,
            analisis,
            solicitud,
            candidatos
        )


def test_palabra_ajena_a_conceptos():

    agente = AgenteConstructorConceptos(
        servicio_ia=ServicioIASimulado()
    )

    analisis = crear_analisis()
    solicitud = crear_solicitud()

    candidatos = agente.filtrar_conceptos(
        analisis,
        solicitud
    )

    resultado = agente.servicio_ia.generar_estructurado(
        "",
        ResultadoConceptos
    )

    resultado.terminos[0].palabra = "AVION"

    with pytest.raises(
        ValueError,
        match="Palabra ajena a los conceptos"
    ):
        agente.validar_resultado(
            resultado,
            analisis,
            solicitud,
            candidatos
        )


def test_cantidad_incorrecta():

    agente = AgenteConstructorConceptos(
        servicio_ia=ServicioIASimulado()
    )

    analisis = crear_analisis()
    solicitud = crear_solicitud()

    candidatos = agente.filtrar_conceptos(
        analisis,
        solicitud
    )

    resultado = agente.servicio_ia.generar_estructurado(
        "",
        ResultadoConceptos
    )

    resultado.terminos.pop()

    with pytest.raises(
        ValueError,
        match="La IA no generó la cantidad solicitada"
    ):
        agente.validar_resultado(
            resultado,
            analisis,
            solicitud,
            candidatos
        )