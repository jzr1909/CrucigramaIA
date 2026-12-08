"""
Proyecto: CrucigramIA
Archivo: test_api.py
Responsabilidad: Verificar los endpoints
sin depender de servicios externos.
"""

from fastapi.testclient import TestClient

from main import app

from modelos.contratos import (
    ResultadoFinal,
    ResultadoWord,
    RegistroAgente
)


cliente = TestClient(app)


def test_estado():

    respuesta = cliente.get("/api/estado")

    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "activo"


def test_dificultades():

    respuesta = cliente.get("/api/dificultades")

    assert respuesta.status_code == 200

    datos = respuesta.json()

    assert datos["basico"]["cantidad_min"] == 8
    assert datos["medio"]["cantidad_min"] == 12
    assert datos["avanzado"]["cantidad_max"] == 25


def test_pagina_inicio():

    respuesta = cliente.get("/")

    assert respuesta.status_code == 200
    assert "CrucigramIA" in respuesta.text


def test_archivos_obligatorios():

    respuesta = cliente.post(
        "/api/crucigramas"
    )

    assert respuesta.status_code == 422


def test_extension_incorrecta():

    respuesta = cliente.post(
        "/api/crucigramas",
        files={
            "pdf": ("archivo.txt", b"contenido"),
            "mp3": ("audio.mp3", b"audio")
        },
        data={
            "cantidad_palabras": 8,
            "dificultad": "basico"
        }
    )

    assert respuesta.status_code == 400


def test_cantidad_incorrecta():

    respuesta = cliente.post(
        "/api/crucigramas",
        files={
            "pdf": ("archivo.pdf", b"contenido"),
            "mp3": ("audio.mp3", b"audio")
        },
        data={
            "cantidad_palabras": 25,
            "dificultad": "basico"
        }
    )

    assert respuesta.status_code == 422


def test_archivo_vacio():

    respuesta = cliente.post(
        "/api/crucigramas",
        files={
            "pdf": ("archivo.pdf", b""),
            "mp3": ("audio.mp3", b"audio")
        },
        data={
            "cantidad_palabras": 8,
            "dificultad": "basico"
        }
    )

    assert respuesta.status_code == 400


def test_documento_inexistente():

    respuesta = cliente.get(
        "/api/descargas/crucigrama_000000000000.docx"
    )

    assert respuesta.status_code == 404


def test_nombre_descarga_invalido():

    respuesta = cliente.get(
        "/api/descargas/archivo.txt"
    )

    assert respuesta.status_code == 400


def test_generacion_simulada(monkeypatch):

    class CoordinadorSimulado:

        def ejecutar(self, solicitud):

            assert solicitud.cantidad_palabras == 8

            return ResultadoFinal(
                documento=ResultadoWord(
                    nombre_archivo=(
                        "crucigrama_123456abcdef.docx"
                    ),
                    ruta_archivo=(
                        "salidas/crucigrama_123456abcdef.docx"
                    )
                ),
                registros=[
                    RegistroAgente(
                        agente="Simulado",
                        estado="exitoso",
                        mensaje="Proceso correcto",
                        duracion_segundos=0.1
                    )
                ]
            )

    monkeypatch.setattr(
        "main.crear_coordinador",
        lambda: CoordinadorSimulado()
    )

    respuesta = cliente.post(
        "/api/crucigramas",
        files={
            "pdf": ("archivo.pdf", b"contenido"),
            "mp3": ("audio.mp3", b"audio")
        },
        data={
            "cantidad_palabras": 8,
            "dificultad": "basico"
        }
    )

    assert respuesta.status_code == 201

    datos = respuesta.json()

    assert datos["nombre_archivo"] == (
        "crucigrama_123456abcdef.docx"
    )

    assert len(datos["registros"]) == 1