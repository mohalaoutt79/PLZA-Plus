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
