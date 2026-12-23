
import plza_graphics
from plza_adapter import adaptar_datos_plza
from plza_images import resolver_fotografia
from plza_media_intelligence import buscar_recursos_noticia
import json
from pathlib import Path
import hashlib

def componer_editorial(datos, ruta, candidata, revision=True):
    titular = str(datos.get("titular", ""))
    from PIL import Image, ImageOps, ImageDraw, ImageFont
    import textwrap
    from plza_framing import encuadrar
    with Image.open(ruta) as im:
        editorial = encuadrar(im, size=(1080,1350), zona=(0,0,1080,1100)).convert("RGB")
    sombra = Image.new("RGBA", editorial.size)
    sd = ImageDraw.Draw(sombra)
    for y in range(1350):
        a = int(245 * max(0, min(1, (y-680)/420)))
        sd.line((0,y,1080,y), fill=(10,12,17,a))
    editorial = Image.alpha_composite(editorial.convert("RGBA"), sombra).convert("RGB")
    lapiz = ImageDraw.Draw(editorial)
    def fuente(tamano):
        try:
            for ruta_fuente in ("BarlowCondensed-ExtraBold.ttf", "DejaVuSansCondensed-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf", "DejaVuSans-Bold.ttf"):
                try:
                    return ImageFont.truetype(ruta_fuente, tamano)
                except OSError:
                    continue
            return ImageFont.load_default(size=tamano)
        except OSError:
            return ImageFont.load_default(size=tamano)
    import unicodedata
    contexto = " ".join(str(datos.get(k, "")) for k in ("categoria", "categorias", "deporte", "titular", "resumen"))
    contexto = "".join(x for x in unicodedata.normalize("NFD", contexto.lower()) if not unicodedata.combining(x))
    categoria, acento = "DEPORTES", "#D5FF40"
    for nombre, color, claves in (
        ("CICLOCROSS", "#D5FF40", ("ciclocross", "cyclocross", "felipe orts", "loenhout")),
        ("CICLISMO", "#D5FF40", ("ciclismo", "cycling", "ciclista", "pogacar", "vingegaard")),
        ("GOLF", "#D5FF40", ("golf", "mcilroy", "jon rahm")),
        ("FUTBOL", "#D5FF40", ("futbol", "manchester united", "maradona", "jenni hermoso", "chapecoense", "rubiales")),
        ("BALONCESTO", "#FFAA52", ("baloncesto", "nba", "campazzo", "acb")),
        ("TENIS", "#D5FF40", ("tenis", "wimbledon", "alcaraz")),
        ("MOTOR", "#FF6262", ("formula 1", "motogp", "fernando alonso", "indycar", "alex palou")),
    ):
        if any(k in contexto for k in claves):
            categoria, acento = nombre, color
            break
    from plza_media_intelligence import disciplina_noticia
    disciplina = disciplina_noticia(datos)
    if disciplina:
        acento = {"formula 1":"#FF3838","motociclismo":"#FF3838","mma":"#BCA0FF","baloncesto":"#FFAA52","ciclismo":"#42D9E8","tenis":"#E9B84D"}.get(disciplina,"#D5FF40")
        categoria = {"formula 1":"FÓRMULA 1","mma":"MMA","futbol":"FÚTBOL", "motociclismo":"MOTOCICLISMO", "ciclismo":"CICLISMO", "tenis":"TENIS", "baloncesto":"BALONCESTO"}.get(disciplina, categoria)
    try:
        with Image.open(Path(__file__).with_name("logo.png")) as marca:
            marca = ImageOps.contain(marca.convert("RGBA"), (230, 100))
        editorial.paste(marca, (48, 42), marca)
    except (OSError, ValueError):
        lapiz.text((35,30), "PLZA+", font=fuente(43), fill="white", stroke_width=2, stroke_fill="#101116")
    lapiz.rectangle((35,850,45,905), fill=acento)
    lapiz.text((57,850), categoria, font=fuente(32), fill=acento)
    lapiz.text((57,889), "FOTO DE ARCHIVO", font=fuente(19), fill="white")
    medio = str(datos.get("fuente", "")).strip()
    if medio:
        lapiz.text((35, 1178), "FUENTE: " + medio[:65].upper(), font=fuente(22), fill="#CCCCCC")
    lapiz.line((35,1210,1045,1210), fill=acento, width=3)
    for tamano in range(100, 39, -2):
        f = fuente(tamano)
        lineas = []
        linea = ""
        for palabra in titular.upper().split():
            prueba = (linea + " " + palabra).strip()
            if linea and lapiz.textlength(prueba, font=f) > 1000:
                lineas.append(linea)
                linea = palabra
            else:
                linea = prueba
        if linea:
            lineas.append(linea)
        bloque = "\n".join(lineas)
        caja = lapiz.multiline_textbbox((0,0), bloque, font=f, spacing=5)
        if len(lineas) <= 3 and caja[3]-caja[1] <= 250 and caja[2]-caja[0] <= 1000:
            break
    if len(lineas) > 3 or caja[3]-caja[1] > 250 or caja[2]-caja[0] > 1000:
        raise ValueError("Titular no cabe")
    lapiz.multiline_text((35-caja[0], 925-caja[1]), bloque, font=f, fill="white", spacing=5)
    assert 925+caja[3]-caja[1] <= 1175
    credito = str(candidata.get("autor", "")) + " | " + str(candidata.get("licencia", ""))
    lapiz.text((35, 1235), textwrap.shorten(credito, width=90, placeholder="..."), font=fuente(19), fill="#CCCCCC")
    lapiz.text((35, 1290), ("NO PUBLICAR · Creditos completos en JSON" if revision else "PLZA+ · FOTO DE ARCHIVO"), font=fuente(23), fill="#D5FF40")
    return editorial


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
                generadas = 0
                for i, candidata in enumerate(candidatas, 1):
                    if generadas >= 3:
                        break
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
                        editorial = componer_editorial(datos, ruta, candidata, revision=True)
                        editorial.save(carpeta / f"{clave}_editorial_{i}.jpg", quality=93)
                        generadas += 1
                        print("[MEDIA V2] Editorial privado generado:", i)
                        if generadas == 1:
                            print("[EDITORIAL] Recomendada descargable:", i)
                            (carpeta / f"{clave}_decision.json").write_text(json.dumps({"titular":titular,"candidata":i,"archivo":f"{clave}_editorial_{i}.jpg","estado":"REVISION_PENDIENTE"}, ensure_ascii=False, indent=2), encoding="utf-8")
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

    if seleccionado in ("generar_editorial", "generar_photo_mode", "generar_declaraciones", "generar_breaking") and datos.get("fotografia") and datos.get("imagen_autorizada") is True and not datos.get("pagina"):
        creditos = datos.get("creditos_imagen")
        if isinstance(creditos, dict) and all(creditos.get(k) for k in ("autor", "licencia", "enlace_licencia", "origen")):
            try:
                imagen = componer_editorial(datos, datos["fotografia"], creditos, revision=False)
                print("[BETA] Editorial autorizado integrado")
                return imagen
            except Exception as error:
                print("[BETA] Alternativa de texto:", type(error).__name__)
        datos.pop("fotografia", None)
        datos.pop("imagen", None)
        datos, _ = adaptar_datos_plza(datos, "generar_text_mode")
        return plza_graphics.generar_text_mode(datos)

    return generador(datos)
