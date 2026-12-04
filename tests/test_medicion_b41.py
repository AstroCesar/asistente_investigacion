import json
from types import SimpleNamespace

import pytest

import registrar_ejecucion as registro
import verificar_ejecucion as verificador


def test_verificador_hace_dos_corridas_y_no_repite_la_primera_como_segunda(tmp_path, monkeypatch):
    llamadas = []

    def correr(destino):
        resultado = [{"id": "ensayo", "numero_corrida": len(llamadas) + 1}]
        llamadas.append(resultado)
        return resultado

    monkeypatch.setattr(verificador.ee, "correr", correr)

    def comprobar_repeticion(primera, segunda):
        assert primera is llamadas[0] and segunda is llamadas[1]
        assert primera != segunda
        return True, "dos corridas efectivas"

    monkeypatch.setattr(verificador, "COMPROBACIONES", (
        ("EJE-1", "estructura de ensayo", lambda: (True, "ensayo")),
        ("EJE-2", "bitácora de ensayo", lambda: (True, "ensayo")),
        ("EJE-3", "salud de ensayo", lambda: (True, "ensayo")),
        ("EJE-4", "casos de ensayo", lambda r: (r is llamadas[0], "primera corrida")),
        ("EJE-5", "repetición de ensayo", comprobar_repeticion),
    ))
    salida = tmp_path / "medicion.json"
    assert verificador.ejecutar(salida) == 0
    assert len(llamadas) == 2
    datos = json.loads(salida.read_text(encoding="utf-8"))
    assert datos["primera"][0]["numero_corrida"] == 1
    assert datos["segunda"][0]["numero_corrida"] == 2


def test_registro_rechaza_medicion_sin_segunda_corrida(monkeypatch):
    def ejecutar(*args, **kwargs):
        destino = args[-1]
        from pathlib import Path
        Path(destino).write_text(json.dumps({"cumplidas": 5, "total": 5,
            "primera": [], "segunda": None}), encoding="utf-8")
        return SimpleNamespace(returncode=0, stdout="5 de 5 comprobaciones cumplidas", stderr="")

    monkeypatch.setattr(registro, "comando", ejecutar)
    with pytest.raises(RuntimeError, match="dos corridas"):
        registro.verificador()


def test_registro_rechaza_resumen_que_no_coincide_con_la_medicion(monkeypatch):
    def ejecutar(*args, **kwargs):
        from pathlib import Path
        Path(args[-1]).write_text(json.dumps({"cumplidas": 4, "total": 5}), encoding="utf-8")
        return SimpleNamespace(returncode=0, stdout="5 de 5 comprobaciones cumplidas", stderr="")

    monkeypatch.setattr(registro, "comando", ejecutar)
    with pytest.raises(RuntimeError, match="no coinciden"):
        registro.verificador()
