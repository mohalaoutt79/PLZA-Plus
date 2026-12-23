
import requests
from urllib.parse import urlsplit

from plza_media import (
    HEADERS,
    DOMINIOS_PERMITIDOS,
    consultar_wikimedia,
    obtener_metadato,
    licencia_valida
)

API_WIKIDATA = "https://www.wikidata.org/w/api.php"


def consultar_wikidata(parametros):

    try:

        respuesta = requests.get(
            API_WIKIDATA,
            params=parametros,
            headers=HEADERS,
            timeout=30
        )

        respuesta.raise_for_status()

        contenido = respuesta.json()

        if "error" in contenido:

            print("[WIKIDATA] Error API:", contenido["error"])
            return {}

        return contenido

    except (requests.RequestException, ValueError) as error:

        print("[WIKIDATA] Error:", error)
        return {}


def buscar_entidades(nombre):

    contenido = consultar_wikidata({
        "action": "wbsearchentities",
        "search": nombre,
        "language": "en",
        "type": "item",
        "limit": 5,
        "format": "json"
    })

    return contenido.get("search", [])


def obtener_categoria_commons(entidad_id):
    contenido = consultar_wikidata({"action":"wbgetentities","ids":entidad_id,"props":"claims","format":"json"})
    claims = contenido.get("entities", {}).get(entidad_id, {}).get("claims", {})
    for item in claims.get("P373", []):
        valor = item.get("mainsnak", {}).get("datavalue", {}).get("value")
        if item.get("rank") != "deprecated" and isinstance(valor, str) and valor:
            return valor
    return None


def obtener_archivos(entidad_id):

    contenido = consultar_wikidata({
        "action": "wbgetentities",
        "ids": entidad_id,
        "props": "claims",
        "format": "json"
    })

    entidad = contenido.get(
        "entities", {}
    ).get(entidad_id, {})

    declaraciones = entidad.get(
        "claims", {}
    ).get("P18", [])

    archivos = []

    for declaracion in declaraciones:

        if declaracion.get("rank") == "deprecated":
            continue

        valor = declaracion.get(
            "mainsnak", {}
        ).get(
            "datavalue", {}
        ).get("value")

        if isinstance(valor, str) and valor:

            archivos.append(valor)

    return list(dict.fromkeys(archivos))


def validar_archivo(archivo):

    contenido = consultar_wikimedia({
        "action": "query",
        "titles": "File:" + archivo,
        "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata",
        "iiurlwidth": 1600,
        "format": "json",
        "formatversion": 2,
        "maxlag": 5
    })

    if contenido is None:
        return None

    paginas = contenido.get(
        "query", {}
    ).get("pages", [])

    for pagina in paginas:

        informacion = pagina.get("imageinfo", [])

        if not informacion:
            continue

        imagen = informacion[0]

        if imagen.get("width", 0) < 800:
            continue

        if imagen.get("height", 0) < 500:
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

        restricciones = obtener_metadato(
            metadatos, "Restrictions"
        )

        if not licencia_valida(
            licencia, enlace_licencia
        ):
            continue

        if not autor or restricciones:
            continue

        url = imagen.get("thumburl") or imagen.get("url")
        origen = imagen.get("descriptionurl")

        if not url or not origen:
            continue

        partes = urlsplit(url)

        if (
            partes.scheme != "https"
            or partes.hostname not in DOMINIOS_PERMITIDOS
            or partes.username is not None
            or partes.password is not None
        ):
            continue

        return {
            "ancho": imagen.get("width", 0),
            "alto": imagen.get("height", 0),
            "titulo": pagina.get("title", archivo),
            "imagen": url,
            "autor": autor,
            "licencia": licencia,
            "enlace_licencia": enlace_licencia,
            "origen": origen,
            "fuente_imagen": "Wikimedia Commons",
            "metodo_busqueda": "Wikidata P18",
            "tipo_imagen": "ARCHIVO",
            "compartir_igual": licencia.startswith("CC BY-SA"),
            "revision_pendiente": True
        }

    return None


def buscar_fotografias_wikidata(nombre, qid=None):

    print("[WIKIDATA] Buscando:", nombre)

    import re
    if qid and re.fullmatch(r"Q[1-9][0-9]*", qid):
        print("[WIKIDATA] QID directo:", qid)
        entidades = [{"id": qid, "label": nombre}]
    else:
        entidades = buscar_entidades(nombre)

    print("[WIKIDATA] Entidades recibidas:", len(entidades))

    resultados = {}

    for entidad in entidades[:3]:

        identificador = entidad.get("id")

        if not identificador:
            continue

        etiqueta = entidad.get("label", "")
        descripcion = entidad.get("description", "")

        print("[WIKIDATA] Entidad:", etiqueta)
        print("[WIKIDATA] Descripcion:", descripcion)
        print("[WIKIDATA] ID:", identificador)

        import unicodedata
        def norm(t):
            return "".join(c for c in unicodedata.normalize("NFKD", t.casefold()) if not unicodedata.combining(c))
        if norm(etiqueta) != norm(nombre):
            continue
        archivos = obtener_archivos(identificador)

        print("[WIKIDATA] Fotografias P18:", len(archivos))

        for archivo in archivos[:2]:

            recurso = validar_archivo(archivo)

            if recurso:

                recurso["entidad"] = etiqueta
                recurso["wikidata_id"] = identificador

                resultados[recurso["origen"]] = recurso

                print("[WIKIDATA] Candidata:", archivo)

    return list(resultados.values())


if __name__ == "__main__":

    print("PLZA+ WIKIDATA ENGINE v1.4")

    pruebas = [
        "Carlos Alcaraz",
        "Fernando Alonso",
        "Santiago Bernabeu Stadium"
    ]

    total = 0

    for nombre in pruebas:

        print("=" * 50)

        recursos = buscar_fotografias_wikidata(nombre)

        total += len(recursos)

        print("Candidatas:", len(recursos))

        for recurso in recursos:

            print("Imagen:", recurso["titulo"])
            print("Autor:", recurso["autor"])
            print("Licencia:", recurso["licencia"])
            print("Origen:", recurso["origen"])
            print("Revision pendiente: SI")

    print("=" * 50)
    print("PLZA+ WIKIDATA RESULTADO FINAL")
    print("Total de candidatas:", total)

    if total == 0:
        print("Busqueda fotografica no validada")
