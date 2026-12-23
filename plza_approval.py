import os, json, hashlib
from pathlib import Path
from urllib.parse import urlsplit
import requests
from plza_lab import CANAL_LAB, clave_enlace, historial_lab
from plza_engine import recopilar_noticias
from plza_media_intelligence import buscar_recursos_noticia
from plza_renderer import componer_editorial
from plza_images import descargar_imagen
from PIL import Image, ImageDraw, ImageFont
from plza_media_intelligence import disciplina_noticia

def grafica(n, revision):
    im = Image.new("RGB", (1080,1350), "#10151d")
    d = ImageDraw.Draw(im)
    deporte = disciplina_noticia(n) or "deportes"
    color = {"futbol":"#D5FF40","motociclismo":"#FF554F","ciclismo":"#42D9E8","tenis":"#E9B84D","baloncesto":"#FF9354"}.get(deporte,"#D5FF40")
    def font(t):
        return ImageFont.truetype("DejaVuSans-Bold.ttf", t)
    for i in range(12):
        d.ellipse((300+i*42,-280+i*42,1500-i*42,920-i*42),outline="#28333e",width=3)
    d.polygon([(0,520),(1080,120),(1080,390),(0,790)],fill="#202c38")
    d.rectangle((45,45,250,112),fill=color)
    d.text((58,49),"PLZA+",font=font(46),fill="#10151d")
    d.text((48,160),deporte.upper(),font=font(32),fill=color)
    d.text((48,610),"ACTUALIDAD  /  GRÁFICO EDITORIAL",font=font(26),fill=color)
    for size in range(78,19,-2):
        f=font(size); lines=[]; line=""
        for word in n["titular"].upper().split():
            test=(line+" "+word).strip()
            if line and d.textlength(test,font=f)>980:
                lines.append(line); line=word
            else: line=test
        lines.append(line)
        if len(lines)*(size+10)<=490 and all(d.textlength(x,font=f)<=980 for x in lines): break
    else: raise RuntimeError("Titular no cabe")
    for i,line in enumerate(lines): d.text((48,680+i*(size+10)),line,font=f,fill="white")
    d.line((48,1190,1032,1190),fill=color,width=3)
    d.text((48,1210),n["fuente"][:65],font=font(24),fill="white")
    d.text((48,1270),"NO PUBLICAR · REVISIÓN" if revision else "PLZA+ · DISEÑO PROPIO",font=font(22),fill=color)
    return im

def codigo(n, f):
    datos = [clave_enlace(n["enlace"]), n["titular"], n["fuente"]] + [f.get(k,"") for k in ("imagen","autor","licencia","enlace_licencia","origen","tipo_imagen")]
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
        candidatas = buscar_recursos_noticia(n)[:12]
        candidatas.append({"tipo_imagen":"GRAFICA_PROPIA_V1"})
        for f in candidatas:
            if orden == "PROPUESTAS" and len(propuestas) >= 5:
                break
            propia = f.get("tipo_imagen") == "GRAFICA_PROPIA_V1"
            if not propia and not valida(f):
                print("[APPROVAL] Metadatos o licencia no admitidos:", f.get("titulo", ""))
                continue
            id_ = codigo(n,f)
            if orden != "PROPUESTAS" and orden != "APROBAR " + id_:
                continue
            archivo = carpeta / (id_ + ".jpg")
            if propia:
                grafica(n, orden=="PROPUESTAS").save(archivo,quality=94)
            else:
                ruta = descargar_imagen(f["imagen"])
                if not ruta:
                    continue
                componer_editorial(n,ruta,f,revision=orden=="PROPUESTAS").save(archivo,quality=94)
            propuestas.append({"codigo":id_,"titular":n["titular"],"enlace":n["enlace"],"fuente":n["fuente"],"foto":f})
            if orden == "PROPUESTAS":
                print("[APPROVAL] APROBAR",id_,n["titular"])
                continue
            if clave_enlace(n["enlace"]) in historial_lab(token):
                raise RuntimeError("Noticia ya publicada")
            if propia:
                payload = {"content":"Fuente: "+n["fuente"]+" · Diseño propio PLZA+","flags":4,"allowed_mentions":{"parse":[]},"nonce":hashlib.sha256(clave_enlace(n["enlace"]).encode()).hexdigest()[:25],"enforce_nonce":True,"components":[{"type":1,"components":[{"type":2,"style":5,"label":"Leer noticia completa","url":n["enlace"]}]}]}
            else:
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
