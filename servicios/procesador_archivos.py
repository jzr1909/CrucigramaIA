
"""
Proyecto: CrucigramIA
Archivo: procesador_archivos.py
Responsabilidad: Extraer y limpiar la información
de los archivos utilizados por el sistema.
"""

import re
import unicodedata

from pathlib import Path
from pypdf import PdfReader


class ProcesadorArchivos:

    @staticmethod
    def validar_archivo(ruta: str, extension: str):

        archivo = Path(ruta)

        if not archivo.is_file():
            raise FileNotFoundError(
                f"No se encontró el archivo: {archivo.name}"
            )

        if archivo.suffix.lower() != extension:
            raise ValueError(
                f"El archivo debe tener extensión {extension}."
            )

        if archivo.stat().st_size == 0:
            raise ValueError("El archivo está vacío.")

        return archivo

    @staticmethod
    def limpiar_texto(texto: str) -> str:

        texto = unicodedata.normalize("NFC", texto)

        texto = re.sub(r"\s+", " ", texto)

        return texto.strip()

    def extraer_pdf(self, ruta: str) -> str:

        archivo = self.validar_archivo(ruta, ".pdf")

        lector = PdfReader(archivo)

        paginas = []

        for pagina in lector.pages:

            contenido = pagina.extract_text() or ""

            if contenido.strip():
                paginas.append(contenido)

        texto = self.limpiar_texto(
            " ".join(paginas)
        )

        if not texto:
            raise ValueError(
                "No se encontró texto extraíble en el PDF."
            )

        return texto
