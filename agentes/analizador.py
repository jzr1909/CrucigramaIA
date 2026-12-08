
"""
Proyecto: CrucigramIA
Archivo: analizador.py
Responsabilidad: Procesar las fuentes de información,
identificar la temática y extraer conceptos relevantes.
"""

from pathlib import Path

from modelos.contratos import (
    SolicitudCrucigrama,
    ResultadoAnalisis
)

from servicios.procesador_archivos import ProcesadorArchivos
from servicios.servicio_ia import ServicioIA
from servicios.registro import obtener_logger


class AgenteAnalizador:

    def __init__(self, servicio_ia=None):

        self.servicio_ia = (
            servicio_ia
            if servicio_ia is not None
            else ServicioIA()
        )

        self.procesador = ProcesadorArchivos()
        self.logger = obtener_logger()

        self.ruta_prompt = (
            Path(__file__).resolve().parents[1]
            / "prompts"
            / "analizador_v1.txt"
        )

    def cargar_prompt(self) -> str:

        return self.ruta_prompt.read_text(
            encoding="utf-8"
        )

    def ejecutar(
        self,
        solicitud: SolicitudCrucigrama
    ) -> ResultadoAnalisis:

        self.logger.info(
            "Analizador | Extrayendo texto del PDF"
        )

        texto_pdf = self.procesador.extraer_pdf(
            solicitud.archivo_pdf
        )

        self.logger.info(
            "Analizador | PDF procesado: %s caracteres",
            len(texto_pdf)
        )

        self.logger.info(
            "Analizador | Transcribiendo audio MP3"
        )

        texto_audio = self.servicio_ia.transcribir_audio(
            solicitud.archivo_mp3
        )

        texto_audio = self.procesador.limpiar_texto(
            texto_audio
        )

        if not texto_audio:
            raise ValueError(
                "La transcripción del audio está vacía."
            )

        self.logger.info(
            "Analizador | Audio procesado: %s caracteres",
            len(texto_audio)
        )

        prompt = self.cargar_prompt()

        prompt = prompt.replace(
            "{{TEXTO_PDF}}", texto_pdf
        ).replace(
            "{{TEXTO_AUDIO}}", texto_audio
        )

        self.logger.info(
            "Analizador | Analizando fuentes con Gemini"
        )

        resultado = self.servicio_ia.generar_estructurado(
            prompt,
            ResultadoAnalisis
        )

        self.logger.info(
            "Analizador | Temática: %s",
            resultado.tematica
        )

        self.logger.info(
            "Analizador | Conceptos identificados: %s",
            len(resultado.conceptos)
        )

        return resultado
