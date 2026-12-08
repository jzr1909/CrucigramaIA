"""
Proyecto: CrucigramIA
Archivo: generador_word.py
Responsabilidad: Generar un documento Word
con el crucigrama y su solución.
"""

from pathlib import Path
from uuid import uuid4

from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import (
    WD_TABLE_ALIGNMENT,
    WD_CELL_VERTICAL_ALIGNMENT,
    WD_ROW_HEIGHT_RULE
)
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

from modelos.contratos import (
    ResultadoCrucigrama,
    ResultadoWord,
    Orientacion
)

from servicios.registro import obtener_logger


class AgenteGeneradorWord:

    def __init__(self, carpeta_salida="salidas"):

        self.carpeta_salida = Path(carpeta_salida)

        self.carpeta_salida.mkdir(
            parents=True,
            exist_ok=True
        )

        self.logger = obtener_logger()

    def configurar_documento(self, documento):

        seccion = documento.sections[0]

        seccion.page_width = Cm(21)
        seccion.page_height = Cm(29.7)

        seccion.top_margin = Cm(1.5)
        seccion.bottom_margin = Cm(1.5)
        seccion.left_margin = Cm(1.5)
        seccion.right_margin = Cm(1.5)

        estilo = documento.styles["Normal"]

        estilo.font.name = "Arial"
        estilo.font.size = Pt(10)

        estilo.paragraph_format.space_before = Pt(0)
        estilo.paragraph_format.space_after = Pt(0)
        estilo.paragraph_format.line_spacing = 1

    def agregar_titulo(
        self,
        documento,
        titulo,
        subtitulo
    ):

        parrafo = documento.add_paragraph()

        parrafo.alignment = (
            WD_ALIGN_PARAGRAPH.CENTER
        )

        texto = parrafo.add_run(titulo)

        texto.bold = True
        texto.font.size = Pt(20)

        parrafo = documento.add_paragraph()

        parrafo.alignment = (
            WD_ALIGN_PARAGRAPH.CENTER
        )

        texto = parrafo.add_run(subtitulo)

        texto.font.size = Pt(12)

        parrafo.paragraph_format.space_after = Pt(10)

    def colorear_celda(self, celda, color):

        propiedades = celda._tc.get_or_add_tcPr()

        sombreado = OxmlElement("w:shd")

        sombreado.set(qn("w:fill"), color)

        propiedades.append(sombreado)

    def configurar_margenes_celda(self, tabla):

        propiedades = tabla._tbl.tblPr

        margenes = OxmlElement("w:tblCellMar")

        for lado in ("top", "left", "bottom", "right"):

            margen = OxmlElement(f"w:{lado}")

            margen.set(qn("w:w"), "0")
            margen.set(qn("w:type"), "dxa")

            margenes.append(margen)

        propiedades.append(margenes)

    def obtener_numeracion(self, crucigrama):

        return {
            (palabra.fila, palabra.columna):
            palabra.numero
            for palabra in crucigrama.palabras
        }

    def calcular_tamano_celda(self, crucigrama):

        ancho_disponible = 18
        alto_disponible = 11

        return min(
            0.85,
            ancho_disponible / crucigrama.columnas,
            alto_disponible / crucigrama.filas
        )

    def agregar_cuadricula(
        self,
        documento,
        crucigrama,
        solucion=False
    ):

        numeracion = self.obtener_numeracion(
            crucigrama
        )

        tamano = self.calcular_tamano_celda(
            crucigrama
        )

        tabla = documento.add_table(
            rows=crucigrama.filas,
            cols=crucigrama.columnas
        )

        tabla.style = "Table Grid"

        tabla.alignment = WD_TABLE_ALIGNMENT.CENTER

        tabla.autofit = False

        self.configurar_margenes_celda(tabla)

        for columna in tabla.columns:

            columna.width = Cm(tamano)

        for fila in tabla.rows:

            fila.height = Cm(tamano)

            fila.height_rule = (
                WD_ROW_HEIGHT_RULE.EXACTLY
            )

        for f in range(crucigrama.filas):

            for c in range(crucigrama.columnas):

                celda = tabla.cell(f, c)

                celda.width = Cm(tamano)

                letra = crucigrama.cuadricula[f][c]

                parrafo = celda.paragraphs[0]

                parrafo.paragraph_format.space_after = Pt(0)
                parrafo.paragraph_format.space_before = Pt(0)

                if letra == "#":

                    self.colorear_celda(
                        celda, "252525"
                    )

                    continue

                self.colorear_celda(
                    celda, "FFFFFF"
                )

                celda.vertical_alignment = (
                    WD_CELL_VERTICAL_ALIGNMENT.TOP
                )

                if (f, c) in numeracion:

                    numero = parrafo.add_run(
                        str(numeracion[(f, c)])
                    )

                    numero.font.size = Pt(
                        min(7, tamano * 8)
                    )

                    numero.bold = True

                if solucion:

                    if (f, c) in numeracion:

                        parrafo_letra = (
                            celda.add_paragraph()
                        )

                    else:

                        parrafo_letra = parrafo

                        celda.vertical_alignment = (
                            WD_CELL_VERTICAL_ALIGNMENT.CENTER
                        )

                    parrafo_letra.alignment = (
                        WD_ALIGN_PARAGRAPH.CENTER
                    )

                    texto = parrafo_letra.add_run(
                        letra
                    )

                    texto.bold = True

                    texto.font.size = Pt(
                        min(12, tamano * 14)
                    )

                    texto.font.color.rgb = RGBColor(
                        0, 0, 0
                    )

        return tabla

    def agregar_pistas(self, documento, crucigrama):

        titulo = documento.add_paragraph()

        titulo.paragraph_format.space_before = Pt(10)
        titulo.paragraph_format.space_after = Pt(5)

        texto = titulo.add_run("PISTAS")

        texto.bold = True
        texto.font.size = Pt(12)

        horizontales = sorted(
            [
                palabra
                for palabra in crucigrama.palabras
                if palabra.orientacion
                == Orientacion.HORIZONTAL
            ],
            key=lambda palabra: palabra.numero
        )

        verticales = sorted(
            [
                palabra
                for palabra in crucigrama.palabras
                if palabra.orientacion
                == Orientacion.VERTICAL
            ],
            key=lambda palabra: palabra.numero
        )

        tabla = documento.add_table(
            rows=1,
            cols=2
        )

        tabla.autofit = False

        for columna in tabla.columns:

            columna.width = Cm(9)

        grupos = [
            ("Horizontales", horizontales),
            ("Verticales", verticales)
        ]

        for indice, (nombre, palabras) in enumerate(grupos):

            celda = tabla.cell(0, indice)

            celda.width = Cm(9)

            encabezado = celda.paragraphs[0]

            texto = encabezado.add_run(nombre)

            texto.bold = True
            texto.font.size = Pt(11)

            for palabra in palabras:

                parrafo = celda.add_paragraph()

                parrafo.paragraph_format.space_after = Pt(3)

                numero = parrafo.add_run(
                    f"{palabra.numero}. "
                )

                numero.bold = True
                numero.font.size = Pt(9)

                definicion = parrafo.add_run(
                    palabra.definicion
                )

                definicion.font.size = Pt(9)

    def ejecutar(
        self,
        crucigrama: ResultadoCrucigrama
    ) -> ResultadoWord:

        self.logger.info(
            "Word | Generando documento"
        )

        documento = Document()

        self.configurar_documento(documento)

        # Primera página: actividad.

        self.agregar_titulo(
            documento,
            "CRUCIGRAMIA",
            crucigrama.titulo
        )

        instrucciones = documento.add_paragraph(
            "Completa el crucigrama utilizando "
            "las pistas horizontales y verticales."
        )

        instrucciones.alignment = (
            WD_ALIGN_PARAGRAPH.CENTER
        )

        instrucciones.paragraph_format.space_after = Pt(10)

        self.agregar_cuadricula(
            documento,
            crucigrama,
            solucion=False
        )

        self.agregar_pistas(
            documento,
            crucigrama
        )

        # Salto explícito de página.

        documento.add_page_break()

        # Segunda página: solución.

        self.agregar_titulo(
            documento,
            "SOLUCIÓN",
            crucigrama.titulo
        )

        self.agregar_cuadricula(
            documento,
            crucigrama,
            solucion=True
        )

        nombre = (
            f"crucigrama_{uuid4().hex[:12]}.docx"
        )

        ruta = self.carpeta_salida / nombre

        documento.save(str(ruta))

        self.logger.info(
            "Word | Documento generado: %s",
            ruta
        )

        return ResultadoWord(
            nombre_archivo=nombre,
            ruta_archivo=str(ruta)
        )