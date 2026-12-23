import os, json, hashlib
from pathlib import Path
from urllib.parse import urlsplit
import requests
from plza_lab import CANAL_LAB, clave_enlace, historial_lab
from plza_engine import recopilar_noticias
from plza_media_intelligence import buscar_recursos_noticia
from plza_renderer import componer_editorial
from plza_images import descargar_imagen

def codigo(n, f):
    datos = [clave_enlace(n["enlace"]), n["titular"], n["fuente"]] + [f.get(k,"") for k in ("imagen","autor","licencia","enlace_licencia","origen")]
    return hashlib.sha256(json.dumps(datos, ensure_ascii=False).encode()).hexdigest()[:24]

def valida(f):
    return all(f.get(k) for k in ("imagen","autor","licencia","enlace_licencia","origen")) and urlsplit(f["imagen"]).scheme == "https" and urlsplit(f["imagen"]).hostname in ("upload.wikimedia.org","thumb.wikimedia.org") and urlsplit(f["origen"]).hostname == "commons.wikimedia.org" and urlsplit(f["enlace_licencia"]).hostname == "creativecommons.org" and f["licencia"].upper().startswith("CC BY-SA")

def ejecutar():
    token = os.environ.get("DISCORD_TOKEN")
    if not token or os.environ.get("PLZA_TEST_CHANNEL_ID") != CANAL_LAB:
        raise RuntimeError("Canal incorrecto")
    orden = os.environ.get("PLZA_APPROVAL","")
    vistos = historial_lab(token)
    carpeta = Path("cloud_preview/photo_delivery")
    carpeta.mkdir(parents=True, exist_ok=True)
    propuestas = []
    noticias = recopilar_noticias()
    print("[APPROVAL] Noticias RSS:", len(noticias), "Enlaces previos:", len(vistos))
    elegibles = 0
    for n in noticias:
        if elegibles >= 20:
            break
        if not n.get("titular") or not n.get("fuente") or urlsplit(n.get("enlace","")).scheme != "https" or not urlsplit(n["enlace"]).hostname or clave_enlace(n["enlace"]) in vistos:
            continue
        elegibles += 1
        print("[APPROVAL] Evaluando:", n["titular"])
        for f in buscar_recursos_noticia(n)[:3]:
            if not valida(f):
                print("[APPROVAL] Metadatos o licencia no admitidos:", f.get("titulo", ""))
                continue
            id_ = codigo(n,f)
            if orden != "PROPUESTAS" and orden != "APROBAR " + id_:
                continue
            ruta = descargar_imagen(f["imagen"])
            if not ruta:
                continue
            archivo = carpeta / (id_ + ".jpg")
            componer_editorial(n,ruta,f,revision=orden=="PROPUESTAS").save(archivo,quality=94)
            propuestas.append({"codigo":id_,"titular":n["titular"],"enlace":n["enlace"],"fuente":n["fuente"],"foto":f})
            if orden == "PROPUESTAS":
                print("[APPROVAL] APROBAR",id_,n["titular"])
                continue
            if clave_enlace(n["enlace"]) in historial_lab(token):
                raise RuntimeError("Noticia ya publicada")
            payload = {"content":"Fuente: "+n["fuente"]+" · Foto: "+f["autor"]+" · "+f["licencia"]+" · Adaptación gráfica bajo la misma licencia.","flags":4,"allowed_mentions":{"parse":[]},"nonce":hashlib.sha256(clave_enlace(n["enlace"]).encode()).hexdigest()[:25],"enforce_nonce":True,"components":[{"type":1,"components":[{"type":2,"style":5,"label":"Leer noticia completa","url":n["enlace"]},{"type":2,"style":5,"label":"Créditos","url":f["origen"]},{"type":2,"style":5,"label":"Licencia","url":f["enlace_licencia"]}]}]}
            with archivo.open("rb") as a:
                r = requests.post(f"https://discord.com/api/v10/channels/{CANAL_LAB}/messages",headers={"Authorization":f"Bot {token}"},data={"payload_json":json.dumps(payload)},files={"files[0]":(archivo.name,a,"image/jpeg")},timeout=(10,60),allow_redirects=False)
            if r.status_code not in (200,201):
                raise RuntimeError(f"Discord HTTP {r.status_code}")
            m = r.json()
            if m.get("channel_id") != CANAL_LAB or not m.get("attachments") or not m.get("id"):
                raise RuntimeError("Respuesta inesperada")
            print("[APPROVAL] Publicada:",m["id"])
            return
        if orden == "PROPUESTAS" and len(propuestas)>=3:
            break
    (carpeta/"propuestas.json").write_text(json.dumps(propuestas,ensure_ascii=False,indent=2),encoding="utf-8")
    if orden != "PROPUESTAS":
        raise RuntimeError("Propuesta no disponible o modificada; generar otra revision")
    print("[APPROVAL] Propuestas:",len(propuestas), "Noticias elegibles evaluadas:", elegibles)
    if not propuestas:
        print("[APPROVAL] SIN PROPUESTAS: ninguna foto apta para revision")

if __name__ == "__main__":
    ejecutar()
