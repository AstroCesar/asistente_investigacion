"""Pruebas de las funciones del generador de docs/api.md.

Las ocho del enunciado, mas cuatro que necesita mi servicio y el suyo
no: el curl de una carga multipart, la linea de entorno de los
ejemplos que piden el modo real, que ese entorno se deshace al salir y
que un estado declarado sin ejemplo se nombra.
"""

import os

import generar_api_md as g


def test_curl_de_un_get():
    ej = {"metodo": "GET", "ruta": "/salud"}
    assert g.curl(ej, "/salud") == "curl -s http://127.0.0.1:8000/salud"


def test_curl_de_un_post_lleva_cabecera_y_cuerpo():
    ej = {"metodo": "POST", "ruta": "/consultas", "json": {"a": "é"}}
    orden = g.curl(ej, "/consultas")
    assert "Content-Type: application/json" in orden
    assert "'{\"a\": \"é\"}'" in orden


def test_curl_de_una_carga_manda_el_archivo():
    ej = {"metodo": "POST", "ruta": "/documentos", "archivo": "docs/x.md"}
    orden = g.curl(ej, "/documentos")
    assert '-F "archivo=@docs/x.md"' in orden
    assert "-d " not in orden


def test_curl_avisa_del_entorno_del_ejemplo():
    ej = {"metodo": "GET", "ruta": "/salud",
          "entorno": {"MODELO": "real", "API_KEY": ""}}
    orden = g.curl(ej, "/salud")
    assert orden.startswith("# MODELO=real")
    assert "# sin API_KEY" in orden


def test_regla_resume_longitud_formato_y_archivo():
    assert g.regla({"minLength": 3, "maxLength": 500}) == (
        "3 a 500 caracteres"
    )
    assert "DOC" in g.regla({"pattern": "^DOC-[0-9a-f]{12}$"})
    assert g.regla({"contentMediaType": "application/octet-stream"}) == (
        "archivo que se sube"
    )
    assert g.regla({}) == "sin restriccion"


def test_los_documentos_se_documentan_bajo_su_plantilla():
    assert g.ruta_de("/documentos/DOC-abc123abc123") == (
        "/documentos/{documento_id}"
    )
    assert g.ruta_de("/documentos") == "/documentos"
    assert g.ruta_de("/salud") == "/salud"


def test_el_entorno_del_ejemplo_se_deshace(monkeypatch):
    monkeypatch.setenv("MODELO", "simulado")
    with g.entorno({"MODELO": "real", "VARIABLE_QUE_NO_EXISTIA": "1"}):
        assert os.environ["MODELO"] == "real"
        assert os.environ["VARIABLE_QUE_NO_EXISTIA"] == "1"
    assert os.environ["MODELO"] == "simulado"
    assert "VARIABLE_QUE_NO_EXISTIA" not in os.environ


def test_comprobar_detecta_un_documento_viejo(tmp_path, monkeypatch):
    viejo = tmp_path / "api.md"
    viejo.write_text("# otra cosa", encoding="utf-8")
    monkeypatch.setattr(g, "SALIDA", viejo)
    assert g.main(["--comprobar"]) == 1


def test_comprobar_acepta_el_documento_nuevo(tmp_path, monkeypatch):
    nuevo = tmp_path / "api.md"
    monkeypatch.setattr(g, "SALIDA", nuevo)
    assert g.main([]) == 0
    assert g.main(["--comprobar"]) == 0


def test_todas_las_operaciones_tienen_ejemplos():
    assert g.sin_ejemplos(g.app.openapi()) == []


def test_una_operacion_sin_ejemplos_se_nombra(monkeypatch):
    monkeypatch.setattr(g, "EJEMPLOS", g.EJEMPLOS[:1])
    faltan = g.sin_ejemplos(g.app.openapi())
    assert "POST /consultas" in faltan


def test_un_estado_sin_ejemplo_se_nombra(monkeypatch):
    """El 503 de /salud esta declarado: si nadie lo produce, se dice."""
    monkeypatch.setattr(g, "EJEMPLOS", [g.EJEMPLOS[0]])
    hechos = {"E-01": (200, {}, "/salud")}
    assert "GET /salud 503" in g.sin_estado(g.app.openapi(), hechos)
