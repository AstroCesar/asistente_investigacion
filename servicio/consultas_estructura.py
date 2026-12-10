"""Operaciones sobre colecciones completas; el modelo elige la operación."""

import re
import json

from servicio.estructura import normalizar, seleccionar_secciones, expandir_secciones
from servicio.recuperacion import elegir_fuentes


def documentos_del_plan(catalogo, plan, documentos):
    alcance = elegir_fuentes(plan.pregunta, documentos, plan.fuentes, plan.exclusivo)
    palabras = normalizar(plan.tema).split()
    elegidos = []
    for d in documentos:
        if d["documento_id"] not in alcance:
            continue
        organizada = catalogo.leer_estructura(d["documento_id"])
        busca_tablas = plan.elemento == "tablas"
        contiene_tablas = bool(organizada and organizada["tablas"])
        if (plan.tipo_documento != "todos" and d["tipo"] != plan.tipo_documento
                and not (plan.tipo_documento == "tabla" and busca_tablas and contiene_tablas)):
            continue
        descripcion = f"{d['titulo']} {d['fuente']} {d['anio']} {' '.join(d['autores'] or [])}"
        if organizada:
            # El nombre de una sección o tabla también identifica dónde buscar;
            # no tiene por qué figurar en el título del documento completo.
            descripcion += " " + " ".join(s["titulo"] for s in organizada["secciones"])
            if busca_tablas:
                # Una fila también puede identificar la tabla solicitada.
                # Un documento con tablas no tiene que ser un archivo de tipo tabla.
                descripcion += " " + " ".join(t["texto"] for t in organizada["tablas"])
        if all(re.search(rf"\b{re.escape(p)}\b", normalizar(descripcion)) for p in palabras):
            elegidos.append(d)
    return elegidos


