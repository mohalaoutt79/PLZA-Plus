import os
import json
from pathlib import Path
from urllib.parse import urlsplit
import requests
import plza_engine
import plza_graphics

CANAL_LAB = "1585284327686545458"

def ejecutar():
    canal = os.environ.get("PLZA_TEST_CHANNEL_ID")
    token = os.environ.get("DISCORD_TOKEN")
    if canal != CANAL_LAB or not token:
        raise RuntimeError("Credenciales de laboratorio ausentes o canal incorrecto")
    noticias = plza_engine.recopilar_noticias()
    noticia = next((n for n in noticias if n.get("titular") and n.get("fuente") and urlsplit(n.get("enlace", "")).scheme == "https" and urlsplit(n["enlace"]).hostname), None)
    if not noticia:
        raise RuntimeError("No hay noticia apta")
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
    payload["nonce"] = str(os.environ.get("GITHUB_RUN_ID", "0"))[:25]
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
