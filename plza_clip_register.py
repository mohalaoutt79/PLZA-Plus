import os
import requests

app = "1584353181301874814"
headers = {"Authorization": "Bot " + os.environ["DISCORD_TOKEN"]}
url = f"https://discord.com/api/v10/applications/{app}/commands"
payload = {
    "name": "clip",
    "description": "Enviar un clip autorizado a PLZA+",
    "type": 1,
    "default_member_permissions": "8",
    "contexts": [0],
    "integration_types": [0],
    "options": [
        {"name": "archivo", "description": "Archivo MP4 autorizado", "type": 11, "required": True}
    ]
}
r = requests.post(url, headers=headers, json=payload, timeout=20, allow_redirects=False)
r.raise_for_status()
print("[CLIP] Comando registrado:", r.json()["id"])
