/*
    Proyecto: CrucigramIA
    Archivo: app.js
    Responsabilidad: Gestionar la interfaz
    y consumir los endpoints de la API REST.
*/

const formulario = document.getElementById("formulario");

const dificultad = document.getElementById("dificultad");
const cantidad = document.getElementById("cantidad");

const reglasTexto = document.getElementById("reglas");

const boton = document.getElementById("generar");

const proceso = document.getElementById("proceso");
const resultado = document.getElementById("resultado");
const errorPanel = document.getElementById("error");

const descargar = document.getElementById("descargar");
const registros = document.getElementById("registros");

let reglasDificultad = {};


async function cargarDificultades() {

    try {

        const respuesta = await fetch("/api/dificultades");

        if (!respuesta.ok) {

            throw new Error(
                "No fue posible consultar las dificultades."
            );
        }

        reglasDificultad = await respuesta.json();

        actualizarCantidad();

    } catch (error) {

        mostrarError(error.message);

        boton.disabled = true;
    }
}


function actualizarCantidad() {

    const reglas = reglasDificultad[dificultad.value];

    if (!reglas) {
        return;
    }

    cantidad.min = reglas.cantidad_min;
    cantidad.max = reglas.cantidad_max;
    cantidad.value = reglas.cantidad_min;

    reglasTexto.textContent =
        `Entre ${reglas.cantidad_min} y ` +
        `${reglas.cantidad_max} palabras, de ` +
        `${reglas.longitud_min} a ` +
        `${reglas.longitud_max} letras.`;
}


function mostrarError(mensaje) {

    errorPanel.textContent = mensaje;
    errorPanel.hidden = false;
}


function mostrarRegistros(datos) {

    registros.replaceChildren();

    for (const registro of datos) {

        const elemento = document.createElement("div");

        elemento.className = "registro";

        elemento.textContent =
            `${registro.agente} | ` +
            `${registro.estado} | ` +
            `${registro.duracion_segundos.toFixed(2)} s | ` +
            `${registro.mensaje}`;

        registros.appendChild(elemento);
    }
}


function validarArchivos() {

    const pdf = document.getElementById("pdf").files[0];
    const mp3 = document.getElementById("mp3").files[0];

    const limite = 10 * 1024 * 1024;

    if (!pdf || !mp3) {

        throw new Error(
            "Debes seleccionar ambos archivos."
        );
    }

    if (!pdf.name.toLowerCase().endsWith(".pdf")) {

        throw new Error(
            "El documento debe tener formato PDF."
        );
    }

    if (!mp3.name.toLowerCase().endsWith(".mp3")) {

        throw new Error(
            "El audio debe tener formato MP3."
        );
    }

    if (pdf.size > limite || mp3.size > limite) {

        throw new Error(
            "Los archivos no deben superar los 10 MB."
        );
    }

    if (pdf.size === 0 || mp3.size === 0) {

        throw new Error(
            "Los archivos no pueden estar vacíos."
        );
    }
}


formulario.addEventListener("submit", async (evento) => {

    evento.preventDefault();

    errorPanel.hidden = true;
    resultado.hidden = true;

    try {

        validarArchivos();

        const datos = new FormData(formulario);

        boton.disabled = true;
        boton.textContent = "Generando...";

        proceso.hidden = false;

        const respuesta = await fetch("/api/crucigramas", {

            method: "POST",
            body: datos

        });

        const contenido = await respuesta.json();

        if (!respuesta.ok) {

            const mensaje =
                typeof contenido.detail === "string"
                    ? contenido.detail
                    : "No fue posible procesar la solicitud.";

            throw new Error(mensaje);
        }

        descargar.href = contenido.url_descarga;

        descargar.download = contenido.nombre_archivo;

        mostrarRegistros(contenido.registros);

        resultado.hidden = false;

    } catch (error) {

        mostrarError(error.message);

    } finally {

        proceso.hidden = true;

        boton.disabled = false;
        boton.textContent = "Generar crucigrama";
    }
});


dificultad.addEventListener(
    "change",
    actualizarCantidad
);

cargarDificultades();