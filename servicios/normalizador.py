"""
Proyecto: CrucigramIA
Archivo: normalizador.py
Responsabilidad: Normalizar y validar palabras
para la construcción del crucigrama.
"""

import re
import unicodedata


class Normalizador:

    @staticmethod
    def normalizar_palabra(palabra: str) -> str:

        palabra = palabra.strip().upper()
        palabra = unicodedata.normalize("NFC", palabra)

        caracteres = []

        for caracter in palabra:

            if caracter == "Ñ":
                caracteres.append(caracter)
                continue

            descompuesto = unicodedata.normalize(
                "NFD", caracter
            )

            limpio = "".join(
                letra for letra in descompuesto
                if unicodedata.category(letra) != "Mn"
            )

            caracteres.append(limpio)

        return "".join(caracteres)

    @staticmethod
    def es_palabra_valida(palabra: str) -> bool:

        return bool(
            re.fullmatch(r"[A-ZÑ]+", palabra)
        )