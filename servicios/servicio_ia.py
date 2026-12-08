"""
Proyecto: CrucigramIA
Archivo: servicio_ia.py
Responsabilidad: Gestionar las operaciones de IA mediante Gemini.
"""

import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types, errors

from servicios.registro import obtener_logger
from servicios.procesador_archivos import ProcesadorArchivos

load_dotenv()


class ServicioIA:

    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("No se ha configurado GEMINI_API_KEY.")

        self.modelo = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
        self.cliente = genai.Client(api_key=api_key)
        self.logger = obtener_logger()

    def generar_con_reintentos(self, **parametros):
        max_intentos = 4

        for intento in range(1, max_intentos + 1):
            try:
                return self.cliente.models.generate_content(**parametros)

            except errors.ServerError as error:
                if error.code not in (500, 502, 503, 504):
                    raise

                if intento == max_intentos:
                    self.logger.error("Gemini | Servicio no disponible.")
                    raise RuntimeError("Gemini no está disponible temporalmente.") from error

                espera = 5 * (2 ** (intento - 1))

                self.logger.warning(
                    "Gemini | Error %s | Intento %s/%s | Reintentando en %s segundos.",
                    error.code,
                    intento,
                    max_intentos,
                    espera
                )

                time.sleep(espera)

    def generar_texto(self, prompt: str) -> str:
        respuesta = self.generar_con_reintentos(
            model=self.modelo,
            contents=prompt
        )

        if not respuesta.text:
            raise ValueError("La IA no generó contenido.")

        return respuesta.text

    def transcribir_audio(self, ruta: str) -> str:
        archivo = ProcesadorArchivos.validar_archivo(ruta, ".mp3")

        if archivo.stat().st_size > 10 * 1024 * 1024:
            raise ValueError("El audio no debe superar los 10 MB.")

        audio = types.Part.from_bytes(
            data=archivo.read_bytes(),
            mime_type="audio/mpeg"
        )

        prompt = (
            "Transcribe fielmente este audio en español. "
            "No resumas ni agregues información. "
            "Marca los fragmentos que no se entiendan como [inaudible]. "
            "Devuelve únicamente la transcripción."
        )

        respuesta = self.generar_con_reintentos(
            model=self.modelo,
            contents=[prompt, audio]
        )

        if not respuesta.text:
            raise ValueError("No fue posible transcribir el audio.")

        return respuesta.text

    def generar_estructurado(self, prompt, modelo_salida):
        respuesta = self.generar_con_reintentos(
            model=self.modelo,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=modelo_salida
            )
        )

        if not respuesta.text:
            raise ValueError("La IA no generó una respuesta estructurada.")

        return modelo_salida.model_validate_json(respuesta.text)


if __name__ == "__main__":
    servicio = ServicioIA()
    resultado = servicio.generar_texto("Responde únicamente: Conexion exitosa.")
    print(resultado)