import os
import json
from pathlib import Path
from urllib.parse import urlsplit, parse_qsl, urlencode, urlunsplit
import hashlib
import requests
import plza_engine
import plza_graphics

CANAL_LAB = "1585284327686545458"

def clave_enlace(url):
    p = urlsplit(url)
    query = sorted((k, v) for k, v in parse_qsl(p.query) if not k.lower().startswith("utm_") and k.lower() not in ("fbclid", "gclid"))
    return urlunsplit(("https", p.netloc.lower(), p.path.rstrip("/") or "/", urlencode(query), ""))

def historial_lab(token, canal=CANAL_LAB):
    base = f"https://discord.com/api/v10/channels/{canal}/messages"
    vistos = set()
    antes = None
    for _ in range(10):
        params = {"limit": 100}
        if antes:
            params["before"] = antes
        r = requests.get(base, headers={"Authorization": f"Bot {token}"}, params=params, timeout=30, allow_redirects=False)
        if r.status_code != 200:
            raise RuntimeError(f"No se pudo verificar historial: HTTP {r.status_code}")
        mensajes = r.json()
        for m in mensajes:
            contenido = m.get("content", "").strip()
            if contenido.startswith("https://") and not any(c.isspace() for c in contenido):
                vistos.add(clave_enlace(contenido))
            for fila in m.get("components", []):
                for boton in fila.get("components", []):
                    if boton.get("url"):
                        vistos.add(clave_enlace(boton["url"]))
            for embed in m.get("embeds", []):
                if embed.get("url"):
                    vistos.add(clave_enlace(embed["url"]))
        if len(mensajes) < 100:
            return vistos
        antes = mensajes[-1]["id"]
    raise RuntimeError("Historial superior a 1000 mensajes; requiere almacenamiento persistente")

def ejecutar():
    canal = os.environ.get("PLZA_TEST_CHANNEL_ID")
    token = os.environ.get("DISCORD_TOKEN")
    if canal != CANAL_LAB or not token:
        raise RuntimeError("Credenciales de laboratorio ausentes o canal incorrecto")
    vistos = historial_lab(token)
    print('[LAB] Enlaces previos:', len(vistos))
    noticias = plza_engine.recopilar_noticias()
    if not noticias:
        raise RuntimeError('No se recibieron noticias RSS')
    noticia = next((n for n in noticias if n.get("titular") and n.get("fuente") and urlsplit(n.get("enlace", "")).scheme == "https" and urlsplit(n["enlace"]).hostname and clave_enlace(n["enlace"]) not in vistos), None)
    if not noticia:
        print("[LAB] Sin novedades aptas; no se envia nada")
        return
    # Solo texto: ninguna fotografia externa ni propuesta pendiente de revision.
    datos = dict(titular=noticia["titular"], resumen="", fuente=noticia["fuente"], color="#D5FF40", etiqueta="ACTUALIDAD", competicion="ACTUALIDAD DEPORTIVA", pagina=None)
    from plza_adapter import adaptar_datos_plza
    datos, faltantes = adaptar_datos_plza(datos, "generar_text_mode")
    if faltantes:
        raise RuntimeError("Datos insuficientes para tarjeta")
    carpeta = Path("cloud_preview/laboratorio")
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / "noticia.jpg"
    plza_graphics.generar_text_mode(datos).convert("RGB").save(ruta, quality=94)
    # RC2: revision fotografica privada, sin alterar el envio de texto.
    if os.environ.get("PLZA_PHOTO_REVIEW") == "1":
        try:
            from plza_renderer import seleccionar_motor_plza
            muestras = [noticia]
            claves = {clave_enlace(noticia["enlace"])}
            for candidata in noticias:
                enlace = candidata.get("enlace", "")
                if not candidata.get("titular") or urlsplit(enlace).scheme != "https":
                    continue
                clave = clave_enlace(enlace)
                if clave in claves:
                    continue
                muestras.append(candidata)
                claves.add(clave)
                if len(muestras) >= 3:
                    break
            for muestra in muestras:
                print("[PHOTO REVIEW] Muestra:", muestra["titular"])
                try:
                    seleccionar_motor_plza({**datos, **muestra, "imagen_autorizada": False}, "generar_editorial")
                except Exception as error:
                    print("[PHOTO REVIEW] Muestra fallida:", type(error).__name__)
        except Exception as error:
            print("[PHOTO REVIEW]", type(error).__name__)
    paquete = plza_engine.preparar_paquete_plza(noticia["titular"], [str(ruta)], noticia["fuente"], enlace=noticia["enlace"], prueba=True)
    payload = plza_engine.preparar_payload_discord_plza(paquete)
    # Boton nativo de enlace, sin URL visible ni previsualizacion externa.
    payload = {
        "content": "🧪 PRUEBA INTERNA · Fuente: " + noticia["fuente"],
        "allowed_mentions": {"parse": []},
        "flags": 4,
        "components": [{"type": 1, "components": [
            {"type": 2, "style": 5, "label": "Leer noticia completa", "url": noticia["enlace"]}
        ]}]
    }
    payload["nonce"] = hashlib.sha256(clave_enlace(noticia["enlace"]).encode()).hexdigest()[:25]
    payload["enforce_nonce"] = True
    with ruta.open("rb") as archivo:
        respuesta = requests.post(
            f"https://discord.com/api/v10/channels/{CANAL_LAB}/messages",
            headers={"Authorization": f"Bot {token}"},
            data={"payload_json": json.dumps(payload)},
            files={"files[0]": (ruta.name, archivo, "image/jpeg")},
            timeout=(10, 60), allow_redirects=False)
    if respuesta.status_code not in (200, 201):
        raise RuntimeError(f"Discord HTTP {respuesta.status_code}; no reintentar automaticamente")
    mensaje = respuesta.json()
    if mensaje.get("channel_id") != CANAL_LAB or not mensaje.get("id") or not mensaje.get("attachments"):
        raise RuntimeError("Respuesta inesperada de Discord; comprobar canal antes de repetir")
    (carpeta / "resultado.json").write_text(json.dumps({"mensaje_id": mensaje["id"], "canal": CANAL_LAB, "noticia_id": noticia["id"], "creditos_imagen": []}, indent=2), encoding="utf-8")
    print("[LAB] Mensaje confirmado:", mensaje["id"])

if __name__ == "__main__":
    ejecutar()
