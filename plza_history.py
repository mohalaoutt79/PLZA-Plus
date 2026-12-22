
import json
import os
from pathlib import Path

import plza_engine


def guardar_historial_plza(identificadores):

    ruta = Path(plza_engine.HISTORIAL_PLZA)
    ruta.parent.mkdir(parents=True, exist_ok=True)

    temporal = ruta.with_suffix(".tmp")

    temporal.write_text(
        json.dumps(
            sorted(set(identificadores)),
            indent=2
        ),
        encoding="utf-8"
    )

    os.replace(temporal, ruta)


def registrar_publicacion_plza(noticias, respuesta):

    if not isinstance(respuesta, dict):
        return False

    if not respuesta.get("id"):
        return False

    historial = plza_engine.cargar_historial_plza()

    for noticia in noticias:
        historial.add(
            plza_engine.identificar_noticia(noticia)
        )

    guardar_historial_plza(historial)

    return True


def inicializar_historial_plza(noticias, confirmar=False):

    if not confirmar:
        return 0

    historial = plza_engine.cargar_historial_plza()
    anteriores = len(historial)

    for noticia in noticias:
        historial.add(
            plza_engine.identificar_noticia(noticia)
        )

    guardar_historial_plza(historial)

    return len(historial) - anteriores


def estado_historial_plza():

    historial = plza_engine.cargar_historial_plza()

    return {
        "registradas": len(historial),
        "archivo": str(plza_engine.HISTORIAL_PLZA)
    }
