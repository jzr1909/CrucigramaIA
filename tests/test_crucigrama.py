"""
Proyecto: CrucigramIA
Archivo: test_crucigrama.py
Responsabilidad: Verificar la construcción,
numeración y consistencia del crucigrama.
"""

import pytest

from agentes.crucigrama import AgenteGeneradorCrucigrama

from modelos.contratos import (
    ResultadoConceptos,
    ResultadoCrucigrama,
    SolicitudCrucigrama,
    Orientacion
)


DATOS = [
    ("MODULO", "Agrupa responsabilidades."),
    ("CAPA", "Separa funciones del sistema."),
    ("CLIENTE", "Solicita recursos."),
    ("RUTA", "Identifica un recurso."),
    ("SESION", "Conserva el contexto."),
    ("CACHE", "Almacena información temporal."),
    ("ENTIDAD", "Representa un objeto del dominio."),
    ("CIFRADO", "Protege información.")
]


def crear_solicitud():

    return SolicitudCrucigrama(
        archivo_pdf="insumos/documento.pdf",
        archivo_mp3="insumos/audio.mp3",
        cantidad_palabras=8,
        dificultad="basico"
    )


def crear_conceptos():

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


@pytest.fixture
def resultado():

    agente = AgenteGeneradorCrucigrama()

    return agente.ejecutar(
        crear_conceptos(),
        crear_solicitud()
    )


def obtener_celdas(palabra):

    celdas = {}

    for i, letra in enumerate(palabra.palabra):

        fila = palabra.fila
        columna = palabra.columna

        if palabra.orientacion == Orientacion.HORIZONTAL:
            columna += i

        else:
            fila += i

        celdas[(fila, columna)] = letra

    return celdas


def test_generacion_exitosa(resultado):

    assert isinstance(
        resultado,
        ResultadoCrucigrama
    )


def test_cantidad_palabras(resultado):

    assert len(resultado.palabras) == 8

    assert {
        p.palabra for p in resultado.palabras
    } == {
        palabra for palabra, definicion in DATOS
    }


def test_dimensiones(resultado):

    assert resultado.filas > 0
    assert resultado.columnas > 0

    assert len(
        resultado.cuadricula
    ) == resultado.filas

    for fila in resultado.cuadricula:

        assert len(fila) == resultado.columnas


def test_letras_correctas(resultado):

    for palabra in resultado.palabras:

        for (fila, columna), letra in (
            obtener_celdas(palabra).items()
        ):

            assert 0 <= fila < resultado.filas
            assert 0 <= columna < resultado.columnas

            assert (
                resultado.cuadricula[fila][columna]
                == letra
            )


def test_casillas_bloqueadas(resultado):

    assert any(
        "#" in fila
        for fila in resultado.cuadricula
    )


def test_palabras_conectadas(resultado):

    palabras = resultado.palabras

    celdas = [
        obtener_celdas(palabra)
        for palabra in palabras
    ]

    visitadas = {0}
    pendientes = [0]

    while pendientes:

        actual = pendientes.pop()

        for i in range(len(palabras)):

            if i in visitadas:
                continue

            if set(celdas[actual]) & set(celdas[i]):

                visitadas.add(i)
                pendientes.append(i)

    assert len(visitadas) == len(palabras)


def test_cruces_validos(resultado):

    palabras = resultado.palabras

    for i, primera in enumerate(palabras):

        for segunda in palabras[i + 1:]:

            celdas_a = obtener_celdas(primera)
            celdas_b = obtener_celdas(segunda)

            comunes = set(celdas_a) & set(celdas_b)

            if comunes:

                assert (
                    primera.orientacion
                    != segunda.orientacion
                )

                assert len(comunes) == 1

                for posicion in comunes:

                    assert (
                        celdas_a[posicion]
                        == celdas_b[posicion]
                    )


def test_numeracion(resultado):

    inicios = sorted({
        (p.fila, p.columna)
        for p in resultado.palabras
    })

    esperados = {
        posicion: numero
        for numero, posicion in enumerate(
            inicios, start=1
        )
    }

    for palabra in resultado.palabras:

        assert palabra.numero == esperados[
            (palabra.fila, palabra.columna)
        ]


def test_definiciones_conservadas(resultado):

    definiciones = dict(DATOS)

    for palabra in resultado.palabras:

        assert (
            palabra.definicion
            == definiciones[palabra.palabra]
        )


def test_cantidad_incorrecta():

    agente = AgenteGeneradorCrucigrama()

    conceptos = crear_conceptos()
    conceptos.terminos.pop()

    with pytest.raises(
        ValueError,
        match="La cantidad de palabras no coincide"
    ):

        agente.ejecutar(
            conceptos,
            crear_solicitud()
        )


def test_palabras_sin_conexion():

    agente = AgenteGeneradorCrucigrama()

    conceptos = crear_conceptos()

    palabras = [
        "AAA",
        "BBB",
        "CCC",
        "DDD",
        "EEE",
        "FFF",
        "GGG",
        "HHH"
    ]

    for termino, palabra in zip(
        conceptos.terminos,
        palabras
    ):

        termino.palabra = palabra

    with pytest.raises(
        ValueError,
        match="No fue posible conectar"
    ):

        agente.ejecutar(
            conceptos,
            crear_solicitud()
        )