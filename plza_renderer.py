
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
                    # Editorial privado: nunca se devuelve al motor de publicación.
                    try:
                        from PIL import ImageFont
                        import textwrap
                        from plza_framing import encuadrar
                        with Image.open(ruta) as im:
                            editorial = encuadrar(im, size=(1080,1350), zona=(0,90,1080,1000)).convert("RGB")
                        sombra = Image.new("RGBA", editorial.size)
                        sd = ImageDraw.Draw(sombra)
                        for y in range(1350):
                            a = int(245 * max(0, min(1, (y-700)/400)))
                            sd.line((0,y,1080,y), fill=(10,12,17,a))
                        editorial = Image.alpha_composite(editorial.convert("RGBA"), sombra).convert("RGB")
                        lapiz = ImageDraw.Draw(editorial)
                        def fuente(tamano):
                            try:
                                return ImageFont.truetype("DejaVuSans-Bold.ttf", tamano)
                            except OSError:
                                return ImageFont.load_default(size=tamano)
                        lapiz.rounded_rectangle((30,25,220,90), radius=12, fill="#101116")
                        lapiz.text((47,31), "PLZA+", font=fuente(43), fill="white")
                        lapiz.rounded_rectangle((30,855,380,905), radius=8, fill="#D5FF40")
                        lapiz.text((45,865), "FOTO DE ARCHIVO", font=fuente(25), fill="#101116")
                        for tamano in range(68, 23, -2):
                            f = fuente(tamano)
                            lineas = []
                            linea = ""
                            for palabra in titular.split():
                                prueba = (linea + " " + palabra).strip()
                                if linea and lapiz.textlength(prueba, font=f) > 1000:
                                    lineas.append(linea)
                                    linea = palabra
                                else:
                                    linea = prueba
                            if linea:
                                lineas.append(linea)
                            bloque = "\n".join(lineas)
                            caja = lapiz.multiline_textbbox((0,0), bloque, font=f, spacing=8)
                            if caja[3]-caja[1] <= 275 and caja[2]-caja[0] <= 1000:
                                break
                        lapiz.multiline_text((35, 925), bloque, font=f, fill="white", spacing=8)
                        credito = str(candidata.get("autor", "")) + " | " + str(candidata.get("licencia", ""))
                        lapiz.text((35, 1235), textwrap.shorten(credito, width=90, placeholder="..."), font=fuente(19), fill="#CCCCCC")
                        lapiz.text((35, 1290), "NO PUBLICAR · Creditos completos en JSON", font=fuente(23), fill="#D5FF40")
                        editorial.save(carpeta / f"{clave}_editorial_{i}.jpg", quality=93)
                        print("[MEDIA V2] Editorial privado generado:", i)
                    except Exception as error:
                        print("[MEDIA V2] Error de previsualizacion:", type(error).__name__)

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
