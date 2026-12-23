"""Native MP4 test with original synthetic footage."""
import os, subprocess, json, time
from pathlib import Path
from urllib.parse import quote
import requests

LIMIT = 19 * 1024 * 1024

def ejecutar():
    token = os.environ.get("DISCORD_TOKEN")
    canal = "1585284327686545458"
    if not token or os.environ.get("PLZA_TEST_CHANNEL_ID") != canal:
        raise RuntimeError("Canal incorrecto")
    p = Path("cloud_preview/clips/native-test.mp4")
    p.parent.mkdir(parents=True,exist_ok=True)
    subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","lavfi","-i","testsrc2=size=720x1280:rate=30","-f","lavfi","-i","anullsrc=r=48000:cl=stereo","-t","12","-c:v","libx264","-pix_fmt","yuv420p","-b:v","2M","-maxrate","2M","-bufsize","4M","-c:a","aac","-b:a","96k","-movflags","+faststart",str(p)],check=True,timeout=120)
    if p.stat().st_size > LIMIT:
        raise RuntimeError("Archivo demasiado grande")
    base = f"https://discord.com/api/v10/channels/{canal}/messages"
    headers = {"Authorization":f"Bot {token}"}
    payload = {"content":"**PLZA+ CLIPS | Prueba de reproductor nativo**","allowed_mentions":{"parse":[]},"nonce":"plza-native-test-v1","enforce_nonce":True}
    with p.open("rb") as f:
        r = requests.post(base,headers=headers,data={"payload_json":json.dumps(payload)},files={"files[0]":(p.name,f,"video/mp4")},timeout=(10,90),allow_redirects=False)
    r.raise_for_status()
    m = r.json()
    if m.get("channel_id") != canal or not m.get("attachments") or not m.get("id"):
        raise RuntimeError("Respuesta inesperada")
    print("[NATIVE] Publicado",m["id"],p.stat().st_size)
    for emoji in ("🩷","🔁"):
        url = f"{base}/{m['id']}/reactions/{quote(emoji,safe='')}/@me"
        rr = requests.put(url,headers=headers,timeout=15,allow_redirects=False)
        if rr.status_code == 429:
            espera = float(rr.json().get("retry_after",2))
            if 0 <= espera <= 60:
                time.sleep(espera+0.5)
                rr = requests.put(url,headers=headers,timeout=15,allow_redirects=False)
        print("[SOCIAL]",emoji,rr.status_code)
        time.sleep(1.5)

if __name__ == "__main__":
    ejecutar()
