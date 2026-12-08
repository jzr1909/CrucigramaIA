"""
Proyecto: CrucigramIA
Archivo: test_generador_word.py
Responsabilidad: Verificar la generación
y estructura del documento Word.
"""

from pathlib import Path

import pytest

from docx import Document
from docx.oxml.ns import qn

from agentes.crucigrama import (
    AgenteGeneradorCrucigrama
)

from agentes.generador_word import (
    AgenteGeneradorWord
)

from modelos.contratos import ResultadoWord

from tests.test_crucigrama import (
    crear_conceptos,
    crear_solicitud
)


@pytest.fixture
def crucigrama():

    return AgenteGeneradorCrucigrama().ejecutar(
        crear_conceptos(),
        crear_solicitud()
    )


@pytest.fixture
def resultado(tmp_path, crucigrama):

    agente = AgenteGeneradorWord(
        carpeta_salida=tmp_path
    )

    return agente.ejecutar(crucigrama)


@pytest.fixture
def documento(resultado):

    return Document(
        resultado.ruta_archivo
    )


def test_generacion_exitosa(resultado):

    assert isinstance(
        resultado,
        ResultadoWord
    )


def test_archivo_existente(resultado):

    ruta = Path(resultado.ruta_archivo)

    assert ruta.exists()
    assert ruta.is_file()
    assert ruta.suffix == ".docx"
    assert ruta.stat().st_size > 0


def test_titulo_documento(documento):

    textos = [
        parrafo.text
        for parrafo in documento.paragraphs
    ]

    assert "CRUCIGRAMIA" in textos
    assert "Arquitectura de software" in textos


def test_titulo_solucion(documento):

    textos = [
        parrafo.text
        for parrafo in documento.paragraphs
    ]

    assert "SOLUCIÓN" in textos


def test_salto_pagina(documento):

    saltos = [
        elemento
        for elemento in documento.element.body.iter(
            qn("w:br")
        )
        if elemento.get(qn("w:type")) == "page"
    ]

    assert len(saltos) == 1


def test_estructura_tablas(documento):

    assert len(documento.tables) == 3


def test_dimensiones_cuadriculas(
    documento,
    crucigrama
):

    tablas = [
        documento.tables[0],
        documento.tables[2]
    ]

    for tabla in tablas:

        assert len(tabla.rows) == crucigrama.filas

        assert (
            len(tabla.columns)
            == crucigrama.columnas
        )


def test_cuadricula_sin_respuestas(documento):

    tabla = documento.tables[0]

    for fila in tabla.rows:

        for celda in fila.cells:

            texto = celda.text.strip()

            assert texto == "" or texto.isdigit()


def test_cuadricula_solucion(
    documento,
    crucigrama
):

    tabla = documento.tables[2]

    for f in range(crucigrama.filas):

        for c in range(crucigrama.columnas):

            letra = crucigrama.cuadricula[f][c]

            texto = tabla.cell(f, c).text.strip()

            if letra == "#":

                assert texto == ""

            else:

                assert texto.splitlines()[-1] == letra


def test_pistas_conservadas(
    documento,
    crucigrama
):

    tabla = documento.tables[1]

    contenido = "\n".join(
        celda.text
        for fila in tabla.rows
        for celda in fila.cells
    )

    assert "Horizontales" in contenido
    assert "Verticales" in contenido

    for palabra in crucigrama.palabras:

        assert palabra.definicion in contenido


def test_archivos_no_sobrescritos(
    tmp_path,
    crucigrama
):

    agente = AgenteGeneradorWord(
        carpeta_salida=tmp_path
    )

    primero = agente.ejecutar(crucigrama)
    segundo = agente.ejecutar(crucigrama)

    assert (
        primero.nombre_archivo
        != segundo.nombre_archivo
    )

    assert Path(
        primero.ruta_archivo
    ).exists()

    assert Path(
        segundo.ruta_archivo
    ).exists()