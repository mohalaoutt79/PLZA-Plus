
from pathlib import Path
from html import unescape
from urllib.parse import urlsplit
import json
import re
import requests

BASE = Path(__file__).resolve().parent

REGISTRY = json.loads(
    (BASE / "plza_media_registry.json").read_text(
        encoding="utf-8"
    )
)

CONFIG = REGISTRY["configuracion"]

API = REGISTRY["fuentes"]["wikimedia_commons"]["api"]

HEADERS = {
    "User-Agent": (
        "PLZAPlus/1.0 "
        "(https://github.com/mohalaoutt79/PLZA-Plus)"
    )
}


def limpiar_metadato(valor):

    if not isinstance(valor, str):
        return ""

    valor = re.sub(r"<[^>]+>", "", valor)

    return unescape(valor).strip()


def obtener_metadato(metadatos, campo):

    return limpiar_metadato(
        metadatos.get(campo, {}).get("value", "")
    )


def licencia_valida(licencia, enlace):

    permitidas = {
        "CC0": "/publicdomain/zero/1.0/",
        "CC BY 4.0": "/licenses/by/4.0/",
        "CC BY 3.0": "/licenses/by/3.0/"
    }

    if licencia not in REGISTRY["licencias_admitidas"]:
        return False

    partes = urlsplit(enlace)

    return (
        partes.scheme in ("https", "http")
        and partes.hostname in (
            "creativecommons.org",
            "www.creativecommons.org"
        )
        and partes.path == permitidas.get(licencia)
    )


def buscar_imagenes_wikimedia(consulta):

    if not REGISTRY["fuentes"]["wikimedia_commons"]["activo"]:
        return []

    if not isinstance(consulta, str) or not consulta.strip():
        return []

    parametros = {
        "action": "query",
        "generator": "search",
        "gsrsearch": consulta + " filetype:bitmap",
        "gsrnamespace": 6,
        "gsrlimit": CONFIG["max_resultados"],
        "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata",
        "iiurlwidth": 1600,
        "format": "json",
        "formatversion": 2
    }

    try:

        respuesta = requests.get(
            API,
            params=parametros,
            headers=HEADERS,
            timeout=20
        )

        respuesta.raise_for_status()

        paginas = respuesta.json().get(
            "query", {}
        ).get("pages", [])

    except Exception as error:

        print("[MEDIA] Error Wikimedia:", type(error).__name__)

        return []

    resultados = []

    for pagina in paginas:

        informacion = pagina.get("imageinfo", [])

        if not informacion:
            continue

        imagen = informacion[0]

        if imagen.get("width", 0) < CONFIG["ancho_minimo"]:
            continue

        if imagen.get("height", 0) < CONFIG["alto_minimo"]:
            continue

        if imagen.get("mime") not in (
            "image/jpeg",
            "image/png",
            "image/webp"
        ):
            continue

        metadatos = imagen.get("extmetadata", {})

        licencia = obtener_metadato(
            metadatos, "LicenseShortName"
        )

        enlace_licencia = obtener_metadato(
            metadatos, "LicenseUrl"
        )

        autor = obtener_metadato(
            metadatos, "Artist"
        )

        if not licencia_valida(licencia, enlace_licencia):
            continue

        if not autor:
            continue

        if obtener_metadato(metadatos, "Restrictions"):
            continue

        url = imagen.get("thumburl") or imagen.get("url")
        origen = imagen.get("descriptionurl")

        if not url or not origen:
            continue

        partes = urlsplit(url)

        if (
            partes.scheme != "https"
            or partes.hostname != "upload.wikimedia.org"
        ):
            continue

        resultados.append({
            "titulo": pagina.get("title", ""),
            "imagen": url,
            "autor": autor,
            "licencia": licencia,
            "enlace_licencia": enlace_licencia,
            "origen": origen,
            "fuente_imagen": "Wikimedia Commons",
            "tipo_imagen": "ARCHIVO",
            "orden": pagina.get("index", 999)
        })

    resultados.sort(
        key=lambda recurso: recurso["orden"]
    )

    print(
        "[MEDIA] Candidatas con licencia compatible:",
        len(resultados)
    )

    return resultados


if __name__ == "__main__":

    print("PLZA+ MEDIA SEARCH v1.0")

    resultados = buscar_imagenes_wikimedia(
        "Santiago Bernabeu stadium"
    )

    for recurso in resultados[:3]:

        print("=" * 40)
        print("Imagen:", recurso["titulo"])
        print("Autor:", recurso["autor"])
        print("Licencia:", recurso["licencia"])
        print("Origen:", recurso["origen"])

    if not resultados:
        print("[MEDIA] Sin candidatas disponibles")
