"""Fallos provocados en memoria y en repositorios temporales del registro."""

import subprocess

import pytest

import verificar_registro as vr


@pytest.fixture
def documento():
    filas = "\n".join(f"| {e['id']} | {e['categoria']} | pasa |" for e in vr.ESCENARIOS)
    total = len(vr.ESCENARIOS)
    # Documento de ensayo; estas cifras no son resultados de nuestra API.
    return (
        "# Registro de ensayo\n\n"
        f"{vr.INICIO}\n## Ejecución\n\n"
        "| Campo | Valor |\n|---|---|\n"
        "| Commit del código | abcdef1 (sin cambios) |\n\n"
        "## Componentes\n\n| Componente | Modo | Detalle |\n|---|---|---|\n"
        "| API | real | Contenedor de ensayo |\n"
        "| Modo de consulta | respaldo | Reglas de ensayo |\n\n"
        f"## Resultados\n\n- Escenarios: {total} de {total} cumplidos por la interfaz.\n"
        "- Pruebas automáticas: 10 pasan, 0 fallan, 3 omitidas.\n"
        "- Verificador de ejecución: 5 de 5 comprobaciones cumplidas.\n\n"
        "| Escenario | Categoría | Resultado |\n|---|---|---|\n"
        f"{filas}\n{vr.FIN}\n\n"
        "## Qué se observó\n\n"
        "Documento inventado para probar el verificador; no es una corrida de la API.\n\n"
        "## Qué no se probó\n\n"
        "El componente Modo de consulta usa respaldo; el cliente real no se probó.\n\n"
        "## Siguiente paso\n\n"
        "Volver a ejecutar la API con datos de ensayo y registrar sus resultados reales.\n"
    )


@pytest.fixture
def repo(tmp_path, monkeypatch):
    def ejecutar(*args):
        return subprocess.run(
            ["git", "-c", "user.name=Prueba local", "-c", "user.email=prueba@example.invalid", *args],
            cwd=tmp_path, capture_output=True, text=True, check=True,
        ).stdout.strip()

    ejecutar("init", "--quiet")
    (tmp_path / "servicio.py").write_text("valor = 1\n", encoding="utf-8")
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/respaldos.md").write_text("# Respaldo de ensayo\n", encoding="utf-8")
    ejecutar("add", "--", "servicio.py", "docs/respaldos.md")
    ejecutar("commit", "--quiet", "-m", "codigo de ensayo")
    hash_ = ejecutar("rev-parse", "--short", "HEAD")
    monkeypatch.setattr(vr, "RAIZ", tmp_path)
    return tmp_path, ejecutar, hash_


def test_las_seis_reglas_aceptan_un_registro_de_ensayo(documento, repo):
    _, _, hash_ = repo
    texto = documento.replace("abcdef1", hash_)
    for codigo, _, prueba in vr.COMPROBACIONES:
        bien, detalle = prueba(texto)
        assert bien, (codigo, detalle)


def test_ejecutor_imprime_seis_de_seis_solo_en_el_repositorio_de_ensayo(documento, repo, monkeypatch, capsys):
    raiz, _, hash_ = repo
    registro = raiz / "docs/registro_ejecucion.md"
    registro.write_text(documento.replace("abcdef1", hash_), encoding="utf-8")
    monkeypatch.setattr(vr, "REGISTRO", registro)
    assert vr.ejecutar() == 0
    assert "6 de 6 comprobaciones cumplidas" in capsys.readouterr().out


@pytest.mark.parametrize("defecto", ["duplicada", "invertidas", "seccion_dentro"])
def test_estructura_rechaza_marcas_o_secciones_incorrectas(documento, defecto):
    if defecto == "duplicada":
        texto = documento + vr.INICIO
    elif defecto == "invertidas":
        texto = documento.replace(vr.INICIO, "MARCA").replace(vr.FIN, vr.INICIO).replace("MARCA", vr.FIN)
    else:
        _, manual = documento.split(vr.FIN, 1)
        texto = documento.split(vr.INICIO, 1)[0] + vr.INICIO + manual + vr.FIN
    assert not vr.estructura(texto)[0]


@pytest.mark.parametrize("contenido", ["[COMPLETAR] Falta escribir lo observado en esta prueba.", "Todo bien."])
def test_manual_rechaza_plantillas_y_texto_insuficiente(documento, contenido):
    viejo = vr.seccion(documento, "Qué se observó")
    assert not vr.manual_completo(documento.replace(viejo, contenido))[0]


def test_codigo_sin_confirmar_declarado_no_es_reproducible(documento):
    assert not vr.commit_vigente(documento.replace("(sin cambios)", "(con cambios sin confirmar)"))[0]


@pytest.mark.parametrize("modo", ["sin_preparar", "preparado", "confirmado", "archivo_nuevo", "python_en_docs", "datos_en_docs"])
def test_codigo_modificado_despues_del_registro_se_rechaza(documento, repo, modo):
    raiz, ejecutar, hash_ = repo
    if modo == "archivo_nuevo":
        (raiz / "nuevo.py").write_text("valor = 3\n", encoding="utf-8")
    elif modo == "python_en_docs":
        (raiz / "docs/dibujar.py").write_text("valor = 3\n", encoding="utf-8")
    elif modo == "datos_en_docs":
        (raiz / "docs/datos_prueba").mkdir()
        (raiz / "docs/datos_prueba/nota.md").write_text("Dato distinto\n", encoding="utf-8")
    else:
        (raiz / "servicio.py").write_text("valor = 2\n", encoding="utf-8")
        if modo in {"preparado", "confirmado"}:
            ejecutar("add", "--", "servicio.py")
        if modo == "confirmado":
            ejecutar("commit", "--quiet", "-m", "cambia codigo de ensayo")
    assert not vr.commit_vigente(documento.replace("abcdef1", hash_))[0]


