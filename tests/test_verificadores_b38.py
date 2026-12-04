"""Comprueba que los verificadores detecten defectos de la entrega."""

import json
import shutil
import subprocess
from pathlib import Path

import verificar_dockerfile
import verificar_entrega


def test_segundo_dockerfile_necesita_su_propio_dockerignore(tmp_path, capsys):
    origen = Path(__file__).resolve().parents[1] / "interfaz"
    for nombre in ("Dockerfile", "requirements.txt", "main.py", "__init__.py"):
        shutil.copy2(origen / nombre, tmp_path / nombre)
    assert not verificar_dockerfile.ejecutar(tmp_path / "Dockerfile")
    assert "FALLA DF-6" in capsys.readouterr().out


def test_readme_sin_titulo_y_con_enlace_roto(monkeypatch):
    original = verificar_entrega.leer

    def leer_modificado(ruta):
        texto = original(ruta)
        if ruta == "README.md":
            return (texto.replace("## Cómo detener", "## Cierre")
                    + "\n[archivo](docs/no_existe_b38.md)\n"
                    + "También falta `verificar_todo_b38.py`.\n")
        return texto

    monkeypatch.setattr(verificar_entrega, "leer", leer_modificado)
    assert not verificar_entrega.readme_con_secciones()[0]
    ok, evidencia = verificar_entrega.archivos_existentes()
    assert not ok
    assert "verificar_todo_b38.py" in evidencia


def test_estado_local_del_prompt_no_se_exige_en_clon(tmp_path, monkeypatch):
    for nombre in verificar_entrega.ARCHIVOS_ENTREGA:
        ruta = tmp_path / nombre
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text("archivo de prueba", encoding="utf-8")
    (tmp_path / "README.md").write_text(
        "El estado local se guarda en `prompt_activo.json`.\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(verificar_entrega, "RAIZ", tmp_path)
    assert verificar_entrega.archivos_existentes()[0]


def test_puerto_sin_direccion_en_readme(monkeypatch):
    datos = {"services": {"api": {"ports": [{"published": "8000"}]},
                          "interfaz": {"ports": [{"published": "8080"}]}}}
    respuesta = subprocess.CompletedProcess([], 0, json.dumps(datos), "")
    monkeypatch.setattr(verificar_entrega.subprocess, "run", lambda *a, **k: respuesta)
    monkeypatch.setattr(verificar_entrega, "secciones_readme",
                        lambda: {"Cómo arrancar": "API: http://127.0.0.1:8000"})
    ok, evidencia = verificar_entrega.puertos_documentados()
    assert not ok
    assert "8080" in evidencia


def test_revision_no_acepta_falla_sin_hallazgo(monkeypatch):
    texto = """Revisor: Una colega
Repositorio revisado: asistente_investigacion
Fecha: 2026-12-02
Se siguió únicamente: README.md
- VC-1 (clon): FALLA - la construcción se detuvo.
- VC-2 (configuración): PASA - plantilla leída.
- VC-3 (arranque): PASA - dos servicios.
- VC-4 (salud): PASA - dos servicios sanos.
- VC-5 (casos): PASA - casos ejecutados.
- VC-6 (secretos): PASA - comprobación ejecutada.
Sin hallazgos
"""
    monkeypatch.setattr(verificar_entrega, "leer", lambda ruta: texto)
    ok, evidencia = verificar_entrega.revision_valida()
    assert not ok
    assert "VC-1 falla sin hallazgo" in evidencia


def test_secretos_sigue_imagenes_actuales_de_compose(monkeypatch):
    monkeypatch.setattr(verificar_entrega, "leer_composicion",
                        lambda: {"services": {"api": {"image": "prueba/api:9"}}})
    vistos = []

    def ejecutar(argumentos, **_):
        vistos.append(argumentos[-1])
        return subprocess.CompletedProcess(argumentos, 1, "4 de 5", "")

    monkeypatch.setattr(verificar_entrega.subprocess, "run", ejecutar)
    ok, evidencia = verificar_entrega.sin_secretos()
    assert not ok
    assert vistos == ["prueba/api:9"]
    assert "prueba/api:9" in evidencia
