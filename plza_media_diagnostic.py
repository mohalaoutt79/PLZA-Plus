
from collections import Counter
from urllib.parse import urlsplit

import requests

from plza_media import API, HEADERS
from plza_media_intelligence import (
    detectar_entidades,
    buscar_recursos_noticia
)


def diagnosticar_dominios():

    print("PLZA+ DOMAIN DIAGNOSTIC")

    parametros = {
        "action": "query",
        "generator": "search",
        "gsrsearch": "Santiago Bernabeu filetype:bitmap",
        "gsrnamespace": 6,
        "gsrlimit": 50,
        "prop": "imageinfo",
        "iiprop": "url",
        "iiurlwidth": 1600,
        "format": "json",
        "formatversion": 2
    }

    respuesta = requests.get(
        API,
        params=parametros,
        headers=HEADERS,
        timeout=30
    )

    respuesta.raise_for_status()

    contenido = respuesta.json()

    if "error" in contenido:
        raise RuntimeError(contenido["error"])

    paginas = contenido.get(
        "query", {}
    ).get("pages", [])

    dominios = Counter()

    for pagina in paginas:

        informacion = pagina.get("imageinfo", [])

        if not informacion:
            continue

        imagen = informacion[0]

        for campo in ("url", "thumburl"):

            url = imagen.get(campo, "")

            if url:

                partes = urlsplit(url)

                dominios[
                    (campo, partes.scheme, partes.hostname)
                ] += 1

    print("Resultados recibidos:", len(paginas))

    for dominio, cantidad in dominios.items():
        print("[DOMAIN]", dominio, cantidad)


def probar_inteligencia():

    print("PLZA+ INTELLIGENCE TEST")

    pruebas = [
        "Mbappe marca un doblete",
        "Fernando Alonso consigue un podio",
        "Alcaraz conquista Wimbledon",
        "Doncic lidera a los Lakers",
        "El Bernabeu acogera una final"
    ]

    for titular in pruebas:

        entidades = detectar_entidades({
            "titular": titular
        })

        print("[TEST]", titular)
        print("[ENTIDADES]", entidades)

        assert entidades, "Entidad no detectada"

    noticia = {
        "titular": "Carlos Alcaraz conquista Wimbledon"
    }

    recursos = buscar_recursos_noticia(noticia)

    print("[TEST] Candidatas contextuales:", len(recursos))

    print("PLZA+ DIAGNOSTIC FINALIZADO")


if __name__ == "__main__":

    diagnosticar_dominios()
    probar_inteligencia()
