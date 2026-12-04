"""Página de práctica que consulta la API por la red de Compose."""

import json
import os
import urllib.error
import urllib.request

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse


API_URL = os.environ.get("API_URL", "http://api:8000")
app = FastAPI(title="Interfaz de prueba del asistente de investigación")

PAGINA = """<!doctype html>
<html lang="es">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Asistente de investigación · prueba</title>
<style>
  body { max-width: 48rem; margin: 3rem auto; padding: 0 1.5rem;
         font: 1rem/1.5 system-ui, sans-serif; color: #202528; }
  h1 { font-size: 1.8rem; margin-bottom: .25rem; }
  p { color: #4d575d; }
  form { display: flex; gap: .5rem; margin: 1.5rem 0; }
  input { flex: 1; padding: .7rem; font: inherit; }
  button { padding: .7rem 1rem; font: inherit; cursor: pointer; }
  pre { white-space: pre-wrap; background: #f2f4f5; padding: 1rem; min-height: 4rem; }
</style>
<h1>Asistente de investigación</h1>
<p>Consulta el catálogo seleccionado al arrancar el servicio. Puedes preguntar con tus palabras;
la respuesta muestra los archivos que la respaldan. Para agregar fuentes, carga TXT o Markdown
por <code>POST /documentos</code> en la documentación de la API.</p>
<form id="consulta">
  <input id="pregunta" aria-label="Pregunta" placeholder="¿Cada cuánto se planifican las tomas?">
  <button type="submit">Preguntar</button>
</form>
<pre id="resultado" aria-live="polite">La respuesta aparecerá aquí.</pre>
<script>
document.getElementById("consulta").addEventListener("submit", async (evento) => {
  evento.preventDefault();
  const pregunta = document.getElementById("pregunta").value;
  const resultado = document.getElementById("resultado");
  resultado.textContent = "Consultando…";
  try {
    const respuesta = await fetch("/preguntar?texto=" + encodeURIComponent(pregunta));
    resultado.textContent = JSON.stringify(await respuesta.json(), null, 2);
  } catch {
    resultado.textContent = "No se pudo completar la consulta.";
  }
});
</script>
</html>"""


@app.get("/", response_class=HTMLResponse)
def inicio():
    return PAGINA


@app.get("/salud")
def salud():
    return {"estado": "ok", "api": API_URL}


@app.get("/preguntar")
def preguntar(texto: str):
    datos = json.dumps({"pregunta": texto}).encode("utf-8")
    peticion = urllib.request.Request(
        API_URL + "/consultas",
        data=datos,
        headers={"Content-Type": "application/json; charset=utf-8"},
    )
    try:
        with urllib.request.urlopen(peticion, timeout=90) as respuesta:
            return json.loads(respuesta.read())
    except urllib.error.HTTPError as error:
        return JSONResponse(json.loads(error.read()), status_code=error.code)
    except OSError:
        return JSONResponse(
            {"codigo": "api_no_disponible", "mensaje": "No se pudo contactar a la API."},
            status_code=502,
        )
