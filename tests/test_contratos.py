
import pytest
from pydantic import ValidationError

from modelos.contratos import (
    SolicitudCrucigrama,
    Dificultad
)


def test_solicitud_valida():
    solicitud = SolicitudCrucigrama(
        archivo_pdf="documento.pdf",
        archivo_mp3="podcast.mp3",
        cantidad_palabras=10,
        dificultad=Dificultad.BASICO
    )

    assert solicitud.cantidad_palabras == 10
    assert solicitud.dificultad == Dificultad.BASICO


def test_cantidad_incorrecta():
    with pytest.raises(ValidationError):
        SolicitudCrucigrama(
            archivo_pdf="documento.pdf",
            archivo_mp3="podcast.mp3",
            cantidad_palabras=20,
            dificultad=Dificultad.BASICO
        )


def test_pdf_invalido():
    with pytest.raises(ValidationError):
        SolicitudCrucigrama(
            archivo_pdf="documento.txt",
            archivo_mp3="podcast.mp3",
            cantidad_palabras=10,
            dificultad=Dificultad.BASICO
        )


def test_mp3_invalido():
    with pytest.raises(ValidationError):
        SolicitudCrucigrama(
            archivo_pdf="documento.pdf",
            archivo_mp3="podcast.wav",
            cantidad_palabras=10,
            dificultad=Dificultad.BASICO
        )
