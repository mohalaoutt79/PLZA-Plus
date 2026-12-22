
from pathlib import Path
from PIL import Image, ImageOps
from urllib.parse import urlsplit
import hashlib
import warnings
import requests
import io

BASE = Path(__file__).resolve().parent
CACHE = BASE / "plza_cache" / "imagenes"
CACHE.mkdir(parents=True, exist_ok=True)

MAX_BYTES = 15 * 1024 * 1024
MAX_PIXELES = 25_000_000

HEADERS = {
    "User-Agent": "PLZA-Plus/2.0"
}


def procesar_imagen(contenido):

    try:
        if len(contenido) > MAX_BYTES:
            print("[IMAGE] Archivo demasiado grande")
            return None

        identificador = hashlib.sha256(
            contenido
        ).hexdigest()

        destino = CACHE / f"{identificador}.jpg"

        if destino.is_file():
            print("[IMAGE] Recuperada de cache")
            return str(destino)

        with warnings.catch_warnings():

            warnings.simplefilter(
                "error",
                Image.DecompressionBombWarning
            )

            with Image.open(io.BytesIO(contenido)) as imagen:

                ancho, alto = imagen.size

                if ancho * alto > MAX_PIXELES:
                    print("[IMAGE] Demasiados pixeles")
                    return None

                if ancho < 300 or alto < 200:
                    print("[IMAGE] Resolucion insuficiente")
                    return None

                imagen = ImageOps.exif_transpose(imagen)
                imagen = imagen.convert("RGB")
                imagen.thumbnail((1800, 1800))

                imagen.save(
                    destino,
                    format="JPEG",
                    quality=92
                )

        print("[IMAGE] Fotografia preparada correctamente")

        return str(destino)

    except Exception as error:

        print("[IMAGE] Error de procesamiento:", type(error).__name__)
        return None


def descargar_imagen(url):

    try:

        partes = urlsplit(url)

        if partes.scheme != "https" or not partes.hostname:
            print("[IMAGE] URL no valida")
            return None

        print("[IMAGE] Descargando fotografia")

        with requests.get(
            url,
            headers=HEADERS,
            timeout=(5, 15),
            stream=True,
            allow_redirects=False
        ) as respuesta:

            respuesta.raise_for_status()

            if respuesta.status_code != 200:
                print("[IMAGE] Respuesta no admitida")
                return None

            tipo = respuesta.headers.get(
                "Content-Type", ""
            ).lower()

            if not tipo.startswith("image/"):
                print("[IMAGE] El recurso no es una imagen")
                return None

            contenido = bytearray()

            for bloque in respuesta.iter_content(
                chunk_size=65536
            ):

                contenido.extend(bloque)

                if len(contenido) > MAX_BYTES:
                    print("[IMAGE] Limite de descarga superado")
                    return None

        return procesar_imagen(bytes(contenido))

    except Exception as error:

        print("[IMAGE] Error de descarga:", type(error).__name__)
        return None


def preparar_imagen(ruta):

    try:

        ruta = Path(ruta)

        if not ruta.is_absolute():
            ruta = BASE / ruta

        if not ruta.is_file():
            print("[IMAGE] Archivo local inexistente")
            return None

        if ruta.stat().st_size > MAX_BYTES:
            print("[IMAGE] Archivo demasiado grande")
            return None

        return procesar_imagen(ruta.read_bytes())

    except Exception as error:

        print("[IMAGE] Error local:", type(error).__name__)
        return None


def resolver_fotografia(datos):

    if datos.get("imagen_autorizada") is not True:

        print("[IMAGE] Autorizacion no confirmada")
        return None

    for campo in (
        "fotografia",
        "imagen",
        "imagen_url",
        "image_url"
    ):

        recurso = datos.get(campo)

        if not isinstance(recurso, str):
            continue

        recurso = recurso.strip()

        if not recurso:
            continue

        if recurso.startswith("https://"):

            resultado = descargar_imagen(recurso)

        else:

            resultado = preparar_imagen(recurso)

        if resultado:
            return resultado

    print("[IMAGE] Sin fotografia valida. Activando alternativa")

    return None
