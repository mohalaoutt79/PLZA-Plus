
from pathlib import Path
import json

BASE = Path(__file__).resolve().parent

REQUISITOS = json.loads(
    (BASE / "plza_requisitos.json").read_text(
        encoding="utf-8"
    )
)

COLOR_PLZA = "#D5FF40"

def adaptar_datos_plza(noticia, motor):

    datos = dict(noticia)

    interna = datos.pop("noticia", None)

    if isinstance(interna, dict):
        datos = {**interna, **datos}

    valores_predeterminados = {
        "color": COLOR_PLZA,
        "color_secundario": "#FFFFFF",
        "etiqueta": "ACTUALIDAD",
        "pagina": None,
        "resumen": "",
        "competicion": "ACTUALIDAD DEPORTIVA"
    }

    for campo, valor in valores_predeterminados.items():
        if campo not in datos or datos[campo] is None:
            datos[campo] = valor

    if not datos.get("fotografia"):
        imagen = datos.get("imagen")

        if isinstance(imagen, str) and imagen:
            ruta = Path(imagen)

            if ruta.is_file():
                datos["fotografia"] = str(ruta.resolve())

    faltantes = [
        campo
        for campo in REQUISITOS.get(motor, [])
        if campo not in datos
        or (
            campo != "pagina"
            and datos[campo] is None
        )
    ]

    return datos, faltantes
