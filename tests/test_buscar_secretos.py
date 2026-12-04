"""El detector debe ver claves falsas en los sitios fáciles de pasar por alto."""

from pathlib import Path

import buscar_secretos as detector


def test_detecta_clave_en_comentario_y_json():
    nombre = "API_KEY"
    assert detector.hallazgos_en_texto("# " + nombre + "=clave-falsa-b38", "ejemplo.py")
    assert detector.hallazgos_en_texto('{"' + nombre + '":"clave-falsa-b38"}', "ejemplo.json")
    assert detector.hallazgos_en_texto('texto = "' + nombre + '=clave-falsa-b38"', "ejemplo.py")


def test_huella_publica_gpg_solo_se_excluye_en_imagen():
    huella = "A" * 40
    assert detector.hallazgos_en_texto(f"GPG_KEY={huella}", "ejemplo.txt")
    assert not detector.hallazgos_en_texto(f"GPG_KEY={huella}", "imagen")


def test_env_dentro_de_servicio_falla_aunque_git_lo_ignore(tmp_path, monkeypatch):
    servicio = tmp_path / "servicio"
    servicio.mkdir()
    nombre = "API_KEY"
    (servicio / ".env").write_text(nombre + "=clave-falsa-b38", encoding="utf-8")
    monkeypatch.setattr(detector, "RAIZ", Path(tmp_path))
    monkeypatch.setattr(detector, "archivos", lambda: [])
    correcto, evidencia = detector.archivos_limpios()
    assert not correcto
    assert "servicio" in evidencia
