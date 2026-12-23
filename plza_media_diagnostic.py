
from collections import Counter
from urllib.parse import urlsplit

from plza_media import consultar_wikimedia

from plza_media_intelligence import (
    detectar_entidades,
    buscar_recursos_noticia
)


def diagnosticar_dominios():

    print("PLZA+ DOMAIN DIAGNOSTIC v1.3")

    parametros = {
        "action": "query",
        "generator": "search",
        "gsrsearch": "Santiago Bernabeu filetype:bitmap",
        "gsrnamespace": 6,
        "gsrlimit": 20,
        "prop": "imageinfo",
        "iiprop": "url",
        "iiurlwidth": 1600,
        "format": "json",
        "formatversion": 2,
        "maxlag": 5
    }

    contenido = consultar_wikimedia(parametros)

    if contenido is None:

        print("[DOMAIN] Wikimedia no disponible")
        print("[DOMAIN] Diagnostico aplazado")

        return False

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

    return bool(paginas)


def probar_inteligencia(busqueda_online=True):

    print("PLZA+ INTELLIGENCE TEST v1.3")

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

    print("[TEST] Deteccion de entidades: 5/5")

    for titular in (
        "Los deseos de Laporta para 2027: otra Liga y la Champions",
        "Chapecoense vuelve a competir",
        "Jenni Hermoso habla de Luis Rubiales",
    ):
        entidades = detectar_entidades({"titular": titular})
        print("[TEST DINAMICO]", titular, entidades)
        if not entidades:
            print("[TEST DINAMICO] No resuelto; pendiente de revision")
    if not busqueda_online:

        print("[TEST] Busqueda contextual aplazada")
        return

    noticia = {
        "titular": "Carlos Alcaraz conquista Wimbledon"
    }

    recursos = buscar_recursos_noticia(noticia)

    print(
        "[TEST] Candidatas contextuales:",
        len(recursos)
    )

    if not recursos:

        print("[TEST] Busqueda contextual no validada")

    else:

        print("[TEST] Candidatas pendientes de revision")

    print("PLZA+ DIAGNOSTIC FINALIZADO")


if __name__ == "__main__":

    disponible = diagnosticar_dominios()

    probar_inteligencia(
        busqueda_online=disponible
    )
