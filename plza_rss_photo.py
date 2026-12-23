import os
import json
import hashlib
from pathlib import Path
from urllib.parse import urlsplit
import requests
from plza_lab import CANAL_LAB, clave_enlace, historial_lab
from plza_photo_delivery import CANDIDATA
from plza_renderer import componer_editorial
from plza_images import descargar_imagen
from plza_media_intelligence import normalizar
from plza_engine import recopilar_noticias

def ejecutar():
    if os.environ.get("PLZA_APPROVAL") != "APROBAR RSS VINGEGAARD":
        raise RuntimeError("Aprobacion requerida")
    token = os.environ.get("DISCORD_TOKEN")
    if not token or os.environ.get("PLZA_TEST_CHANNEL_ID") != CANAL_LAB:
        raise RuntimeError("Canal incorrecto")
    # Only the exact previously reviewed headline; never substitute another story.
    objetivo = "ya no veo a vingegaard como hace 3 o 4 anos"
    noticias = [n for n in recopilar_noticias() if normalizar(n.get("titular","")).strip(' "“”«»') == objetivo]
    if len(noticias) != 1:
        raise RuntimeError("Noticia aprobada ausente o ambigua en RSS; no se publica")
    noticia = noticias[0]
    enlace = noticia["enlace"]
    if urlsplit(enlace).scheme != "https" or not urlsplit(enlace).hostname:
        raise RuntimeError("Enlace invalido")
    clave = clave_enlace(enlace)
    if clave in historial_lab(token):
        print("[RSS PHOTO] Noticia ya publicada; no se duplica")
        return
    ruta = descargar_imagen(CANDIDATA["imagen"])
    if not ruta:
        raise RuntimeError("Imagen no disponible")
    carpeta = Path("cloud_preview/photo_delivery")
    carpeta.mkdir(parents=True, exist_ok=True)
    archivo = carpeta / "rss_editorial.jpg"
    componer_editorial(noticia, ruta, CANDIDATA, revision=False).save(archivo, quality=94)
    payload = {
        "content": "Fuente: " + noticia["fuente"] + " · Foto: " + CANDIDATA["autor"] + " · CC BY-SA 4.0 · Adaptación gráfica bajo la misma licencia.",
        "flags": 4, "allowed_mentions": {"parse": []},
        "nonce": hashlib.sha256(clave.encode()).hexdigest()[:25], "enforce_nonce": True,
        "components": [{"type":1,"components":[
            {"type":2,"style":5,"label":"Leer noticia completa","url":enlace},
            {"type":2,"style":5,"label":"Créditos","url":CANDIDATA["origen"]},
            {"type":2,"style":5,"label":"Licencia","url":CANDIDATA["enlace_licencia"]}
        ]}]
    }
    with archivo.open("rb") as f:
        r = requests.post(f"https://discord.com/api/v10/channels/{CANAL_LAB}/messages", headers={"Authorization":f"Bot {token}"}, data={"payload_json":json.dumps(payload)}, files={"files[0]":(archivo.name,f,"image/jpeg")}, timeout=(10,60), allow_redirects=False)
    if r.status_code not in (200,201):
        raise RuntimeError(f"Discord HTTP {r.status_code}")
    m = r.json()
    if m.get("channel_id") != CANAL_LAB or not m.get("attachments") or not m.get("id"):
        raise RuntimeError("Respuesta inesperada")
    print("[RSS PHOTO] Confirmada:", m["id"])

if __name__ == "__main__":
    ejecutar()
