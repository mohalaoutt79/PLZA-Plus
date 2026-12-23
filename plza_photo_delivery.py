import os
import json
from pathlib import Path
import hashlib
import requests
from plza_renderer import componer_editorial
from plza_images import descargar_imagen
from plza_lab import CANAL_LAB

# Fixed review candidate from Alpha 5; no automatic selection.
CANDIDATA = {
    "titulo": "Jonas Vingegaard - Vainqueur du Tour de France 2023.jpg",
    "imagen": "https://thumb.wikimedia.org/wikipedia/commons/thumb/2/2f/Jonas_Vingegaard_-_Vainqueur_du_Tour_de_France_2023.jpg/1920px-Jonas_Vingegaard_-_Vainqueur_du_Tour_de_France_2023.jpg?utm_source=commons.wikimedia.org&utm_campaign=imageinfo&utm_content=thumbnail",
    "autor": "René Hourdry",
    "licencia": "CC BY-SA 4.0",
    "enlace_licencia": "https://creativecommons.org/licenses/by-sa/4.0",
    "origen": "https://commons.wikimedia.org/wiki/File:Jonas_Vingegaard_-_Vainqueur_du_Tour_de_France_2023.jpg"
}

def ejecutar():
    if os.environ.get("PLZA_APPROVAL") != "APROBAR VINGEGAARD":
        raise RuntimeError("Se requiere aprobacion explicita de la fuente y licencia")
    token = os.environ.get("DISCORD_TOKEN")
    if not token or os.environ.get("PLZA_TEST_CHANNEL_ID") != CANAL_LAB:
        raise RuntimeError("Canal o credenciales incorrectos")
    ruta = descargar_imagen(CANDIDATA["imagen"])
    if not ruta:
        raise RuntimeError("Imagen no disponible")
    carpeta = Path("cloud_preview/photo_delivery")
    carpeta.mkdir(parents=True, exist_ok=True)
    archivo = carpeta / "editorial.jpg"
    # Original editorial test caption, not a duplicate RSS article.
    datos = {"titular": "Jonas Vingegaard | Archivo del Tour de Francia 2023", "deporte": "ciclismo", "fuente": "PLZA+ · Archivo"}
    componer_editorial(datos, ruta, CANDIDATA, revision=False).save(archivo, quality=94)
    marca = "PLZA+ RC2.1 · PRUEBA FOTOGRÁFICA VINGEGAARD"
    base = f"https://discord.com/api/v10/channels/{CANAL_LAB}/messages"
    headers = {"Authorization": f"Bot {token}"}
    antes = None
    destino = None
    for _ in range(10):
        params = {"limit": 100}
        if antes:
            params["before"] = antes
        r = requests.get(base, headers=headers, params=params, timeout=30, allow_redirects=False)
        r.raise_for_status()
        mensajes = r.json()
        destino = next((m for m in mensajes if m.get("content", "").startswith(marca)), None)
        if destino:
            break
        if len(mensajes) < 100:
            break
        antes = mensajes[-1]["id"]
    else:
        raise RuntimeError("Historial no verificable")
    if not destino:
        print("[PHOTO DELIVERY] No se encontro la prueba original; no se publica duplicado")
        return
    identidad = requests.get("https://discord.com/api/v10/users/@me", headers=headers, timeout=15, allow_redirects=False)
    identidad.raise_for_status()
    if destino.get("author", {}).get("id") != identidad.json().get("id"):
        raise RuntimeError("El mensaje no pertenece al bot")
    payload = {
        "content": "Foto: René Hourdry · [CC BY-SA 4.0](<" + CANDIDATA["enlace_licencia"] + ">) · Adaptación gráfica bajo la misma licencia.",
        "components": [{"type": 1, "components": [
            {"type": 2, "style": 5, "label": "Créditos", "url": CANDIDATA["origen"]},
            {"type": 2, "style": 5, "label": "Licencia", "url": CANDIDATA["enlace_licencia"]}
        ]}],
        "allowed_mentions": {"parse": []},
        "flags": 4
    }
    r = requests.patch(base + "/" + destino["id"], headers=headers, json=payload, timeout=30, allow_redirects=False)
    if r.status_code not in (200,201):
        raise RuntimeError(f"Discord HTTP {r.status_code}")
    m = r.json()
    if m.get("channel_id") != CANAL_LAB or not m.get("attachments"):
        raise RuntimeError("Respuesta inesperada")
    print("[PHOTO DELIVERY] Confirmada:", m["id"])

if __name__ == "__main__":
    ejecutar()
