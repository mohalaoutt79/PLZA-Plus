"""Read-only official-channel clip discovery."""
import json
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
import requests
import feedparser

CHANNEL = "UCTizbQ7IDPngI50uyI3pcbA"

def ejecutar():
    r = requests.get("https://www.youtube.com/feeds/videos.xml",params={"channel_id":CHANNEL},timeout=(10,25))
    r.raise_for_status()
    feed = feedparser.parse(r.content)
    clips = []
    for e in feed.entries[:15]:
        if e.get("yt_channelid") != CHANNEL:
            continue
        u = urlsplit(e.get("link",""))
        ids = parse_qs(u.query).get("v",[])
        if u.scheme != "https" or u.hostname != "www.youtube.com" or not ids or ids[0] != e.get("yt_videoid"):
            continue
        clips.append({"id":ids[0],"titular":e.get("title",""),"enlace":e.link,"fecha":e.get("published",""),"fuente":"El Día Después","formato":"POR_VERIFICAR"})
    if not clips:
        raise RuntimeError("Feed sin videos verificables")
    p = Path("cloud_preview/clips")
    p.mkdir(parents=True,exist_ok=True)
    (p/"clips.json").write_text(json.dumps(clips,ensure_ascii=False,indent=2),encoding="utf-8")
    if __import__("os").environ.get("PLZA_CLIPS_MODE") == "TEST":
        publicar(clips)
    print("[CLIPS]",len(clips),"videos")
    for c in clips:
        print("[CLIP]",c["titular"],c["enlace"])

def publicar(clips):
    import os, hashlib, time
    from urllib.parse import quote
    token = os.environ.get("DISCORD_TOKEN")
    canal = "1585284327686545458"
    if not token or os.environ.get("PLZA_TEST_CHANNEL_ID") != canal:
        raise RuntimeError("Canal incorrecto")
    base = f"https://discord.com/api/v10/channels/{canal}/messages"
    headers = {"Authorization":f"Bot {token}"}
    vistos = set()
    params = {"limit":100}
    for _ in range(10):
        r = requests.get(base,headers=headers,params=params,timeout=20,allow_redirects=False)
        r.raise_for_status()
        mensajes = r.json()
        for m in mensajes:
            vistos.update(c["id"] for c in clips if c["enlace"] in m.get("content",""))
        if len(mensajes)<100:
            break
        params["before"] = mensajes[-1]["id"]
    else:
        raise RuntimeError("Historial incompleto")
    for c in clips:
        if c["id"] in vistos:
            continue
        p = {"content":"**PLZA+ CLIPS | El Día Después**\n"+c["enlace"],"allowed_mentions":{"parse":[]},"nonce":hashlib.sha256(("clip:"+c["id"]).encode()).hexdigest()[:25],"enforce_nonce":True,"components":[{"type":1,"components":[{"type":2,"style":5,"label":"Ver video original","url":c["enlace"]}]}]}
        r = requests.post(base,headers=headers,json=p,timeout=25,allow_redirects=False)
        r.raise_for_status()
        m = r.json()
        if m.get("channel_id") != canal or not m.get("id"):
            raise RuntimeError("Respuesta inesperada")
        print("[CLIPS] Publicado",m["id"])
        for emoji in ("🩷","🔁"):
            try:
                url = f"{base}/{m['id']}/reactions/{quote(emoji,safe='')}/@me"
                rr = requests.put(url,headers=headers,timeout=15,allow_redirects=False)
                if rr.status_code == 429:
                    espera = float(rr.json().get("retry_after",2))
                    if 0 <= espera <= 60:
                        time.sleep(espera+0.5)
                        rr = requests.put(url,headers=headers,timeout=15,allow_redirects=False)
                print("[SOCIAL]",emoji,rr.status_code)
                time.sleep(1.5)
            except (requests.RequestException,ValueError,TypeError):
                print("[SOCIAL] Reaccion no disponible")
        return
    print("[CLIPS] Sin videos nuevos")

if __name__ == "__main__":
    ejecutar()
