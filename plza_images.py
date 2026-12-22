
from pathlib import Path
from PIL import Image, ImageOps
import hashlib
import warnings

BASE = Path(__file__).resolve().parent
CACHE = BASE / "plza_cache" / "imagenes"
CACHE.mkdir(parents=True, exist_ok=True)

MAX_BYTES = 15 * 1024 * 1024
MAX_PIXELES = 25_000_000


def preparar_imagen(ruta):

    try:
        ruta = Path(ruta)

        if not ruta.is_file():
            return None

        if ruta.stat().st_size > MAX_BYTES:
            return None

        identificador = hashlib.sha256(
            ruta.read_bytes()
        ).hexdigest()

        destino = CACHE / f"{identificador}.jpg"

        if destino.is_file():
            return str(destino)

        with warnings.catch_warnings():
            warnings.simplefilter(
                "error", Image.DecompressionBombWarning
            )

            with Image.open(ruta) as imagen:

                ancho, alto = imagen.size

                if ancho * alto > MAX_PIXELES:
                    return None

                if ancho < 300 or alto < 200:
                    return None

                imagen = ImageOps.exif_transpose(imagen)
                imagen = imagen.convert("RGB")
                imagen.thumbnail((1800, 1800))

                imagen.save(
                    destino,
                    format="JPEG",
                    quality=92
                )

        return str(destino)

    except Exception:
        return None


def resolver_fotografia(datos):

    if datos.get("imagen_autorizada") is not True:
        return None

    for campo in ("fotografia", "imagen"):
        ruta = datos.get(campo)

        if isinstance(ruta, str) and ruta:
            resultado = preparar_imagen(ruta)

            if resultado:
                return resultado

    return None
