
"""
Proyecto: CrucigramIA
Archivo: registro.py
Responsabilidad: Registrar los eventos y errores
generados durante la ejecución del sistema.
"""

import logging
from pathlib import Path


RUTA_LOGS = Path(__file__).resolve().parents[1] / "logs"
RUTA_LOGS.mkdir(exist_ok=True)


def obtener_logger():

    logger = logging.getLogger("CrucigramIA")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    if not logger.handlers:

        formato = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(message)s"
        )

        archivo = logging.FileHandler(
            RUTA_LOGS / "ejecucion.log",
            encoding="utf-8"
        )

        consola = logging.StreamHandler()

        archivo.setFormatter(formato)
        consola.setFormatter(formato)

        logger.addHandler(archivo)
        logger.addHandler(consola)

    return logger
