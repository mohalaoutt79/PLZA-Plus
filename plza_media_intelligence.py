
import re
import unicodedata

from plza_media import buscar_imagenes_wikimedia
from plza_wikidata import buscar_fotografias_wikidata


PROTAGONISTAS = {
    "mbappe": "Kylian Mbappe",
    "lamine yamal": "Lamine Yamal",
    "lewandowski": "Robert Lewandowski",
    "vinicius": "Vinicius Junior",
    "bellingham": "Jude Bellingham",
    "haaland": "Erling Haaland",
    "messi": "Lionel Messi",
    "cristiano ronaldo": "Cristiano Ronaldo",
    "fernando alonso": "Fernando Alonso",
    "carlos sainz": "Carlos Sainz",
    "verstappen": "Max Verstappen",
    "hamilton": "Lewis Hamilton",
    "marc marquez": "Marc Marquez",
    "bagnaia": "Francesco Bagnaia",
    "alcaraz": "Carlos Alcaraz",
    "nadal": "Rafael Nadal",
    "sinner": "Jannik Sinner",
    "djokovic": "Novak Djokovic",
    "doncic": "Luka Doncic",
    "lebron": "LeBron James",
    "curry": "Stephen Curry",
    "durant": "Kevin Durant",
    "pogacar": "Tadej Pogacar",
    "vingegaard": "Jonas Vingegaard",
    "jon rahm": "Jon Rahm",
    "aitana bonmati": "Aitana Bonmati",
    "alexia putellas": "Alexia Putellas"
}

LUGARES = {
    "bernabeu": "Santiago Bernabeu stadium",
    "camp nou": "Camp Nou stadium",
    "wimbledon": "Wimbledon tennis courts"
}

EQUIPOS = {
    "real madrid": "Real Madrid football team",
    "barcelona": "FC Barcelona football team",
    "barca": "FC Barcelona football team",
    "atletico de madrid": "Atletico Madrid football team",
    "espanyol": "RCD Espanyol football team",
    "valencia cf": "Valencia CF football team",
    "real betis": "Real Betis football team",
    "lakers": "Los Angeles Lakers basketball",
    "celtics": "Boston Celtics basketball",
    "warriors": "Golden State Warriors basketball",
    "ferrari": "Scuderia Ferrari Formula One",
    "aston martin": "Aston Martin Formula One",
    "mclaren": "McLaren Formula One"
}


def normalizar(texto):

    texto = unicodedata.normalize(
        "NFKD", str(texto).lower()
    )

    return "".join(
        letra for letra in texto
        if not unicodedata.combining(letra)
    )


def detectar_entidades(noticia):

    titular = normalizar(
        noticia.get("titular", "")
    )

    entidades = []

    grupos = [
        ("PROTAGONISTA", PROTAGONISTAS),
        ("LUGAR", LUGARES),
        ("EQUIPO", EQUIPOS)
    ]

    for tipo, catalogo in grupos:

        for alias, consulta in catalogo.items():

            patron = (
                r"\b" + re.escape(alias) + r"\b"
            )

            if re.search(patron, titular):

                entidades.append({
                    "tipo": tipo,
                    "nombre": consulta
                })

    return entidades


def buscar_recursos_noticia(noticia):

    entidades = detectar_entidades(noticia)

    if not entidades:

        print("[INTELLIGENCE] Sin entidades reconocidas")

        return []

    resultados = {}

    for entidad in entidades[:2]:

        consulta = entidad["nombre"]

        print(
            "[INTELLIGENCE]",
            entidad["tipo"],
            consulta
        )

        # Wikidata primero: no depende de la búsqueda CirrusSearch.
        candidatas = buscar_fotografias_wikidata(consulta)
        if not candidatas:
            candidatas = buscar_imagenes_wikimedia(consulta)

        for recurso in candidatas:

            recurso = dict(recurso)

            recurso["consulta"] = consulta
            recurso.setdefault("entidad", consulta)
            recurso["tipo_imagen"] = "ARCHIVO"
            recurso["revision_pendiente"] = True

            resultados[recurso["origen"]] = recurso

    return list(resultados.values())


if __name__ == "__main__":

    print("PLZA+ MEDIA INTELLIGENCE v1.2")

    pruebas = [
        "Mbappe marca un doblete con el Real Madrid",
        "Fernando Alonso consigue un podio",
        "Alcaraz conquista Wimbledon",
        "Doncic lidera la victoria de los Lakers",
        "El Bernabeu acogera una final"
    ]

    for titular in pruebas:

        print("=" * 50)
        print("Titular de prueba:", titular)

        noticia = {
            "titular": titular
        }

        entidades = detectar_entidades(noticia)

        for entidad in entidades:

            print(
                entidad["tipo"],
                entidad["nombre"]
            )

        print("Entidades detectadas:", len(entidades))

    print("=" * 50)
    print("PLZA+ INTELLIGENCE TEST FINALIZADO")
