"""Comprueba que el registro conserve notas y rechace evidencia dudosa."""

import registrar_ejecucion as registro
import pytest


def test_admite_el_modo_real_declarado_por_la_api(monkeypatch):
    import httpx2
    monkeypatch.setattr(registro.httpx2, "get", lambda *a, **k: httpx2.Response(
        200, json={"modelo_activo": "real"}, request=httpx2.Request("GET", "http://prueba/salud")))
    assert registro.modelo_activo() == "real"


def test_componentes_reales_no_declaran_la_carga_como_temporal():
    componentes = registro.componentes_ejecucion("real")
    assert any(n == "Carga de documentos" and "persistente" in d for n, m, d in componentes)
    assert any(n == "Recuperación" and m == "real" for n, m, d in componentes)
    assert any(n == "Datos de prueba" and m == "simulado" for n, m, d in componentes)


def test_pruebas_del_registro_no_heredan_la_clave_ni_el_modo_real(monkeypatch):
    from types import SimpleNamespace
    monkeypatch.setenv("API_KEY", "clave-falsa-solo-test")
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("RAG_VERIFICAR_EVIDENCIA", "1")
    capturado = {}

    def ejecutar(*args, **kwargs):
        capturado.update(kwargs["env"])
        return SimpleNamespace(returncode=0, stdout="3 passed, 1 skipped", stderr="")

    monkeypatch.setattr(registro, "comando", ejecutar)
    assert registro.pruebas() == (3, 0, 1)
    assert capturado["API_KEY"] == ""
    assert "MODELO" not in capturado
    assert "RAG_VERIFICAR_EVIDENCIA" not in capturado


def test_revision_real_aparece_solo_cuando_se_midio_activa():
    assert any(n == "Revisión de evidencia" and m == "real"
               for n, m, d in registro.componentes_ejecucion("real", True))
    assert all(n != "Revisión de evidencia" for n, m, d in registro.componentes_ejecucion("real", False))
    assert all(n != "Revisión de evidencia" for n, m, d in registro.componentes_ejecucion("simulado", True))


@pytest.mark.parametrize("valor", ["True", "False"])
def test_se_lee_la_opcion_activa_del_contenedor(monkeypatch, valor):
    from types import SimpleNamespace
    monkeypatch.setattr(registro, "comando", lambda *a: SimpleNamespace(returncode=0, stdout=valor))
    assert registro.revision_en_ejecucion("real") == (valor == "True")


def test_no_se_infiere_el_modo_si_no_se_pudo_medir(monkeypatch):
    from types import SimpleNamespace
    monkeypatch.setattr(registro, "comando", lambda *a: SimpleNamespace(returncode=1, stdout=""))
    with pytest.raises(RuntimeError):
        registro.revision_en_ejecucion("real")


def test_regenerar_conserva_notas_manuales():
    previo = registro.armar("primera corrida", "")
    notas = previo.split(registro.FIN, 1)[1]

    nuevo = registro.armar("segunda corrida", previo)

    assert "primera corrida" not in nuevo
    assert "segunda corrida" in nuevo
    assert nuevo.split(registro.FIN, 1)[1] == notas


def test_marcas_danadas_no_reinician_el_documento():
    try:
        registro.armar("nuevas cifras", "# Registro\n## Qué se observó\nNota personal\n")
    except ValueError:
        pass
    else:
        raise AssertionError("Las notas se podrían perder si faltan las marcas")


def test_no_escribe_si_el_servicio_falla(tmp_path, monkeypatch):
    destino = tmp_path / "registro.md"
    destino.write_text("registro anterior", encoding="utf-8")
    monkeypatch.setattr(registro, "REGISTRO", destino)

    def caido():
        raise RuntimeError("interfaz sin respuesta")

    monkeypatch.setattr(registro, "zona_automatica", caido)
    assert registro.main() == 1
    assert destino.read_text(encoding="utf-8") == "registro anterior"


def test_no_escribe_si_hay_asignacion_con_forma_de_secreto(tmp_path, monkeypatch):
    destino = tmp_path / "registro.md"
    destino.write_text("registro anterior", encoding="utf-8")
    monkeypatch.setattr(registro, "REGISTRO", destino)
    nombre = "TEST_" + "TOKEN"
    valor = "valor_falso_de_prueba"
    monkeypatch.setattr(registro, "zona_automatica", lambda: f"{nombre}={valor}")
    assert registro.main() == 1
    assert destino.read_text(encoding="utf-8") == "registro anterior"
