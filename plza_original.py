"""Explicit article-photo permissions; default deny."""
import json
from pathlib import Path
from urllib.parse import urlsplit

def foto_original_autorizada(n):
    p = Path("plza_photo_permissions.json")
    if not p.is_file():
        return []
    for f in json.loads(p.read_text(encoding="utf-8")):
        if f.get("articulo") != n.get("enlace") or f.get("imagen") != n.get("imagen"):
            continue
        if not all(f.get(k) for k in ("imagen","autor","licencia","enlace_licencia","origen","evidencia_permiso")):
            continue
        if f["licencia"] not in ("CC BY 4.0","CC BY-SA 4.0"):
            continue
        if f["enlace_licencia"].rstrip("/") != ("https://creativecommons.org/licenses/by-sa/4.0" if f["licencia"] == "CC BY-SA 4.0" else "https://creativecommons.org/licenses/by/4.0"):
            continue
        if urlsplit(f["imagen"]).scheme != "https" or not urlsplit(f["imagen"]).hostname:
            continue
        return [dict(f,tipo_imagen="ORIGINAL_AUTORIZADA",revision_pendiente=True)]
    return []
