
import pytest

from agentes.coordinador import AgenteCoordinador
from modelos.contratos import ResultadoWord


def crear_coordinador():

    return AgenteCoordinador(
        analizador=None,
        constructor_conceptos=None,
        generador_crucigrama=None,
        generador_word=None
    )


def test_ejecucion_exitosa():

    coordinador = crear_coordinador()
    registros = []

    def agente_simulado():
        return {
            "nombre_archivo": "crucigrama.docx",
            "ruta_archivo": "salidas/crucigrama.docx"
        }

    resultado = coordinador.ejecutar_agente(
        "Agente de prueba",
        agente_simulado,
        ResultadoWord,
        registros
    )

    assert resultado.nombre_archivo == "crucigrama.docx"
    assert registros[0].estado == "exitoso"


def test_salida_invalida():

    coordinador = crear_coordinador()
    registros = []

    def agente_simulado():
        return {}

    with pytest.raises(RuntimeError):

        coordinador.ejecutar_agente(
            "Agente de prueba",
            agente_simulado,
            ResultadoWord,
            registros
        )

    assert registros[0].estado == "error"


def test_error_del_agente():

    coordinador = crear_coordinador()
    registros = []

    def agente_simulado():
        raise ValueError("Error de prueba")

    with pytest.raises(RuntimeError):

        coordinador.ejecutar_agente(
            "Agente de prueba",
            agente_simulado,
            ResultadoWord,
            registros
        )

    assert registros[0].estado == "error"
    assert registros[0].mensaje == "Error de prueba"
