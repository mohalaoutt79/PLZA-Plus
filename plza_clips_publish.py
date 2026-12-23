"""Publish explicitly authorized local MP4 files, never fetch third-party media."""
import hashlib, json, os, re, subprocess, time
from pathlib import Path
from urllib.parse import urlsplit, quote
import requests
from plza_clips_native import comprimir, LIMIT

def publicar():
    token = os.environ.get("DISCORD_TOKEN")
    canal = "1585284327686545458"
    if not token or os.environ.get("PLZA_TEST_CHANNEL_ID") != canal:
        raise RuntimeError("Canal incorrecto")
    root = Path("clips_autorizados")
    manifest = json.loads((root/"clip.json").read_text(encoding="utf-8"))
    for k in ("archivo","titular","fuente","original","permiso","sha256"):
        if not isinstance(manifest.get(k),str) or not manifest[k].strip():
            raise RuntimeError("Falta "+k)
    name = manifest["archivo"]
    if not re.fullmatch(r"[a-zA-Z0-9_-]+\.mp4",name):
        raise RuntimeError("Nombre no valido")
    p = root/name
    if not p.is_file() or p.is_symlink() or p.stat().st_size > 100*1024*1024:
        raise RuntimeError("Archivo no valido")
    digest = hashlib.sha256(p.read_bytes()).hexdigest()
    if digest != manifest["sha256"]:
        raise RuntimeError("Hash incorrecto")
    u = urlsplit(manifest["original"])
    if u.scheme != "https" or not u.hostname or u.username or u.password:
        raise RuntimeError("URL incorrecta")
    probe = json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(p)],timeout=30))
    if not any(x.get("codec_type")=="video" for x in probe["streams"]) or not 0<float(probe["format"]["duration"])<=600:
        raise RuntimeError("Video no valido")
    base = f"https://discord.com/api/v10/channels/{canal}/messages"
    headers = {"Authorization":f"Bot {token}"}
    key = hashlib.sha256(manifest["original"].encode()).hexdigest()[:24]
    filename = "clip-"+key+".mp4"
    params = {"limit":100}
    for _ in range(10):
        r = requests.get(base,headers=headers,params=params,timeout=20,allow_redirects=False)
        r.raise_for_status()
        ms = r.json()
        if any(a.get("filename")==filename for m in ms for a in m.get("attachments",[])):
            print("[CLIPS] Duplicado")
            return
        if len(ms)<100: break
        params["before"]=ms[-1]["id"]
    else: raise RuntimeError("Historial incompleto")
    p = comprimir(p,root/"comprimido.mp4")
    payload = {"content":"**PLZA+ CLIPS | "+manifest["titular"][:180]+"**\nFuente: "+manifest["fuente"][:100],"allowed_mentions":{"parse":[]},"nonce":key,"enforce_nonce":True,"components":[{"type":1,"components":[{"type":2,"style":5,"label":"Ver original","url":manifest["original"]}]}]}
    with p.open("rb") as f:
        r=requests.post(base,headers=headers,data={"payload_json":json.dumps(payload)},files={"files[0]":(filename,f,"video/mp4")},timeout=(10,90),allow_redirects=False)
    r.raise_for_status()
    m=r.json()
    if m.get("channel_id")!=canal or not m.get("attachments") or not m.get("id"):
        raise RuntimeError("Respuesta inesperada")
    print("[CLIPS] Publicado",m["id"],p.stat().st_size)
    for emoji in ("🩷","🔁"):
        url=f"{base}/{m['id']}/reactions/{quote(emoji,safe='')}/@me"
        rr=requests.put(url,headers=headers,timeout=15,allow_redirects=False)
        if rr.status_code==429:
            wait=float(rr.json().get("retry_after",2))
            if 0<=wait<=60:
                time.sleep(wait+0.5)
                rr=requests.put(url,headers=headers,timeout=15,allow_redirects=False)
        print("[SOCIAL]",emoji,rr.status_code)
        time.sleep(1.5)

if __name__=="__main__":
    publicar()
