
"""
Proyecto: CrucigramIA
Archivo: coordinador.py
Responsabilidad: Orquestar la ejecución de los
agentes y validar sus resultados.
"""

from time import perf_counter

from modelos.contratos import (
    SolicitudCrucigrama,
    ResultadoAnalisis,
    ResultadoConceptos,
    ResultadoCrucigrama,
    ResultadoWord,
    RegistroAgente,
    ResultadoFinal
)

from servicios.registro import obtener_logger


class AgenteCoordinador:

    def __init__(
        self,
        analizador,
        constructor_conceptos,
        generador_crucigrama,
        generador_word
    ):

        self.analizador = analizador
        self.constructor_conceptos = constructor_conceptos
        self.generador_crucigrama = generador_crucigrama
        self.generador_word = generador_word

        self.logger = obtener_logger()

    def ejecutar_agente(
        self,
        nombre,
        funcion,
        modelo_salida,
        registros,
        *args
    ):

        inicio = perf_counter()

        self.logger.info(
            "%s | Iniciando ejecución", nombre
        )

        self.logger.info(
            "%s | Entradas: %s",
            nombre,
            [type(arg).__name__ for arg in args]
        )

        try:

            resultado = funcion(*args)

            resultado = modelo_salida.model_validate(
                resultado
            )

            duracion = perf_counter() - inicio

            registros.append(
                RegistroAgente(
                    agente=nombre,
                    estado="exitoso",
                    mensaje="Ejecución completada",
                    duracion_segundos=duracion
                )
            )

            self.logger.info(
                "%s | Salida: %s | Tiempo: %.2f segundos",
                nombre,
                type(resultado).__name__,
                duracion
            )

            return resultado

        except Exception as error:

            duracion = perf_counter() - inicio

            registros.append(
                RegistroAgente(
                    agente=nombre,
                    estado="error",
                    mensaje=str(error),
                    duracion_segundos=duracion
                )
            )

            self.logger.exception(
                "%s | Error durante la ejecución",
                nombre
            )

            raise RuntimeError(
                f"Error en {nombre}: {error}"
            ) from error

    def ejecutar(self, solicitud: SolicitudCrucigrama):

        registros = []

        solicitud = SolicitudCrucigrama.model_validate(
            solicitud
        )

        self.logger.info(
            "Coordinador | Iniciando generación"
        )

        # Agente 1: analizar PDF y MP3
        analisis = self.ejecutar_agente(
            "Agente 1 - Analizador",
            self.analizador.ejecutar,
            ResultadoAnalisis,
            registros,
            solicitud
        )

        # Agente 2: seleccionar términos
        conceptos = self.ejecutar_agente(
            "Agente 2 - Constructor de conceptos",
            self.constructor_conceptos.ejecutar,
            ResultadoConceptos,
            registros,
            analisis,
            solicitud
        )

        # Agente 3: construir el crucigrama
        crucigrama = self.ejecutar_agente(
            "Agente 3 - Generador de crucigramas",
            self.generador_crucigrama.ejecutar,
            ResultadoCrucigrama,
            registros,
            conceptos,
            solicitud
        )

        # Agente 4: generar documento Word
        documento = self.ejecutar_agente(
            "Agente 4 - Generador de Word",
            self.generador_word.ejecutar,
            ResultadoWord,
            registros,
            crucigrama
        )

        self.logger.info(
            "Coordinador | Generación finalizada"
        )

        return ResultadoFinal(
            documento=documento,
            registros=registros
        )
