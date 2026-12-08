"""
Proyecto: CrucigramIA
Archivo: crucigrama.py
Responsabilidad: Construir la cuadrícula,
ubicar las palabras y asignar su numeración.
"""

import random

from modelos.contratos import (
    ResultadoConceptos,
    SolicitudCrucigrama,
    ResultadoCrucigrama,
    PalabraUbicada,
    Orientacion,
    REGLAS_DIFICULTAD
)

from servicios.normalizador import Normalizador
from servicios.registro import obtener_logger


class AgenteGeneradorCrucigrama:

    def __init__(self):

        self.logger = obtener_logger()
        self.max_intentos = 100

    def obtener_direccion(self, orientacion):

        if orientacion == Orientacion.HORIZONTAL:
            return 0, 1

        return 1, 0

    def puede_ubicar(
        self,
        palabra,
        fila,
        columna,
        orientacion,
        tablero,
        ocupaciones
    ):

        df, dc = self.obtener_direccion(orientacion)

        anterior = (fila - df, columna - dc)

        posterior = (
            fila + df * len(palabra),
            columna + dc * len(palabra)
        )

        if anterior in tablero or posterior in tablero:
            return False

        cruces = 0

        for i, letra in enumerate(palabra):

            f = fila + df * i
            c = columna + dc * i

            posicion = (f, c)

            if posicion in tablero:

                if tablero[posicion] != letra:
                    return False

                if orientacion in ocupaciones[posicion]:
                    return False

                cruces += 1

            else:

                if orientacion == Orientacion.HORIZONTAL:

                    vecinos = [
                        (f - 1, c),
                        (f + 1, c)
                    ]

                else:

                    vecinos = [
                        (f, c - 1),
                        (f, c + 1)
                    ]

                if any(
                    vecino in tablero
                    for vecino in vecinos
                ):
                    return False

        return not tablero or cruces > 0

    def ubicar_palabra(
        self,
        termino,
        fila,
        columna,
        orientacion,
        tablero,
        ocupaciones,
        ubicadas
    ):

        df, dc = self.obtener_direccion(orientacion)

        for i, letra in enumerate(termino.palabra):

            posicion = (
                fila + df * i,
                columna + dc * i
            )

            tablero[posicion] = letra

            ocupaciones.setdefault(
                posicion, set()
            ).add(orientacion)

        ubicadas.append({
            "palabra": termino.palabra,
            "definicion": termino.definicion,
            "fila": fila,
            "columna": columna,
            "orientacion": orientacion
        })

    def buscar_posiciones(
        self,
        palabra,
        tablero,
        ocupaciones
    ):

        posiciones = set()

        for (fila, columna), letra in tablero.items():

            for indice, caracter in enumerate(palabra):

                if letra != caracter:
                    continue

                opciones = [
                    (
                        fila,
                        columna - indice,
                        Orientacion.HORIZONTAL
                    ),
                    (
                        fila - indice,
                        columna,
                        Orientacion.VERTICAL
                    )
                ]

                for f, c, orientacion in opciones:

                    if self.puede_ubicar(
                        palabra,
                        f,
                        c,
                        orientacion,
                        tablero,
                        ocupaciones
                    ):

                        posiciones.add(
                            (f, c, orientacion)
                        )

        return sorted(
            posiciones,
            key=lambda p: (p[0], p[1], p[2].value)
        )

    def calcular_puntuacion(
        self,
        palabra,
        posicion,
        tablero
    ):

        fila, columna, orientacion = posicion

        df, dc = self.obtener_direccion(orientacion)

        nuevas = [
            (
                fila + df * i,
                columna + dc * i
            )
            for i in range(len(palabra))
        ]

        cruces = sum(
            posicion in tablero
            for posicion in nuevas
        )

        todas = list(tablero.keys()) + nuevas

        filas = [f for f, c in todas]
        columnas = [c for f, c in todas]

        alto = max(filas) - min(filas) + 1
        ancho = max(columnas) - min(columnas) + 1

        area = alto * ancho

        return cruces * 1000 - area

    def intentar_construccion(
        self,
        terminos,
        generador,
        intento
    ):

        tablero = {}
        ocupaciones = {}
        ubicadas = []

        pendientes = list(terminos)

        if intento == 0:

            pendientes.sort(
                key=lambda t: len(t.palabra),
                reverse=True
            )

        else:

            generador.shuffle(pendientes)

        primera = pendientes.pop(0)

        self.ubicar_palabra(
            primera,
            0,
            0,
            Orientacion.HORIZONTAL,
            tablero,
            ocupaciones,
            ubicadas
        )

        while pendientes:

            mejor_termino = None
            mejor_posicion = None
            mejor_puntuacion = float("-inf")

            for termino in pendientes:

                posiciones = self.buscar_posiciones(
                    termino.palabra,
                    tablero,
                    ocupaciones
                )

                generador.shuffle(posiciones)

                for posicion in posiciones:

                    puntuacion = self.calcular_puntuacion(
                        termino.palabra,
                        posicion,
                        tablero
                    )

                    if puntuacion > mejor_puntuacion:

                        mejor_puntuacion = puntuacion
                        mejor_termino = termino
                        mejor_posicion = posicion

            if mejor_termino is None:
                break

            fila, columna, orientacion = mejor_posicion

            self.ubicar_palabra(
                mejor_termino,
                fila,
                columna,
                orientacion,
                tablero,
                ocupaciones,
                ubicadas
            )

            pendientes.remove(mejor_termino)

        return tablero, ubicadas

    def construir_resultado(
        self,
        tematica,
        tablero,
        ubicadas
    ):

        fila_min = min(f for f, c in tablero)
        fila_max = max(f for f, c in tablero)

        columna_min = min(c for f, c in tablero)
        columna_max = max(c for f, c in tablero)

        filas = fila_max - fila_min + 1
        columnas = columna_max - columna_min + 1

        cuadricula = [
            ["#" for _ in range(columnas)]
            for _ in range(filas)
        ]

        for (fila, columna), letra in tablero.items():

            cuadricula[
                fila - fila_min
            ][
                columna - columna_min
            ] = letra

        inicios = sorted({
            (p["fila"], p["columna"])
            for p in ubicadas
        })

        numeracion = {
            posicion: numero
            for numero, posicion in enumerate(
                inicios, start=1
            )
        }

        palabras = []

        for palabra in ubicadas:

            posicion = (
                palabra["fila"],
                palabra["columna"]
            )

            palabras.append(
                PalabraUbicada(
                    numero=numeracion[posicion],
                    palabra=palabra["palabra"],
                    definicion=palabra["definicion"],
                    fila=palabra["fila"] - fila_min,
                    columna=(
                        palabra["columna"] - columna_min
                    ),
                    orientacion=palabra["orientacion"]
                )
            )

        palabras.sort(
            key=lambda p: (
                p.numero,
                p.orientacion.value
            )
        )

        return ResultadoCrucigrama(
            titulo=tematica,
            filas=filas,
            columnas=columnas,
            cuadricula=cuadricula,
            palabras=palabras
        )

    def ejecutar(
        self,
        conceptos: ResultadoConceptos,
        solicitud: SolicitudCrucigrama
    ) -> ResultadoCrucigrama:

        terminos = conceptos.terminos

        reglas = REGLAS_DIFICULTAD[
            solicitud.dificultad
        ]

        if len(terminos) != solicitud.cantidad_palabras:

            raise ValueError(
                "La cantidad de palabras no coincide "
                "con la solicitud."
            )

        utilizadas = set()

        for termino in terminos:

            palabra = termino.palabra

            if not Normalizador.es_palabra_valida(palabra):

                raise ValueError(
                    f"Palabra inválida: {palabra}"
                )

            if palabra in utilizadas:

                raise ValueError(
                    f"Palabra duplicada: {palabra}"
                )

            if not (
                reglas["longitud_min"]
                <= len(palabra)
                <= reglas["longitud_max"]
            ):

                raise ValueError(
                    f"Longitud incorrecta: {palabra}"
                )

            if termino.dificultad != solicitud.dificultad:

                raise ValueError(
                    f"Dificultad incorrecta: {palabra}"
                )

            utilizadas.add(palabra)

        self.logger.info(
            "Crucigrama | Construyendo cuadrícula"
        )

        generador = random.Random(42)

        mejor_cantidad = 0

        for intento in range(self.max_intentos):

            tablero, ubicadas = self.intentar_construccion(
                terminos,
                generador,
                intento
            )

            mejor_cantidad = max(
                mejor_cantidad,
                len(ubicadas)
            )

            if len(ubicadas) == len(terminos):

                resultado = self.construir_resultado(
                    conceptos.tematica,
                    tablero,
                    ubicadas
                )

                self.logger.info(
                    "Crucigrama | Intento exitoso: %s",
                    intento + 1
                )

                self.logger.info(
                    "Crucigrama | Palabras ubicadas: %s",
                    len(resultado.palabras)
                )

                self.logger.info(
                    "Crucigrama | Dimensiones: %sx%s",
                    resultado.filas,
                    resultado.columnas
                )

                return resultado

        raise ValueError(
            "No fue posible conectar todas las palabras. "
            f"Mejor resultado: {mejor_cantidad} "
            f"de {len(terminos)} palabras."
        )