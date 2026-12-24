import os, json, hashlib, math, random, re, unicodedata
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit
import requests
from plza_lab import CANAL_LAB, clave_enlace, historial_lab
from plza_engine import recopilar_noticias
from plza_media_intelligence import buscar_recursos_noticia
from plza_renderer import componer_editorial
from plza_images import descargar_imagen
from PIL import Image, ImageDraw, ImageFont, ImageColor, ImageOps
from plza_media_intelligence import disciplina_noticia

CINEMA = {
    "formula 1": ("FÓRMULA 1","#C92935","f1_01.png"),
    "futbol": ("FÚTBOL","#167D45","futbol_01.png"),
    "baloncesto": ("BALONCESTO","#C45B17","baloncesto_01.png"),
    "tenis": ("TENIS","#397B19","tenis_01.png"),
    "ciclismo": ("CICLISMO","#087C92","ciclismo_01.png"),
    "motociclismo": ("MOTOCICLISMO","#C92935","motociclismo_01.png"),
}

def grafica_cinema(n, revision, deporte):
    nombre, color, archivo = CINEMA[deporte]
    ruta = Path(archivo)
    if not ruta.is_file():
        raise RuntimeError(f"Falta {ruta}")
    with Image.open(ruta) as original:
        im = ImageOps.fit(original.convert("RGB"), (1080,1350), method=Image.Resampling.LANCZOS)
    sombra = Image.new("RGBA", im.size)
    sd = ImageDraw.Draw(sombra)
    for y in range(820,1350):
        sd.line((0,y,1080,y), fill=(255,255,255,int(255*min(1,(y-820)/55))))
    im = Image.alpha_composite(im.convert("RGBA"), sombra).convert("RGB")
    d = ImageDraw.Draw(im)
    def font(size):
        for p in (Path("BarlowCondensed-ExtraBold.ttf"), Path("fonts/BarlowCondensed-ExtraBold.ttf"), Path("assets/fonts/BarlowCondensed-ExtraBold.ttf")):
            if p.is_file():
                return ImageFont.truetype(str(p),size)
        return ImageFont.truetype("DejaVuSans-Bold.ttf",size)
    with Image.open("logo.png") as original_logo:
        logo = original_logo.convert("RGBA")
        logo.thumbnail((230,100), Image.Resampling.LANCZOS)
        im.paste(logo,(48,42),logo)
    d = ImageDraw.Draw(im)
    d.rectangle((48,875,58,905),fill=color)
    d.text((74,875),nombre+"  /  ACTUALIDAD",font=font(30),fill="#142239")
    for size in range(88,39,-2):
        f=font(size); lines=[]; line=""
        for word in n["titular"].upper().split():
            test=(line+" "+word).strip()
            if line and d.textlength(test,font=f)>980:
                lines.append(line); line=word
            else: line=test
        lines.append(line)
        if len(lines)<=3 and len(lines)*(size+5)<=260 and all(d.textlength(x,font=f)<=980 for x in lines): break
    else: raise RuntimeError("Titular CINEMA no cabe")
    for i,line in enumerate(lines):
        d.text((48,920+i*(size+5)),line,font=f,fill="#142239")
    d.line((48,1200,1032,1200),fill=color,width=3)
    d.text((48,1215),n["fuente"][:65],font=font(24),fill="#142239")
    d.text((48,1260),"ILUSTRACIÓN EDITORIAL GENERADA CON IA",font=font(27),fill="#142239")
    if revision: d.text((48,1300),"NO PUBLICAR · REVISIÓN",font=font(22),fill="#A12626")
    return im

