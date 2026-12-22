
import re
import unicodedata

from plza_media import buscar_imagenes_wikimedia
from plza_wikidata import buscar_fotografias_wikidata


PROTAGONISTAS = {
    "jenni hermoso": "Jennifer Hermoso",
    "maradona": "Diego Maradona",
    "sergio scariolo": "Sergio Scariolo",
    "scariolo": "Sergio Scariolo",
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

    # Nombres propios del titular: hipótesis, nunca identidad confirmada.
    original = str(noticia.get("titular", ""))
    conocidos = {normalizar(e["nombre"]) for e in entidades}
    for nombre in re.findall(r"\b[A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+(?:[ -][A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+){1,2}\b", original):
        if normalizar(nombre) not in conocidos and not any(normalizar(nombre) in normalizar(e["nombre"]) for e in entidades):
            entidades.append({"tipo": "NOMBRE_POR_VERIFICAR", "nombre": nombre})
            conocidos.add(normalizar(nombre))
    return entidades


def buscar_recursos_noticia(noticia):

    entidades = detectar_entidades(noticia)

    if not entidades:

        print("[INTELLIGENCE] Sin entidades reconocidas")

        return []

    resultados = {}

    for entidad in entidades[:3]:

        consulta = entidad["nombre"]

        print(
            "[INTELLIGENCE]",
            entidad["tipo"],
            consulta
        )

        # Wikidata primero: no depende de la búsqueda CirrusSearch.
        candidatas = buscar_fotografias_wikidata(consulta)
        candidatas = candidatas + buscar_imagenes_wikimedia(consulta)

        for recurso in candidatas:

            recurso = dict(recurso)

            recurso["consulta"] = consulta
            recurso.setdefault("entidad", consulta)
            recurso["tipo_imagen"] = "ARCHIVO"
            recurso["revision_pendiente"] = True

            recurso["tipo_entidad"] = entidad["tipo"]
            ancho, alto = recurso.get("ancho", 0), recurso.get("alto", 0)
            recurso["puntuacion"] = (40 if recurso.get("metodo_busqueda") == "Wikidata P18" else 0) + (20 if entidad["tipo"] == "PROTAGONISTA" else 0) + (min(20, int(min(ancho, alto)/60)) if ancho and alto else 0)
            if ancho and alto:
                recurso["puntuacion"] += max(0, 15 - int(abs(ancho/alto - 1.3)*10))
            clave = recurso.get("origen")
            if clave and (clave not in resultados or recurso["puntuacion"] > resultados[clave]["puntuacion"]):
                resultados[clave] = recurso

    return sorted(resultados.values(), key=lambda r: r["puntuacion"], reverse=True)[:12]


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
