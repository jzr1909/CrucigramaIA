"""
Proyecto: CrucigramIA
Archivo: test_analizador.py
Responsabilidad: Verificar el funcionamiento
del agente analizador mediante pruebas automatizadas.
"""

import pytest

from agentes.analizador import AgenteAnalizador
from modelos.contratos import SolicitudCrucigrama, ResultadoAnalisis


class ServicioIASimulado:

    def transcribir_audio(self, ruta):
        return "La modularidad organiza el software."

    def generar_estructurado(self, prompt, modelo_salida):

        assert "arquitectura" in prompt.lower()
        assert "modularidad" in prompt.lower()

        return modelo_salida.model_validate({
            "tematica": "Arquitectura de software",
            "resumen": "Organización del software.",
            "conceptos": [
                {
                    "termino": "Modularidad",
                    "descripcion": "División del software en módulos.",
                    "fuente": "MP3"
                }
            ]
        })


def crear_solicitud():

    return SolicitudCrucigrama(
        archivo_pdf="insumos/documento.pdf",
        archivo_mp3="insumos/audio.mp3",
        cantidad_palabras=10,
        dificultad="basico"
    )


def test_analisis_exitoso(monkeypatch):

    agente = AgenteAnalizador(
        servicio_ia=ServicioIASimulado()
    )

    monkeypatch.setattr(
        agente.procesador,
        "extraer_pdf",
        lambda ruta: "La arquitectura organiza los componentes."
    )

    resultado = agente.ejecutar(crear_solicitud())

    assert isinstance(resultado, ResultadoAnalisis)
    assert resultado.tematica == "Arquitectura de software"
    assert len(resultado.conceptos) == 1
    assert resultado.conceptos[0].termino == "Modularidad"


def test_pdf_inexistente(tmp_path):

    agente = AgenteAnalizador(
        servicio_ia=ServicioIASimulado()
    )

    solicitud = crear_solicitud()
    solicitud.archivo_pdf = str(tmp_path / "inexistente.pdf")

    with pytest.raises(FileNotFoundError):
        agente.ejecutar(solicitud)


def test_transcripcion_vacia(monkeypatch):

    agente = AgenteAnalizador(
        servicio_ia=ServicioIASimulado()
    )

    monkeypatch.setattr(
        agente.procesador,
        "extraer_pdf",
        lambda ruta: "Contenido sobre arquitectura."
    )

    monkeypatch.setattr(
        agente.servicio_ia,
        "transcribir_audio",
        lambda ruta: ""
    )

    with pytest.raises(
        ValueError,
        match="La transcripción del audio está vacía"
    ):
        agente.ejecutar(crear_solicitud())