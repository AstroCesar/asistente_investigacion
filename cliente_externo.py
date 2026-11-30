"""Repite la tabla de casos contra el servidor HTTP en ejecución."""

import sys

import httpx2

from casos import CASOS, ejecutar_caso


def main(base_url):
    with httpx2.Client(base_url=base_url, timeout=5) as comprobacion:
        respuesta = comprobacion.get("/salud")
        if respuesta.status_code != 200:
            print(f"El servicio respondió con estado {respuesta.status_code} en /salud.")
            return False

    cumplidos = 0
    with httpx2.Client(base_url=base_url, timeout=10) as cliente:
        for caso in CASOS:
            ok, estado, _ = ejecutar_caso(cliente, caso)
            print(
                f"{'PASA ' if ok else 'FALLA'} {caso['id']} {caso['metodo']} "
                f"{caso['ruta']} -> esperado {caso['estado']}, obtenido {estado}"
            )
            cumplidos += int(ok)

    print(f"\n{cumplidos} de {len(CASOS)} casos cumplidos")
    return cumplidos == len(CASOS)


if __name__ == "__main__":
    base = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
    try:
        resultado = main(base)
    except httpx2.RequestError:
        sys.exit(f"No se pudo conectar con {base}. Comprueba que el servicio esté activo.")
    sys.exit(0 if resultado else 1)
