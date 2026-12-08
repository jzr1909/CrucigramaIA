"""
Proyecto: CrucigramIA
Archivo: conceptos.py
Responsabilidad: Seleccionar palabras y generar
definiciones según la dificultad solicitada.
"""

import json
import re

from pathlib import Path

from modelos.contratos import (
    SolicitudCrucigrama,
    ResultadoAnalisis,
    ResultadoConceptos,
    REGLAS_DIFICULTAD
)

from servicios.servicio_ia import ServicioIA
from servicios.normalizador import Normalizador
from servicios.registro import obtener_logger


class AgenteConstructorConceptos:

    def __init__(self, servicio_ia=None):

        self.servicio_ia = (
            servicio_ia
            if servicio_ia is not None
            else ServicioIA()
        )

        self.logger = obtener_logger()

        self.ruta_prompt = (
            Path(__file__).resolve().parents[1]
            / "prompts"
            / "conceptos_v1.txt"
        )

    def filtrar_conceptos(self, analisis, solicitud):

        reglas = REGLAS_DIFICULTAD[solicitud.dificultad]

        candidatos = {}

        for concepto in analisis.conceptos:

            palabra = Normalizador.normalizar_palabra(
                concepto.termino
            )

            if not Normalizador.es_palabra_valida(palabra):
                continue

            if not (
                reglas["longitud_min"]
                <= len(palabra)
                <= reglas["longitud_max"]
            ):
                continue

            if palabra in candidatos:
                continue

            candidatos[palabra] = {
                "palabra": palabra,
                "descripcion": concepto.descripcion,
                "fuente": concepto.fuente
            }

        return candidatos

    def construir_prompt(
        self, analisis, solicitud, candidatos
    ):

        reglas = REGLAS_DIFICULTAD[solicitud.dificultad]

        prompt = self.ruta_prompt.read_text(
            encoding="utf-8"
        )

        reemplazos = {
            "{{TEMATICA}}": analisis.tematica,
            "{{RESUMEN}}": analisis.resumen,
            "{{CONCEPTOS}}": json.dumps(
                list(candidatos.values()),
                ensure_ascii=False,
                indent=2
            ),
            "{{CANTIDAD}}": str(
                solicitud.cantidad_palabras
            ),
            "{{DIFICULTAD}}": solicitud.dificultad.value,
            "{{LONGITUD_MIN}}": str(
                reglas["longitud_min"]
            ),
            "{{LONGITUD_MAX}}": str(
                reglas["longitud_max"]
            )
        }

        return re.sub(
            r"\{\{[A-Z_]+\}\}",
            lambda coincidencia: reemplazos.get(
                coincidencia.group(),
                coincidencia.group()
            ),
            prompt
        )

    def validar_resultado(
        self, resultado, analisis, solicitud, candidatos
    ):

        reglas = REGLAS_DIFICULTAD[solicitud.dificultad]

        if resultado.tematica != analisis.tematica:
            raise ValueError(
                "La temática del resultado fue modificada."
            )

        if len(resultado.terminos) != solicitud.cantidad_palabras:
            raise ValueError(
                "La IA no generó la cantidad solicitada."
            )

        palabras_utilizadas = set()

        for termino in resultado.terminos:

            palabra = Normalizador.normalizar_palabra(
                termino.palabra
            )

            if not Normalizador.es_palabra_valida(palabra):
                raise ValueError(
                    f"Palabra inválida: {palabra}"
                )

            if not (
                reglas["longitud_min"]
                <= len(palabra)
                <= reglas["longitud_max"]
            ):
                raise ValueError(
                    f"Longitud incorrecta: {palabra}"
                )

            if palabra not in candidatos:
                raise ValueError(
                    f"Palabra ajena a los conceptos: {palabra}"
                )

            if palabra in palabras_utilizadas:
                raise ValueError(
                    f"Palabra duplicada: {palabra}"
                )

            if termino.dificultad != solicitud.dificultad:
                raise ValueError(
                    f"Dificultad incorrecta: {palabra}"
                )

            definicion = termino.definicion.strip()

            if not definicion:
                raise ValueError(
                    f"Definición vacía: {palabra}"
                )

            definicion_normalizada = (
                Normalizador.normalizar_palabra(definicion)
            )

            if re.search(
                rf"\b{re.escape(palabra)}\b",
                definicion_normalizada
            ):
                raise ValueError(
                    f"La definición contiene la respuesta: {palabra}"
                )

            termino.palabra = palabra
            termino.definicion = definicion

            palabras_utilizadas.add(palabra)

        return resultado

    def ejecutar(
        self,
        analisis: ResultadoAnalisis,
        solicitud: SolicitudCrucigrama
    ) -> ResultadoConceptos:

        self.logger.info(
            "Constructor | Filtrando conceptos disponibles"
        )

        candidatos = self.filtrar_conceptos(
            analisis,
            solicitud
        )

        self.logger.info(
            "Constructor | Conceptos válidos: %s",
            len(candidatos)
        )

        if len(candidatos) < solicitud.cantidad_palabras:

            raise ValueError(
                "Conceptos insuficientes. "
                f"Solicitados: {solicitud.cantidad_palabras}. "
                f"Disponibles: {len(candidatos)}."
            )

        prompt = self.construir_prompt(
            analisis,
            solicitud,
            candidatos
        )

        self.logger.info(
            "Constructor | Generando definiciones con Gemini"
        )

        resultado = self.servicio_ia.generar_estructurado(
            prompt,
            ResultadoConceptos
        )

        resultado = self.validar_resultado(
            resultado,
            analisis,
            solicitud,
            candidatos
        )

        self.logger.info(
            "Constructor | Palabras seleccionadas: %s",
            len(resultado.terminos)
        )

        self.logger.info(
            "Constructor | Dificultad: %s",
            solicitud.dificultad.value
        )

        return resultado