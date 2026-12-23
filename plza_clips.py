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
    print("[CLIPS]",len(clips),"videos")
    for c in clips:
        print("[CLIP]",c["titular"],c["enlace"])

if __name__ == "__main__":
    ejecutar()