def consultar(catalogo, plan, documentos):
    from servicio.rag import presentar_respuesta, sin_fragmentos_sospechosos

    if plan.elemento not in {"referencias", "secciones", "tablas"} or plan.operacion not in {"contar", "listar", "leer", "comparar"}:
        return {"respuesta": "No está disponible esa operación sobre los documentos.", "fuentes": [], "evidencias": []}
    elegidos = documentos_del_plan(catalogo, plan, documentos)
    if not elegidos:
        return {"respuesta": "No hay archivos que coincidan con esa selección.", "fuentes": [], "evidencias": []}
    detalles, fragmentos, evidencias = [], [], []
    esquema_local = plan.elemento == "tablas" and plan.operacion == "leer" and plan.vista == "resumen"
    for doc in elegidos:
        datos = catalogo.leer_estructura(doc["documento_id"])
        if datos is None:
            detalles.append(f"- {doc['titulo']}: su estructura aún no está preparada; incorpora de nuevo el mismo archivo.")
            continue
        secciones = seleccionar_secciones(datos, plan.secciones)
        if plan.elemento == "referencias":
            b = datos["bibliografia"]
            cantidad, elementos = b["cantidad"], b["entradas"]
            secciones = [s for s in datos["secciones"] if s["id"] in b["secciones"]]
            if cantidad is None:
                detalles.append(f"- {doc['titulo']}: no hay un conteo fiable de referencias en este Markdown ({b['estado']}).")
                continue
        elif plan.elemento == "tablas":
            elementos = [t for t in datos["tablas"] if t["seccion"] in {s["id"] for s in secciones}]
            cantidad = len(elementos)
        else:
            elementos = [s for s in secciones if s["nivel"] > 0]
            if plan.operacion in {"leer", "comparar"}:
                elementos = expandir_secciones(datos, elementos)
                secciones = elementos
            cantidad = len(elementos)
        if plan.secciones and not elementos:
            detalles.append(f"- {doc['titulo']}: no se encontró una sección o tabla que coincida con «{', '.join(plan.secciones)}».")
            continue
        etiqueta = {"secciones": ("encabezado o subencabezado", "encabezados y subencabezados"),
                    "tablas": ("tabla", "tablas"), "referencias": ("referencia", "referencias")}[plan.elemento][cantidad != 1]
        alcance = "en la selección solicitada" if plan.secciones else "en el archivo cargado"
        detalles.append(f"- {doc['titulo']} ({doc['anio'] or 'sin año'}): {cantidad} {etiqueta} {alcance}.")
        referencias = [{k: s[k] for k in ("id", "titulo", "linea_inicio", "linea_fin")} for s in secciones]
        muestra = "\n".join(e["texto"][:300] for e in elementos[:1])
        evidencia = {"fuente": doc["fuente"], "fragmento": len(evidencias) + 1,
                     "tipo_evidencia": "estructura_local", "cantidad": cantidad,
                     "coleccion": plan.elemento, "version_documento": catalogo.activos[doc["documento_id"]],
                     "secciones": referencias, "extracto": muestra}
        evidencias.append(evidencia)
        if esquema_local:
            for t in elementos[:plan.limite]:
                detalles.append(f"  Tabla: {t['titulo']}")
                detalles.extend(f"  - {columna}" for columna in t["columnas"])
            evidencia["extracto"] = "\n".join("\n".join(t["texto"].splitlines()[:2]) for t in elementos[:plan.limite])
            if len(elementos) > plan.limite:
                detalles.append(f"  Mostrando {plan.limite} de {len(elementos)} esquemas; esta lista es parcial.")
        elif plan.operacion == "listar":
            lista = elementos[:plan.limite]
            detalles.extend(f"  {n}. " + (e["texto"] if plan.elemento == "referencias" else e["titulo"])
                            for n, e in enumerate(lista, 1))
            if len(lista) < cantidad:
                detalles.append(f"  Mostrando {len(lista)} de {cantidad}; esta lista es parcial.")
        elif plan.operacion in {"leer", "comparar"}:
            if plan.elemento == "referencias" and plan.operacion == "comparar":
                cuerpo = f"Conteo local de entradas bibliográficas del Markdown: {cantidad}."
            elif plan.elemento == "referencias":
                cuerpo = "\n\n".join(e["texto"] for e in elementos)
            elif plan.elemento == "tablas" and plan.vista == "resumen":
                cuerpo = json.dumps([{k: e[k] for k in ("titulo", "columnas", "estado")} |
                    {"cantidad_filas": len(e["filas"])} for e in elementos], ensure_ascii=False)
            else:
                cuerpo = "\n\n".join("# " + e["titulo"] + "\n" + e["texto"] for e in elementos)
            if cuerpo:
                fragmentos.append({"numero": len(fragmentos) + 1, "fuente": doc["fuente"],
                    "texto": cuerpo, "secciones": referencias, "version_documento": evidencia["version_documento"],
                    "tipo_evidencia": "estructura_local"})
    if esquema_local:
        detalles.append("Se conservan los encabezados originales; no se atribuyen unidades adicionales a sus símbolos.")
    if plan.operacion in {"contar", "listar"} or esquema_local:
        return {"respuesta": "\n".join(detalles), "fuentes": sorted({e["fuente"] for e in evidencias}), "evidencias": evidencias}
    # No se recorta una sección completa para presentarla como si estuviera entera.
    if sum(len(f["texto"]) for f in fragmentos) > 40000:
        return {"respuesta": "Las secciones completas exceden el tamaño de esta consulta. Indica un artículo o una sección más concreta.",
                "fuentes": [], "evidencias": []}
    if not fragmentos or (plan.operacion == "comparar" and len(fragmentos) < len(elegidos)):
        return {"respuesta": "No se encontraron todas las secciones solicitadas en los archivos seleccionados.\n" + "\n".join(detalles),
                "fuentes": [], "evidencias": []}
    # Capa 2 tambien en esta rama: aqui los fragmentos son secciones
    # enteras del documento, asi que es la puerta mas ancha de las tres.
    fragmentos = sin_fragmentos_sospechosos(fragmentos)
    return presentar_respuesta(catalogo.proveedor.generar(plan.pregunta, fragmentos), fragmentos)