def test_solo_actualizar_el_registro_no_invalida_el_codigo(documento, repo):
    raiz, ejecutar, hash_ = repo
    (raiz / "docs/registro_ejecucion.md").write_text("Registro de ensayo\n", encoding="utf-8")
    assert vr.commit_vigente(documento.replace("abcdef1", hash_))[0]
    ejecutar("add", "--", "docs/registro_ejecucion.md")
    ejecutar("commit", "--quiet", "-m", "registra ensayo")
    assert vr.commit_vigente(documento.replace("abcdef1", hash_))[0]


def test_un_commit_de_otra_rama_no_es_el_codigo_actual(documento, repo):
    _, ejecutar, hash_original = repo
    ejecutar("checkout", "--quiet", "--orphan", "otra-historia")
    ejecutar("commit", "--quiet", "-m", "otra raiz de ensayo")
    hash_otro = ejecutar("rev-parse", "--short", "HEAD")
    ejecutar("checkout", "--quiet", hash_original)
    assert not vr.commit_vigente(documento.replace("abcdef1", hash_otro))[0]


@pytest.mark.parametrize("defecto", ["fila_fallida", "id_repetido", "categoria", "cifra", "ejecucion", "prueba_fallida", "once_de_catorce"])
def test_cifras_rechazan_inconsistencias_y_ejecuciones_incompletas(documento, defecto):
    primera = vr.ESCENARIOS[0]
    if defecto == "fila_fallida":
        texto = documento.replace(f"| {primera['id']} | {primera['categoria']} | pasa |", f"| {primera['id']} | {primera['categoria']} | falla |")
    elif defecto == "id_repetido":
        texto = documento.replace("| E-02 |", "| E-01 |")
    elif defecto == "categoria":
        texto = documento.replace("| E-01 | frecuente |", "| E-01 | otra |")
    elif defecto == "cifra":
        texto = documento.replace("Escenarios: 14 de 14", "Escenarios: 15 de 14")
    elif defecto == "ejecucion":
        texto = documento.replace("ejecución: 5 de 5", "ejecución: 4 de 5")
    elif defecto == "prueba_fallida":
        texto = documento.replace("10 pasan, 0 fallan", "9 pasan, 1 fallan")
    else:
        texto = documento.replace("Escenarios: 14 de 14", "Escenarios: 11 de 14")
        for id_ in ("E-06", "E-07", "E-14"):
            escenario = next(e for e in vr.ESCENARIOS if e["id"] == id_)
            texto = texto.replace(f"| {id_} | {escenario['categoria']} | pasa |", f"| {id_} | {escenario['categoria']} | falla |")
    assert not vr.cifras_coherentes(texto)[0]


def test_todos_los_respaldos_deben_aparecer_en_los_limites(documento, repo):
    texto = documento.replace("| API | real | Contenedor de ensayo |", "| API | respaldo | Contenedor de ensayo |")
    assert not vr.respaldos_declarados(texto)[0]


def test_el_nombre_del_respaldo_debe_estar_en_la_parte_manual(documento, repo):
    texto = documento.replace("El componente Modo de consulta usa respaldo;", "Esta parte usa respaldo;")
    assert not vr.respaldos_declarados(texto)[0]


def test_una_segunda_tabla_no_puede_ocultar_otro_respaldo(documento):
    segunda = (
        "\n| Componente | Modo | Detalle |\n|---|---|---|\n"
        "| Recuperación | respaldo | Reemplazo sin declarar |\n\n"
    )
    texto = documento.replace("## Resultados", segunda + "## Resultados")
    with pytest.raises(ValueError, match="más de una tabla"):
        vr.respaldos_declarados(texto)


def test_valor_con_forma_de_secreto_se_rechaza_sin_mostrarlo(documento):
    nombre = "PRUEBA_" + "TOKEN"
    valor = "valor_inventado_para_test"
    ok, detalle = vr.sin_secretos(documento + f"\n{nombre}={valor}\n")
    assert not ok
    assert valor not in detalle


def test_archivo_env_versionado_en_subcarpeta_se_rechaza(documento, repo):
    raiz, ejecutar, _ = repo
    (raiz / "servicio").mkdir()
    (raiz / "servicio/.env.local").write_text("# Archivo vacío de ensayo\n", encoding="utf-8")
    ejecutar("add", "--", "servicio/.env.local")
    assert not vr.sin_secretos(documento)[0]


def test_git_fallido_no_se_presenta_como_sin_secretos(documento, monkeypatch):
    monkeypatch.setattr(vr, "git", lambda *args: (1, ""))
    assert not vr.sin_secretos(documento)[0]


def test_ejecutor_devuelve_error_si_el_registro_falta(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(vr, "REGISTRO", tmp_path / "no_existe.md")
    assert vr.ejecutar() == 1
    assert "FALLA REG-1" in capsys.readouterr().out
