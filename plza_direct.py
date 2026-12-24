"""Build native link-preview messages for private editorial review."""
from urllib.parse import urlsplit
from plza_lab import clave_enlace

def preparar_direct(n):
    enlace = n.get("enlace","")
    u = urlsplit(enlace)
    if u.scheme != "https" or not u.hostname or u.username or u.password:
        return None
    return {"content": enlace, "allowed_mentions":{"parse":[]}, "flags":0}

def preparar_clips(n):
    # Only explicit official video links; no download or reupload.
    enlace = n.get("enlace","")
    u = urlsplit(enlace)
    if u.scheme != "https" or u.hostname not in ("www.dailymotion.com","dailymotion.com","www.youtube.com","youtube.com","youtu.be") or u.username or u.password:
        return None
    return {"content":enlace,"allowed_mentions":{"parse":[]},"flags":0,"revision_pendiente":True}

def ejecutar_direct():
    import os, hashlib, time
    import requests
    from urllib.parse import quote
    from plza_lab import CANAL_LAB, historial_lab
    from plza_engine import recopilar_noticias
    token = os.environ.get("DISCORD_TOKEN")
    modo = os.environ.get("PLZA_APPROVAL")
    canal = "1585618550763294872" if modo == "DEPORTES PILOTO" else CANAL_LAB
    if not token or (modo != "DEPORTES PILOTO" and (os.environ.get("PLZA_TEST_CHANNEL_ID") != CANAL_LAB or modo != "DIRECT")):
        raise RuntimeError("Modo o canal incorrecto")
    vistos = historial_lab(token, canal)
    headers = {"Authorization":f"Bot {token}"}
    base = f"https://discord.com/api/v10/channels/{canal}/messages"
    for n in recopilar_noticias():
        p = preparar_direct(n)
        if not p or clave_enlace(n["enlace"]) in vistos:
            continue
        p["nonce"] = hashlib.sha256(clave_enlace(n["enlace"]).encode()).hexdigest()[:25]
        p["enforce_nonce"] = True
        p["components"] = [{"type":1,"components":[{"type":2,"style":5,"label":"Leer noticia completa","url":n["enlace"]}]}]
        if clave_enlace(n["enlace"]) in historial_lab(token, canal):
            continue
        r = requests.post(base,headers=headers,json=p,timeout=(10,30),allow_redirects=False)
        r.raise_for_status()
        m = r.json()
        if m.get("channel_id") != canal or not m.get("id"):
            raise RuntimeError("Respuesta inesperada")
        print("[DIRECT] Publicada:",m["id"],n["titular"])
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
    print("[DIRECT] Sin noticias nuevas")

if __name__ == "__main__":
    ejecutar_direct()
