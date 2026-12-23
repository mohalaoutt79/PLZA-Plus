import json, os
from pathlib import Path
import requests

config = json.loads(Path("plza_clips_destination.json").read_text())
channel = config["production_channel_id"]
token = os.environ["DISCORD_TOKEN"]
r = requests.get(f"https://discord.com/api/v10/channels/{channel}", headers={"Authorization": f"Bot {token}"}, timeout=20, allow_redirects=False)
r.raise_for_status()
c = r.json()
if c.get("id") != channel:
    raise RuntimeError("Destino incorrecto")
print("[DESTINO]", c.get("name"), "tipo:", c.get("type"))
if c.get("type") not in (0,5,10,11,12):
    raise RuntimeError("El destino no admite mensajes directos")
print("[DESTINO] Acceso de lectura confirmado; permisos de escritura aun no verificados")