def grafica_foto(n, ruta, candidata, revision=True):
    deporte = disciplina_noticia(n) or ("futbol" if re.search(r"\blewandowski\b", n.get("titular",""), re.I) else "deportes")
    nombre, color, _ = CINEMA.get(deporte, ("DEPORTES","#142239",""))
    color = "#D5FF40"
    with Image.open(ruta) as original:
        im = Image.new("RGB",(1080,1350),"#10151d")
        foto = ImageOps.fit(ImageOps.exif_transpose(original).convert("RGB"),(1080,850),method=Image.Resampling.LANCZOS)
        im.paste(foto,((1080-foto.width)//2,(850-foto.height)//2))
    fade = ImageDraw.Draw(im)
    for y in range(720,850):
        alpha = (y-720)/129
        strip = im.crop((0,y,1080,y+1))
        im.paste(Image.blend(strip, Image.new("RGB",strip.size,"#10151d"),alpha),(0,y))
    def font(size):
        p = Path("BarlowCondensed-ExtraBold.ttf")
        return ImageFont.truetype(str(p) if p.is_file() else "DejaVuSans-Bold.ttf",size)
    with Image.open("logo.png") as original_logo:
        logo = original_logo.convert("RGBA")
        logo.thumbnail((230,100),Image.Resampling.LANCZOS)
        im.paste(logo,(48,42),logo)
    d = ImageDraw.Draw(im)
    d.rectangle((48,875,58,905),fill=color)
    d.text((74,875),nombre+"  /  FOTO DE ARCHIVO",font=font(30),fill=color)
    for size in range(88,19,-2):
        f=font(size); lines=[]; line=""
        for word in n["titular"].upper().split():
            test=(line+" "+word).strip()
            if line and d.textlength(test,font=f)>980:
                lines.append(line); line=word
            else: line=test
        lines.append(line)
        if len(lines)*(size+5)<=255 and all(d.textlength(x,font=f)<=980 for x in lines): break
    else: raise RuntimeError("Titular no cabe")
    for i,line in enumerate(lines):
        d.text((48,920+i*(size+5)),line,font=f,fill="white")
    d.line((48,1200,1032,1200),fill=color,width=3)
    d.text((48,1215),n["fuente"][:65],font=font(24),fill="white")
    credito = candidata["autor"]+" · "+candidata["licencia"]
    d.text((48,1255),credito[:95],font=font(22),fill="white")
    d.text((48,1300),"NO PUBLICAR · REVISIÓN" if revision else "PLZA+ · FOTO DE ARCHIVO",font=font(22),fill="white")
    return im

def normalizar_texto(t):
    return "".join(c for c in unicodedata.normalize("NFKD",t.lower()) if not unicodedata.combining(c))

def noticia_delicada(n):
    return bool(re.search(r"\b(?:acoso|abusos?|agresion(?:es)?|violacion(?:es)?|maltrato|denunci\w*|conden\w*|delitos?|muerte|fallec\w*|tragedia|carcel|sancion\w*|drogas?|trafico|prision|detenid\w*)\b",normalizar_texto(n.get("titular",""))))

def fondo_cinema(n):
    deporte = disciplina_noticia(n)
    if deporte not in CINEMA or not Path(CINEMA[deporte][2]).is_file():
        return None
    if noticia_delicada(n):
        return None
    if deporte == "formula 1" and not re.search(r"\b(carrera|circuito|gran premio|clasificaci[oó]n|pole|parrilla|vuelta|monoplaza|neum[aá]ticos)\b",n.get("titular","").lower()):
        return None
    return deporte

def grafica(n, revision):
    if fondo_cinema(n):
        return grafica_cinema(n, revision, fondo_cinema(n))
    im = Image.new("RGB", (1080,1350), "#10151d")
    d = ImageDraw.Draw(im)
    deporte = disciplina_noticia(n) or "deportes"
    color = {"futbol":"#D5FF40","motociclismo":"#FF554F","ciclismo":"#42D9E8","tenis":"#E9B84D","baloncesto":"#FF9354","formula 1":"#FF554F","mma":"#BCA0FF"}.get(deporte,"#D5FF40")
    def font(t):
        return ImageFont.truetype("DejaVuSans-Bold.ttf", t)
    rng = random.Random(hashlib.sha256(n["titular"].encode()).hexdigest())
    variante = rng.randrange(5)
    rgb = ImageColor.getrgb(color)
    for y in range(780):
        t = (1-y/780)*0.20
        d.line((0,y,1080,y),fill=tuple(int(16*(1-t)+v*t) for v in rgb))
    for i in range(18):
        x = rng.randrange(-500,1300)
        d.line((x,0,x+600,780),fill="#29343e",width=2)
    cx, cy = 540 + (variante-2)*35, 405
    if deporte == "formula 1":
        # Stylized overhead racing car, not a depiction of a real vehicle.
        for x in (cx-145,cx+85):
            for y in (cy-150,cy+110):
                d.rounded_rectangle((x,y,x+60,y+105),radius=15,fill="#080b10",outline="#89939e",width=4)
        d.polygon([(cx-100,cy-210),(cx+100,cy-210),(cx+42,cy-120),(cx+80,cy+145),(cx+145,cy+190),(cx-145,cy+190),(cx-80,cy+145),(cx-42,cy-120)],fill=color)
        d.ellipse((cx-38,cy-45,cx+38,cy+60),fill="#10151d")
    elif deporte == "mma":
        for rad in (245,205,170):
            pts=[(cx+rad*math.cos(math.pi/8+i*math.pi/4),cy+rad*math.sin(math.pi/8+i*math.pi/4)) for i in range(8)]
            d.polygon(pts,outline=color,width=7)
        for i in range(-4,5):
            d.line((cx+i*40,cy-130,cx+i*40,cy+130),fill="#394451",width=2)
    elif deporte == "futbol":
        d.rounded_rectangle((cx-365,cy-210,cx+365,cy+210),radius=8,outline=color,width=6)
        d.line((cx,cy-210,cx,cy+210),fill=color,width=5)
        d.ellipse((cx-85,cy-85,cx+85,cy+85),outline=color,width=5)
        for x in (cx-365,cx+230):
            d.rectangle((x,cy-110,x+135,cy+110),outline=color,width=5)
    elif deporte == "ciclismo":
        for x in (cx-170,cx+170):
            d.ellipse((x-120,cy-30,x+120,cy+210),outline=color,width=10)
        d.line([(cx-170,cy+90),(cx-55,cy-90),(cx+30,cy+90),(cx-170,cy+90),(cx+100,cy-90),(cx+170,cy+90)],fill=color,width=12)
    elif deporte in ("tenis","baloncesto"):
        d.ellipse((cx-200,cy-200,cx+200,cy+200),outline=color,width=12)
        d.arc((cx-140,cy-200,cx+140,cy+200),90,270,fill=color,width=8)
        d.arc((cx-140,cy-200,cx+140,cy+200),270,90,fill=color,width=8)
        d.line((cx-200,cy,cx+200,cy),fill=color,width=8)
    else:
        for i in range(5):
            d.ellipse((cx-210+i*30,cy-210+i*30,cx+210-i*30,cy+210-i*30),outline=color,width=4)
    for y in range(560,790):
        # Darken lower artwork to preserve headline contrast.
        t=(y-560)/230
        d.line((0,y,1080,y),fill=tuple(int(v*(1-t)+16*t) for v in (30,39,48)))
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
    datos = ["RC3-VISUAL3", clave_enlace(n["enlace"]), n["titular"], n["fuente"]] + [f.get(k,"") for k in ("imagen","autor","licencia","enlace_licencia","origen","tipo_imagen","asset_sha256")]
    return hashlib.sha256(json.dumps(datos, ensure_ascii=False).encode()).hexdigest()[:24]

def valida(f):
    return all(f.get(k) for k in ("imagen","autor","licencia","enlace_licencia","origen")) and urlsplit(f["imagen"]).scheme == "https" and urlsplit(f["imagen"]).hostname in ("upload.wikimedia.org","thumb.wikimedia.org") and urlsplit(f["origen"]).hostname == "commons.wikimedia.org" and urlsplit(f["enlace_licencia"]).hostname == "creativecommons.org" and f["licencia"].upper().startswith("CC BY-SA")

def tipo_noticia(n):
    t = normalizar_texto(n.get("titular",""))
    reglas = [
        ("DIRECTO", r"\b(?:en directo|en vivo|minuto a minuto)\b"),
        ("FICHAJE", r"\b(?:fichaj\w*|traspas\w*|renov\w*|mercado|orbita)\b"),
        ("LESION", r"\b(?:lesion\w*|baja medica)\b"),
        ("DECLARACION", r"\b(?:declara\w*|entrevista|se pronuncia|afirma|explica)\b"),
        ("RESULTADO", r"\b(?:vence|derrota|gana|empata|cae ante|victoria)\b|\b\d+\s*[-:]\s*\d+\b"),
        ("MARCA", r"\b(?:nike|adidas|puma|patrocin\w*)\b"),
    ]
    return next((nombre for nombre, patron in reglas if re.search(patron,t)), "ACTUALIDAD")

def comentario_editorial(n):
    deporte = disciplina_noticia(n)
    emoji = {"futbol":"⚽","baloncesto":"🏀","tenis":"🎾","ciclismo":"🚴","formula 1":"🏎️","motociclismo":"🏍️"}.get(deporte,"📰")
    tipo = tipo_noticia(n)
    titular = n.get("titular","")
    if "?" in titular:
        frase = "Un tema que da para debatir. ¿Qué opináis?"
    else:
        opciones = {
            "FICHAJE": "¿Qué os parece este movimiento del mercado?",
            "RESULTADO": "¿Qué valoración hacéis del resultado?",
            "DECLARACION": "¿Estáis de acuerdo con estas declaraciones?",
            "DIRECTO": "Seguid la actualidad en el enlace de la noticia.",
            "MARCA": "¿Qué opináis de esta novedad?",
            "LESION": "Pendientes de las próximas novedades.",
            "ACTUALIDAD": "¿Qué os parece esta noticia?"
        }
        frase = opciones.get(tipo, opciones["ACTUALIDAD"])
    return emoji + " " + frase

def clave_evento(n):
    t = normalizar_texto(n.get("titular",""))
    t = re.sub(r"\b(?:en directo|en vivo|minuto a minuto)\b","",t)
    return " ".join(re.findall(r"\w+",t))

from plza_event_photo import buscar_evento, referencias_originales
from plza_original import foto_original_autorizada
from plza_direct import preparar_direct, preparar_clips

def ejecutar():
    token = os.environ.get("DISCORD_TOKEN")
    orden = os.environ.get("PLZA_APPROVAL","")
    canal = "1582505292535435434" if orden == "DEPORTES FOTO" else CANAL_LAB
    if not token or (orden != "DEPORTES FOTO" and os.environ.get("PLZA_TEST_CHANNEL_ID") != CANAL_LAB):
        raise RuntimeError("Canal incorrecto")
    vistos = historial_lab(token, canal)
    carpeta = Path("cloud_preview/photo_delivery")
    carpeta.mkdir(parents=True, exist_ok=True)
    propuestas = []
    referencias = []
    direct = []
    clips = []
    pendientes = []
    noticias = recopilar_noticias()
    print("[APPROVAL] Noticias RSS:", len(noticias), "Enlaces previos:", len(vistos))
    elegibles = 0
    eventos = set()
    for n in noticias:
        if elegibles >= 60:
            break
        if not n.get("titular") or not n.get("fuente") or urlsplit(n.get("enlace","")).scheme != "https" or not urlsplit(n["enlace"]).hostname or clave_enlace(n["enlace"]) in vistos:
            continue
        evento = clave_evento(n)
        if evento in eventos:
            print("[EVENT] Duplicado en esta ejecución:", n["titular"])
            continue
        eventos.add(evento)
        if orden == "PROPUESTAS":
            d = preparar_direct(n)
            if d:
                direct.append({"titular":n["titular"],"payload":d})
            v = preparar_clips(n)
            if v:
                clips.append({"titular":n["titular"],"payload":v})
        elegibles += 1
        tipo = tipo_noticia(n)
        print("[EVENT]", tipo, n["titular"])
        print("[APPROVAL] Evaluando:", n["titular"])
        candidatas = [] if noticia_delicada(n) else buscar_recursos_noticia(n)[:12]
        candidatas = [f for f in candidatas if not re.search(r"\b(?:toyota|car|cars|license plate|number plate|matricula|barrio|neighborhood|neighbourhood|street|calle|press room|press conference room|sala de prensa|locker|vestuario)\b",normalizar_texto(f.get("titulo","")))]
        # Only real photographs of named protagonists, for human review.
        # An RSS image URL alone does not establish reuse rights.
        candidatas = [f for f in candidatas if f.get("tipo_entidad") in ("PROTAGONISTA","NOMBRE_POR_VERIFICAR") and f.get("evidencia_identidad") in ("P18","CATEGORIA","METADATOS_TITULO")]
        candidatas.sort(key=lambda f: (f.get("imagen") == n.get("imagen"), f.get("evidencia_identidad") == "P18", f.get("puntuacion",0)), reverse=True)
        if orden == "AUTO CINEMA":
            candidatas = [] if noticia_delicada(n) else foto_original_autorizada(n)
        if (orden in ("PROPUESTAS", "DEPORTES FOTO") or orden.startswith("APROBAR ")) and not noticia_delicada(n):
            referencias.extend(referencias_originales(n))
            candidatas = foto_original_autorizada(n) + [f for f in candidatas if ((f.get("qid_sugerido") and f.get("evidencia_identidad") == "P18" and f.get("wikidata_id") == f.get("qid_sugerido")) or (f.get("qid_sugerido") and f.get("evidencia_identidad") == "CATEGORIA" and f.get("categoria_qid") == f.get("qid_sugerido")) or (f.get("evidencia_identidad") == "METADATOS_TITULO" and f.get("puntuacion",0) >= 55))]
            candidatas = [f for f in candidatas if not re.search(r"\b(?:monument|monumento|statue|estatua|plaza|square|street|calle|memorial|museum|museo|flag|bandera|logo)\b",normalizar_texto(f.get("titulo","")))]
        print("[QUALITY] Candidatas tras filtro editorial:", len(candidatas))
        inicio = len(propuestas)
        for f in candidatas:
            if orden == "PROPUESTAS" and len(propuestas) >= 5:
                break
            if orden == "PROPUESTAS" and len(propuestas)-inicio >= 1:
                break
            if re.search(r"\b(?:evolucion|clasificacion|ranking|rankings|estadistica\w*|statistics|chart|graph|grafica|grafico|diagram\w*|puntos fifa|mapa|map|logo|escudo)\b", normalizar_texto(f.get("titulo",""))) or urlsplit(f.get("imagen","")).path.lower().endswith((".svg",".png",".gif")):
                continue
            propia = f.get("tipo_imagen") == "CINEMA_V1"
            if not propia:
                years = [int(y) for y in re.findall(r"(?<!\d)(?:19|20)\d{2}(?!\d)", f.get("titulo",""))]
                if years and max(years) < datetime.now().year - 10:
                    print("[APPROVAL] Archivo antiguo:", f.get("titulo",""))
                    continue
            if not propia and not valida(f) and f not in foto_original_autorizada(n):
                print("[APPROVAL] Metadatos o licencia no admitidos:", f.get("titulo", ""))
                continue
            id_ = codigo(n,f)
            if orden not in ("PROPUESTAS", "AUTO CINEMA", "DEPORTES FOTO") and orden != "APROBAR " + id_:
                continue
            archivo = carpeta / (id_ + ".jpg")
            if propia:
                grafica_cinema(n, orden=="PROPUESTAS", fondo_cinema(n)).save(archivo,quality=94)
            else:
                ruta = descargar_imagen(f["imagen"])
                if not ruta:
                    continue
                try:
                    grafica_foto(n,ruta,f,revision=orden=="PROPUESTAS").save(archivo,quality=94)
                except (OSError, RuntimeError, ValueError) as error:
                    print("[QUALITY] Render descartado:", type(error).__name__)
                    continue
            propuestas.append({"codigo":id_,"titular":n["titular"],"enlace":n["enlace"],"fuente":n["fuente"],"tipo_noticia":tipo,"foto":f})
            if orden == "PROPUESTAS":
                print("[APPROVAL] APROBAR",id_,n["titular"])
                continue
            if clave_enlace(n["enlace"]) in historial_lab(token, canal):
                raise RuntimeError("Noticia ya publicada")
            if propia:
                payload = {"content":"Fuente: "+n["fuente"]+(" · Ilustración editorial generada con IA" if f.get("tipo_imagen") == "CINEMA_V1" else " · Diseño propio PLZA+"),"flags":4,"allowed_mentions":{"parse":[]},"nonce":hashlib.sha256(clave_enlace(n["enlace"]).encode()).hexdigest()[:25],"enforce_nonce":True,"components":[{"type":1,"components":[{"type":2,"style":5,"label":"Leer noticia completa","url":n["enlace"]}]}]}
            else:
                payload = {"content":comentario_editorial(n)+"\n-# Fuente: "+n["fuente"]+" · 📷 "+f["autor"]+" · "+f["licencia"]+" · Imagen adaptada bajo la misma licencia.","flags":4,"allowed_mentions":{"parse":[]},"nonce":hashlib.sha256(clave_enlace(n["enlace"]).encode()).hexdigest()[:25],"enforce_nonce":True,"components":[{"type":1,"components":[{"type":2,"style":5,"label":"Leer noticia completa","url":n["enlace"]},{"type":2,"style":5,"label":"Créditos","url":f["origen"]},{"type":2,"style":5,"label":"Licencia","url":f["enlace_licencia"]}]}]}
            with archivo.open("rb") as a:
                r = requests.post(f"https://discord.com/api/v10/channels/{canal}/messages",headers={"Authorization":f"Bot {token}"},data={"payload_json":json.dumps(payload)},files={"files[0]":(archivo.name,a,"image/jpeg")},timeout=(10,60),allow_redirects=False)
            if r.status_code not in (200,201):
                raise RuntimeError(f"Discord HTTP {r.status_code}")
            m = r.json()
            if m.get("channel_id") != canal or not m.get("attachments") or not m.get("id"):
                raise RuntimeError("Respuesta inesperada")
            print("[APPROVAL] Publicada:",m["id"])
            import time
            from urllib.parse import quote
            for emoji in ("🩷", "🔁"):
                try:
                    rr = requests.put(f"https://discord.com/api/v10/channels/{canal}/messages/{m['id']}/reactions/{quote(emoji,safe='')}/@me",headers={"Authorization":f"Bot {token}"},timeout=15,allow_redirects=False)
                    if rr.status_code == 429:
                        try:
                            espera = float(rr.json().get("retry_after", 2))
                        except (ValueError, TypeError):
                            espera = 2
                        if 0 <= espera <= 60:
                            time.sleep(espera + 0.5)
                            rr = requests.put(f"https://discord.com/api/v10/channels/{canal}/messages/{m['id']}/reactions/{quote(emoji,safe='')}/@me",headers={"Authorization":f"Bot {token}"},timeout=15,allow_redirects=False)
                    print("[SOCIAL]",emoji,rr.status_code)
                    time.sleep(1.5)
                except requests.RequestException:
                    print("[SOCIAL] Reaccion no disponible")
            return
        if len(propuestas) == inicio:
            pendientes.append({"titular":n["titular"],"enlace":n["enlace"],"motivo":"Sin propuesta visual apta"})
        if orden == "PROPUESTAS" and len(propuestas)>=5:
            break
    (carpeta/"direct.json").write_text(json.dumps(direct,ensure_ascii=False,indent=2),encoding="utf-8")
    (carpeta/"clips.json").write_text(json.dumps(clips,ensure_ascii=False,indent=2),encoding="utf-8")
    (carpeta/"referencias_originales.json").write_text(json.dumps(referencias,ensure_ascii=False,indent=2),encoding="utf-8")
    (carpeta/"pendientes.json").write_text(json.dumps(pendientes,ensure_ascii=False,indent=2),encoding="utf-8")
    print("[QUALITY] Pendientes:",len(pendientes))
    (carpeta/"propuestas.json").write_text(json.dumps(propuestas,ensure_ascii=False,indent=2),encoding="utf-8")
    if orden in ("AUTO CINEMA", "DEPORTES FOTO"):
        print("[AUTO] Sin noticia apta; no se publica")
        return
    if orden != "PROPUESTAS":
        raise RuntimeError("Propuesta no disponible o modificada; generar otra revision")
    print("[APPROVAL] Propuestas:",len(propuestas), "Noticias elegibles evaluadas:", elegibles)
    if not propuestas:
        print("[APPROVAL] SIN PROPUESTAS: ninguna foto apta para revision")

if __name__ == "__main__":
    ejecutar()
