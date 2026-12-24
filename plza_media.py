
from pathlib import Path
from html import unescape
from urllib.parse import urlsplit
from collections import Counter
import hashlib
import json
import re
import time
import requests

BASE = Path(__file__).resolve().parent

REGISTRY = json.loads(
    (BASE / "plza_media_registry.json").read_text(
        encoding="utf-8"
    )
)

CONFIG = REGISTRY["configuracion"]
API = REGISTRY["fuentes"]["wikimedia_commons"]["api"]

CACHE = BASE / "plza_cache" / "busquedas"
CACHE.mkdir(parents=True, exist_ok=True)

CACHE_TTL = 86400
MAX_INTENTOS = 3

DOMINIOS_PERMITIDOS = {
    "upload.wikimedia.org",
    "thumb.wikimedia.org"
}

HEADERS = {
    "User-Agent": (
        "PLZAPlus/1.3 "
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
        "CC BY 3.0": "/licenses/by/3.0/",
        "CC BY 2.0": "/licenses/by/2.0/",
        "CC BY-SA 4.0": "/licenses/by-sa/4.0/",
        "CC BY-SA 3.0": "/licenses/by-sa/3.0/",
        "CC BY-SA 2.0": "/licenses/by-sa/2.0/"
    }

    if licencia not in REGISTRY["licencias_admitidas"]:
        return False

    partes = urlsplit(enlace)
    esperado = permitidas.get(licencia)

    if not esperado:
        return False

    return (
        partes.scheme in ("https", "http")
        and partes.hostname in (
            "creativecommons.org",
            "www.creativecommons.org"
        )
        and partes.path.rstrip("/") == esperado.rstrip("/")
    )


def ruta_cache(consulta):

    clave = hashlib.sha256(
        ("v1.3:" + consulta.lower().strip()).encode("utf-8")
    ).hexdigest()

    return CACHE / f"{clave}.json"


def leer_cache(consulta):

    ruta = ruta_cache(consulta)

    try:

        if not ruta.is_file():
            return None

        antiguedad = time.time() - ruta.stat().st_mtime

        if antiguedad > CACHE_TTL:
            return None

        datos = json.loads(
            ruta.read_text(encoding="utf-8")
        )

        if not isinstance(datos, list):
            return None

        print("[CACHE] Busqueda recuperada:", consulta)

        return datos

    except Exception:
        return None


def guardar_cache(consulta, resultados):

    try:

        ruta_cache(consulta).write_text(
            json.dumps(
                resultados,
                ensure_ascii=False,
                indent=2
            ),
            encoding="utf-8"
        )

    except OSError as error:

        print("[CACHE] Error:", error)


def consultar_wikimedia(parametros):

    errores_temporales = {
        "cirrussearch-too-busy-error",
        "maxlag",
        "ratelimited",
        "readonly"
    }

    for intento in range(1, MAX_INTENTOS + 1):

        espera = 5 * intento

        try:

            respuesta = requests.get(
                API,
                params=parametros,
                headers=HEADERS,
                timeout=30
            )

            if respuesta.status_code in (
                429, 500, 502, 503, 504
            ):

                print(
                    "[MEDIA] Error temporal HTTP:",
                    respuesta.status_code
                )

                retry_after = respuesta.headers.get(
                    "Retry-After", ""
                )

                if retry_after.isdigit():
                    espera = max(
                        espera, int(retry_after)
                    )

            else:

                respuesta.raise_for_status()
                contenido = respuesta.json()

                if "error" not in contenido:
                    return contenido

                error = contenido["error"]
                codigo = error.get("code", "")

                print("[MEDIA] Error API:", codigo)

                if codigo not in errores_temporales:
                    return None

        except (
            requests.exceptions.Timeout,
            requests.exceptions.ConnectionError
        ) as error:

            print("[MEDIA] Error de conexion:", error)

        except (requests.RequestException, ValueError) as error:

            print("[MEDIA] Error definitivo:", error)
            return None

        if intento < MAX_INTENTOS:

            if espera > 60:

                print("[MEDIA] Servicio no disponible")
                return None

            print(
                "[MEDIA] Reintento",
                intento + 1,
                "en",
                espera,
                "segundos"
            )

            time.sleep(espera)

    print("[MEDIA] Intentos agotados")

    return None


def buscar_imagenes_wikimedia(consulta, categoria=None):

    if not REGISTRY["fuentes"]["wikimedia_commons"]["activo"]:
        return []

    if not isinstance(consulta, str) or not consulta.strip():
        return []

    consulta = consulta.strip()

    print("=" * 50)
    print("[MEDIA] Busqueda:", consulta)

    parametros = {
        "action": "query",
        "generator": "search",
        "gsrsearch": consulta + " filetype:bitmap",
        "gsrnamespace": 6,
        "gsrlimit": min(CONFIG["max_resultados"], 50),
        "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata",
        "iiurlwidth": 1600,
        "format": "json",
        "formatversion": 2,
        "maxlag": 5
    }

    clave_cache = "categoria:" + categoria if categoria else consulta
    if categoria:
        parametros.pop("gsrsearch", None)
        parametros.pop("gsrnamespace", None)
        parametros.pop("gsrlimit", None)
        parametros.update({"generator":"categorymembers","gcmtitle":"Category:" + categoria.removeprefix("Category:"),"gcmnamespace":6,"gcmlimit":min(CONFIG["max_resultados"],50)})
    paginas = leer_cache(clave_cache)

    if paginas is None:

        contenido = consultar_wikimedia(parametros)

        if contenido is None:
            return []

        paginas = contenido.get(
            "query", {}
        ).get("pages", [])

        guardar_cache(clave_cache, paginas)

    print("[MEDIA] Resultados recibidos:", len(paginas))

    resultados = []
    descartes = Counter()

    def descartar(titulo, motivo):

        descartes[motivo] += 1

        if CONFIG.get("diagnostico", False):

            print("[MEDIA] DESCARTADA:", titulo)
            print("        Motivo:", motivo)

    for pagina in paginas:

        titulo = pagina.get("title", "")
        informacion = pagina.get("imageinfo", [])

        if not informacion:

            descartar(titulo, "Sin informacion")
            continue

        imagen = informacion[0]

        ancho = imagen.get("width", 0)
        alto = imagen.get("height", 0)

        if (
            ancho < CONFIG["ancho_minimo"]
            or alto < CONFIG["alto_minimo"]
        ):

            descartar(titulo, "Resolucion insuficiente")
            continue

        if imagen.get("mime") not in (
            "image/jpeg",
            "image/png",
            "image/webp"
        ):

            descartar(titulo, "Formato incompatible")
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

        if not licencia_valida(
            licencia, enlace_licencia
        ):

            descartar(
                titulo,
                "Licencia no verificada: "
                + (licencia or "Desconocida")
            )

            continue

        if not autor:

            descartar(titulo, "Autor desconocido")
            continue

        restricciones = obtener_metadato(
            metadatos, "Restrictions"
        )

        if restricciones:

            descartar(titulo, "Restricciones adicionales")
            continue

        url = imagen.get("thumburl") or imagen.get("url")
        origen = imagen.get("descriptionurl")

        if not url or not origen:

            descartar(titulo, "URL incompleta")
            continue

        partes = urlsplit(url)

        if (
            partes.scheme != "https"
            or partes.hostname not in DOMINIOS_PERMITIDOS
            or partes.username is not None
            or partes.password is not None
        ):

            descartar(
                titulo,
                "Origen no permitido: "
                + str(partes.hostname)
            )

            continue

        compartir_igual = licencia.startswith("CC BY-SA")

        resultados.append({
            "titulo": titulo,
            "ancho": ancho,
            "alto": alto,
            "imagen": url,
            "autor": autor,
            "fecha_foto": obtener_metadato(metadatos, "DateTimeOriginal") or obtener_metadato(metadatos, "DateTime") or obtener_metadato(metadatos, "DateTimeMetadata"),
            "licencia": licencia,
            "enlace_licencia": enlace_licencia,
            "origen": origen,
            "fuente_imagen": "Wikimedia Commons",
            "tipo_imagen": "ARCHIVO",
            "compartir_igual": compartir_igual,
            "revision_pendiente": True,
            "orden": pagina.get("index", 999)
        })

    resultados.sort(
        key=lambda recurso: recurso["orden"]
    )

    print("-" * 50)
    print("[MEDIA] RESUMEN DE BUSQUEDA")
    print("[MEDIA] Recibidas:", len(paginas))
    print("[MEDIA] Descartadas:", sum(descartes.values()))
    print("[MEDIA] Candidatas:", len(resultados))

    for motivo, cantidad in descartes.items():

        print("[MEDIA]", motivo, ":", cantidad)

    return resultados


if __name__ == "__main__":

    print("PLZA+ MEDIA ENGINE v1.3")

    consultas = [
        "Santiago Bernabeu stadium"
    ]

    encontrados = {}

    for consulta in consultas:

        resultados = buscar_imagenes_wikimedia(
            consulta
        )

        for recurso in resultados:

            encontrados[recurso["origen"]] = recurso

    print("=" * 50)
    print("PLZA+ MEDIA SEARCH RESULTADO FINAL")
    print("Candidatas unicas:", len(encontrados))

    for recurso in list(encontrados.values())[:5]:

        print("-" * 40)
        print("Imagen:", recurso["titulo"])
        print("Autor:", recurso["autor"])
        print("Licencia:", recurso["licencia"])
        print("Origen:", recurso["origen"])
        print("Compartir igual:", recurso["compartir_igual"])

    if not encontrados:

        print("[MEDIA] Sin candidatas disponibles")
