
import plza_graphics
from plza_adapter import adaptar_datos_plza
from plza_images import resolver_fotografia
from plza_media_intelligence import buscar_recursos_noticia
import json
from pathlib import Path
import hashlib

def seleccionar_motor_plza(noticia, motor):

    datos, faltantes = adaptar_datos_plza(
        noticia, motor
    )

    fotografia = resolver_fotografia(datos)

    if not fotografia and motor in (
        "generar_editorial", "generar_photo_mode", "generar_breaking",
        "generar_transferencia", "generar_resultado", "generar_mvp",
        "generar_motor", "generar_declaraciones"
    ):
        try:
            print("[MEDIA] Titular adaptado:", datos.get("titular", ""))
            candidatas = buscar_recursos_noticia(datos)
            if candidatas:
                carpeta = Path("cloud_preview") / "revision_media"
                carpeta.mkdir(parents=True, exist_ok=True)
                titular = str(datos.get("titular", ""))
                clave = hashlib.sha256(titular.encode()).hexdigest()[:16]
                archivo = carpeta / f"{clave}.json"
                archivo.write_text(json.dumps({
                    "titular": titular,
                    "candidatas": candidatas
                }, ensure_ascii=False, indent=2), encoding="utf-8")
                print("[MEDIA] Candidatas pendientes de revision:", len(candidatas))
                print("[MEDIA] Informe:", archivo)
                # Solo revisión privada: no altera la tarjeta de producción.
                from plza_images import descargar_imagen
                from urllib.parse import urlsplit
                from PIL import Image, ImageOps, ImageDraw
                for i, candidata in enumerate(candidatas[:3], 1):
                    url = candidata.get("imagen", "")
                    if urlsplit(url).hostname not in {"upload.wikimedia.org", "thumb.wikimedia.org"} or not candidata.get("autor") or not candidata.get("enlace_licencia"):
                        continue
                    ruta = descargar_imagen(url)
                    if not ruta:
                        continue
                    with Image.open(ruta) as im:
                        mini = ImageOps.contain(im.convert("RGB"), (720, 600))
                    ficha = Image.new("RGB", (800, 700), "#101116")
                    ficha.paste(mini, ((800-mini.width)//2, 45))
                    d = ImageDraw.Draw(ficha)
                    d.text((20, 15), "ARCHIVO - REVISION PRIVADA - NO PUBLICAR", fill="white")
                    d.text((20, 665), f"Candidata {i} | Creditos completos en JSON", fill="white")
                    ficha.save(carpeta / f"{clave}_candidata_{i}.jpg", quality=90)
            else:
                print("[MEDIA] Sin candidatas para revision")
        except Exception as error:
            print("[MEDIA] Busqueda no disponible:", type(error).__name__)
        # Nunca autorizar automáticamente una fotografía de archivo.

    datos.pop("fotografia", None)

    if fotografia:
        datos["fotografia"] = fotografia

    datos, faltantes = adaptar_datos_plza(
        datos, motor
    )

    if not fotografia:
        datos.pop("fotografia", None)

        if motor in (
            "generar_editorial",
            "generar_photo_mode",
            "generar_breaking",
            "generar_transferencia",
            "generar_resultado",
            "generar_mvp",
            "generar_motor",
            "generar_declaraciones"
        ):
            faltantes = list(set(
                faltantes + ["fotografia"]
            ))

    if not faltantes:
        if callable(getattr(plza_graphics, motor, None)):
            return motor, datos

    if fotografia:
        datos, pendientes = adaptar_datos_plza(
            datos, "generar_photo_mode"
        )

        if not pendientes:
            return "generar_photo_mode", datos

    datos, pendientes = adaptar_datos_plza(
        datos, "generar_text_mode"
    )

    if pendientes or not datos.get("titular"):
        raise ValueError(
            "Datos insuficientes para publicar"
        )

    return "generar_text_mode", datos


def renderizar_inteligente_plza(noticia, motor):

    seleccionado, datos = seleccionar_motor_plza(
        noticia, motor
    )

    print("Motor solicitado:", motor)
    print("Motor seleccionado:", seleccionado)

    generador = getattr(
        plza_graphics, seleccionado
    )

    return generador(datos)
