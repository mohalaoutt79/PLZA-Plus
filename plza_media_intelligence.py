
import re
from datetime import datetime
import unicodedata
import json
from urllib.request import Request, urlopen
from urllib.parse import urlencode
from functools import lru_cache

from plza_media import buscar_imagenes_wikimedia
from plza_wikidata import buscar_fotografias_wikidata, obtener_categoria_commons


PROTAGONISTAS = {
    "jenni hermoso": "Jennifer Hermoso",
    "manu gonzalez": "Manu González",
    "nieuwenhuis": "Joris Nieuwenhuis",
    "felipe orts": "Felipe Orts",
    "joris nieuwenhuis": "Joris Nieuwenhuis",
    "alex palou": "Alex Palou",
    "mcilroy": "Rory McIlroy",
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
    "lando norris": "Lando Norris",
    "darius songaila": "Darius Songaila",
    "gregor kobel": "Gregor Kobel",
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
    "real sociedad": "Real Sociedad football team",
    "trackhouse": "Trackhouse Racing MotoGP",
    "manchester city": "Manchester City football team",
    "manchester united": "Manchester United football team",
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


@lru_cache(maxsize=128)
def resolver_nombre(nombre, contexto=""):
    # La coincidencia textual y el contexto deportivo son requisitos,
    # no una confirmación de identidad.
    try:
        items = []
        vistos = set()
        consultas = [(nombre, "es"), (nombre, "en")]
        for consulta, idioma in consultas:
            parametros = urlencode({"action":"wbsearchentities","search":consulta,"language":idioma,"uselang":"es","format":"json","limit":30})
            req = Request("https://www.wikidata.org/w/api.php?" + parametros, headers={"User-Agent":"PLZA-Plus/2.0 (github.com/mohalaoutt79/PLZA-Plus)"})
            try:
                with urlopen(req, timeout=6) as respuesta:
                    encontrados = json.load(respuesta).get("search", [])
                for item in encontrados:
                    if item.get("id") not in vistos:
                        items.append(item)
                        vistos.add(item.get("id"))
            except Exception as error:
                print("[ENTITY] Consulta no disponible:", idioma, type(error).__name__)
        validos = []
        for item in items:
            etiqueta = item.get("label", "")
            descripcion = normalizar(item.get("description", ""))
            if not re.search(r"\b" + re.escape(normalizar(nombre)) + r"\b", normalizar(etiqueta)):
                continue
            if any(k in descripcion for k in ("desambiguacion", "disambiguation", "wikimedia category", "categoria de wikimedia")):
                continue
            print("[ENTITY] Candidato:", item.get("id"), etiqueta, descripcion)
            if not any(k in descripcion for k in ("futbol", "deport", "baloncesto", "tenista", "padel", "ciclista", "piloto", "entrenador", "football", "basketball", "sport", "presidente del", "tennis", "motocicl", "barcelona", "club de futbol", "football club")):
                continue
            puntos = 5 if normalizar(etiqueta) == normalizar(nombre) else 1
            if any(k in contexto for k in ("liga", "champions", "futbol", "barca")) and any(k in descripcion for k in ("futbol", "football", "barcelona")):
                puntos += 3
            validos.append((puntos, item.get("id"), etiqueta))
        validos.sort(reverse=True)
        if validos and (len(validos) == 1 or validos[0][0] > validos[1][0]):
            return validos[0][1], validos[0][2]
        print("[ENTITY] Sin coincidencia unica:", nombre)
        return None
    except Exception as error:
        print("[INTELLIGENCE] Wikidata dinamico:", type(error).__name__)
        return None


DISCIPLINAS = {
    "padel": r"\b(?:padel|paddle tennis|premier padel|world padel tour)\b",
    "formula 1": r"\b(?:formula 1|formula one|f1|fernando alonso|lando norris|alonso y|verstappen)\b",
    "mma": r"\b(?:mma|ufc|paddy pimblett|tsarukyan|topuria|artes marciales mixtas)\b",
    "futbol": r"\b(?:futbol|football|soccer|laliga|champions|real sociedad|real madrid|manchester city|barca|fc barcelona)\b",
    "motociclismo": r"\b(?:motogp|moto2|moto3|motocicl\w*|trackhouse|fim cev|superbike|motorcycle|motorcycling)\b",
    "ciclismo": r"\b(?:ciclismo|cycling|cyclocross|ciclocross|ciclista|loenhout|felipe orts|nieuwenhuis)\b",
    "tenis": r"\b(?:tenis|tennis|wimbledon|alcaraz|djokovic)\b",
    "baloncesto": r"\b(?:baloncesto|basketball|nba|acb|lakers|euroliga|euroleague|eurocup|liga endesa|valencia basket)\b"
}

def disciplina_noticia(noticia):
    for campo in ("titular", "categorias", "resumen"):
        texto = normalizar(noticia.get(campo, ""))
        if re.search(r"\b(?:euroliga|euroleague|eurocup|liga endesa|valencia basket|baloncesto|basketball|nba|acb)\b", texto) and not re.search(r"\b(?:futbol|football|soccer|laliga|champions)\b", texto):
            return "baloncesto"
        coincidencias = [d for d, patron in DISCIPLINAS.items() if re.search(patron, texto)]
        if len(coincidencias) == 1:
            return coincidencias[0]
        if len(coincidencias) > 1:
            return None
    return None

def detectar_entidades(noticia):

    titular = normalizar(
        noticia.get("titular", "")
    )

    resumen = re.sub(r"<[^>]*>", " ", str(noticia.get("resumen", "")))[:1500]
    contexto = normalizar(titular + " " + resumen + " " + str(noticia.get("categorias", "")))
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

            if tipo == "EQUIPO" and alias == "barcelona" and re.search(r"\b(?:aeropuerto|ciudad|provincia|puerto) de barcelona\b", titular):
                continue
            if re.search(patron, titular):

                entidades.append({
                    "tipo": tipo,
                    "nombre": consulta
                })

    # Nombres propios del titular: hipótesis, nunca identidad confirmada.
    original = str(noticia.get("titular", ""))
    conocidos = {normalizar(e["nombre"]) for e in entidades}
    for nombre in re.findall(r"\b[A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+(?:[ -][A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]+){1,2}\b", original):
        if normalizar(nombre) not in PROTAGONISTAS and normalizar(nombre) not in conocidos and not any(normalizar(nombre) in normalizar(e["nombre"]) for e in entidades):
            resuelto = resolver_nombre(nombre, contexto)
            if resuelto:
                qid, etiqueta = resuelto
                entidades.append({"tipo": "NOMBRE_POR_VERIFICAR", "nombre": etiqueta, "qid": qid})
                conocidos.add(normalizar(etiqueta))
            else:
                print("[ENTITY] Nombre completo no resuelto:", nombre)
                # No buscar homonimos sin una entidad deportiva resuelta.
            conocidos.add(normalizar(nombre))
    # Apellidos y nombres de clubes no presentes en el catálogo.
    if not entidades:
        excluir = {"salto","oficial","rearme","gigante","lideres","copa","el","la","los","las","un","una","primeras","ya","hoy","ayer","que","como","liga","champions"}
        palabras = re.findall(r"\b[A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]{3,}\b", original)
        for palabra in list(dict.fromkeys(palabras))[:5]:
            if normalizar(palabra) in excluir:
                continue
            if any(re.search(r"\b" + re.escape(normalizar(palabra)) + r"\b", normalizar(e["nombre"])) for e in entidades):
                continue
            resultado = resolver_nombre(palabra, contexto)
            if not resultado:
                continue
            qid, nombre = resultado
            if nombre and normalizar(nombre) not in conocidos:
                entidades.append({"tipo":"NOMBRE_POR_VERIFICAR","nombre":nombre,"qid":qid})
                conocidos.add(normalizar(nombre))
                if len(entidades) >= 2:
                    break
    unicas = list({e.get("qid") or normalizar(e["nombre"]): e for e in entidades}.values())
    return sorted(unicas, key=lambda e: (e["tipo"] == "PROTAGONISTA", bool(e.get("qid"))), reverse=True)


def foto_relevante(entidad, recurso):
    nombre = normalizar(entidad["nombre"])
    titulo = normalizar(recurso.get("titulo", ""))
    if re.search(r"\b(?:comic|comics|manga|cosplay|salon del comic|book fair|comic con|chart|graph|diagram|infographic|statistics|ranking|logo|map|flag|grafico|diagrama|estadisticas|escudo|bandera|badge|museum|museo|monument|monumento|statue|estatua|railway|station|trophy cabinet|silverware|memorabilia|souvenir|locker|lockers|locker room|dressing room|changing room|vestuario|vestuarios|taquilla|taquillas|changing rooms|dressing rooms|umkleide|spind|spinde)\b", titulo):
        return False
    if re.search(r"\b(?:restaurant|restaurante|laboratory|laboratorio|gala|television|street|calle|neighborhood|neighbourhood|toyota|license plate|press room|press conference room|sala de prensa)\b", titulo):
        return False
    qid = entidad.get("qid")
    if qid and recurso.get("wikidata_id") == qid and recurso.get("metodo_busqueda") == "Wikidata P18":
        return True
    if qid and recurso.get("categoria_qid") == qid and entidad.get("tipo") not in ("PROTAGONISTA", "EQUIPO"):
        return True
    palabras = re.findall(r"\w+", nombre)
    genericas = {"football", "team", "basketball", "stadium", "tennis", "courts", "formula", "one", "fc", "cf", "rcd"}
    palabras = [p for p in palabras if p not in genericas]
    return bool(palabras) and all(re.search(r"\b" + re.escape(p) + r"\b", titulo) for p in palabras)


def contexto_foto_valido(noticia, recurso):
    # La disciplina de la noticia y la de la foto deben coincidir.
    # Si Commons/Wikidata no aporta metadatos deportivos verificables, se rechaza.
    foto = normalizar(" ".join(str(recurso.get(k, "")) for k in ("titulo", "descripcion", "categorias")))
    disciplina = disciplina_noticia(noticia)
    patrones_foto = {
        "padel": r"\b(?:padel|paddle tennis|premier padel|world padel tour)\b",
        "formula 1": r"\b(?:formula 1|formula one|f1|grand prix|formula racing|fia formula one)\b",
        "mma": r"\b(?:mma|ufc|mixed martial arts|artes marciales mixtas|octagon|octagono|bellator|pfl)\b",
        "futbol": r"\b(?:futbol|football|soccer|laliga|champions league|fifa|uefa|stadium|stadion|estadio|footballer|soccer player)\b",
        "motociclismo": r"\b(?:motogp|moto2|moto3|motocicl\w*|trackhouse|fim cev|superbike|motorcycle|motorcycling|motorbike|motorbike racing)\b",
        "ciclismo": r"\b(?:ciclismo|cycling|cyclist|cyclocross|ciclocross|tour de france|vuelta|giro d'italia|vuelta a espana)\b",
        "tenis": r"\b(?:tenis|tennis|wimbledon|atp|wta|roland garros|us open|tennis player)\b",
        "baloncesto": r"\b(?:baloncesto|basketball|nba|acb|euroliga|euroleague|eurocup|liga endesa|basketball player)\b",
    }
    patron = patrones_foto.get(disciplina)
    return bool(patron and re.search(patron, foto))


def buscar_recursos_noticia(noticia):

    titular = normalizar(noticia.get("titular", ""))
    if re.search(r"\b(?:acoso|abuso|agresion sexual|violacion|maltrato|denuncia|condena|delito)\b", titular):
        print("[RELEVANCE] Noticia delicada: sin fotografias automaticas")
        return []
    print("[CONTEXT] Disciplina:", disciplina_noticia(noticia) or "INDETERMINADA")
    entidades = detectar_entidades(noticia)

    if not entidades:

        print("[INTELLIGENCE] Sin entidades reconocidas")

        return []

    resultados = {}

    for entidad in entidades[:3]:

        consulta = entidad["nombre"]
        if entidad["tipo"] == "PROTAGONISTA" and not entidad.get("qid"):
            resuelto = resolver_nombre(consulta, titular)
            if resuelto:
                entidad = dict(entidad, qid=resuelto[0])

        print(
            "[INTELLIGENCE]",
            entidad["tipo"],
            consulta
        )

        # Wikidata primero: no depende de la búsqueda CirrusSearch.
        candidatas = buscar_fotografias_wikidata(consulta, qid=entidad.get("qid"))
        candidatas = candidatas + buscar_imagenes_wikimedia(consulta)
        if not any(foto_relevante(entidad, foto) for foto in candidatas):
            alternativa = re.sub(r"\b(?:football team|basketball|tennis courts|stadium|Formula One)\b", "", consulta, flags=re.I).strip()
            if alternativa and alternativa != consulta:
                print("[RECOVERY] Consulta alternativa:", alternativa)
                candidatas += buscar_imagenes_wikimedia(alternativa)
        if entidad.get("qid"):
            categoria = obtener_categoria_commons(entidad["qid"])
            if categoria:
                print("[RECOVERY] Categoria Commons:", categoria)
                candidatas += [dict(foto, categoria_qid=entidad["qid"]) for foto in buscar_imagenes_wikimedia(consulta, categoria=categoria)]
        print("[RECOVERY] Candidatas brutas:", consulta, len(candidatas))

        for recurso in candidatas:

            recurso = dict(recurso)

            recurso["consulta"] = consulta
            recurso["qid_sugerido"] = entidad.get("qid")
            recurso.setdefault("entidad", consulta)
            recurso["tipo_imagen"] = "ARCHIVO"
            recurso["revision_pendiente"] = True

            recurso["tipo_entidad"] = entidad["tipo"]
            recurso["identidad_verificada"] = False
            recurso["evidencia_identidad"] = ("P18" if entidad.get("qid") and recurso.get("wikidata_id") == entidad["qid"] and recurso.get("metodo_busqueda") == "Wikidata P18" else "CATEGORIA" if entidad.get("qid") and recurso.get("categoria_qid") == entidad["qid"] else "METADATOS_TITULO")
            ancho, alto = recurso.get("ancho", 0), recurso.get("alto", 0)
            recurso["puntuacion"] = (40 if recurso.get("metodo_busqueda") == "Wikidata P18" else 0) + (20 if entidad["tipo"] == "PROTAGONISTA" else 0) + (min(20, int(min(ancho, alto)/60)) if ancho and alto else 0)
            if ancho and alto:
                recurso["puntuacion"] += max(0, 15 - int(abs(ancho/alto - 1.3)*10))
            titulo_foto = normalizar(recurso.get("titulo", ""))
            palabras_nombre = [p for p in normalizar(consulta).split() if len(p) > 3]
            coincidencias = sum(bool(re.search(r"\b" + re.escape(p) + r"\b", titulo_foto)) for p in palabras_nombre)
            recurso["puntuacion"] += min(24, coincidencias * 12)
            if entidad["tipo"] == "PROTAGONISTA":
                if any(p in titulo_foto for p in ("portrait", "retrato", "headshot")):
                    recurso["puntuacion"] += 12
                if any(p in titulo_foto for p in ("team photo", "group photo", "foto de equipo")):
                    recurso["puntuacion"] -= 15
            if entidad.get("qid") and recurso.get("wikidata_id") == entidad["qid"]:
                recurso["puntuacion"] += 45
            # Favorecer fotografías recientes y penalizar material claramente antiguo.
            fecha_foto = str(recurso.get("fecha_foto", ""))
            anios = [int(y) for y in re.findall(r"(?<!\d)(?:19|20)\d{2}(?!\d)", fecha_foto)]
            if anios:
                antiguedad = datetime.now().year - max(anios)
                if antiguedad <= 1:
                    recurso["puntuacion"] += 20
                elif antiguedad <= 3:
                    recurso["puntuacion"] += 8
                elif antiguedad >= 5:
                    recurso["puntuacion"] -= 25
            if entidad.get("qid") and recurso.get("categoria_qid") == entidad["qid"]:
                recurso["puntuacion"] += 20
            if re.search(r"\b(?:match|training|race|cycling|cyclocross|championship|tournament|partido|entrenamiento|carrera|campeonato|open|cup|tour|vs)\b", titulo_foto):
                recurso["puntuacion"] += 18
            if re.search(r"\b(?:trophy|trofeo|building|edificio|entrance|exterior|scarf|shirt|camiseta)\b", titulo_foto):
                recurso["puntuacion"] -= 25
            umbral = 24 if entidad["tipo"] in ("EQUIPO", "LUGAR") else 35
            if not contexto_foto_valido(noticia, recurso):
                print("[CONTEXT] Rechazada:", recurso.get("titulo", ""))
                continue
            if not foto_relevante(entidad, recurso):
                print("[RELEVANCE] Rechazada por identidad:", recurso.get("titulo", ""))
                continue
            if recurso["puntuacion"] < umbral:
                print("[RELEVANCE] Rechazada por puntuacion:", recurso.get("titulo", ""), recurso["puntuacion"], "minimo", umbral)
                continue
            clave = recurso.get("origen")
            if clave and (clave not in resultados or recurso["puntuacion"] > resultados[clave]["puntuacion"]):
                resultados[clave] = recurso

    ordenadas = sorted(resultados.values(), key=lambda r: r["puntuacion"], reverse=True)[:12]
    for i, recurso in enumerate(ordenadas):
        recurso["recomendada_para_revision"] = i == 0
        print("[PHOTO RANK]", i+1, recurso["puntuacion"], recurso.get("titulo", ""))
    return ordenadas


if __name__ == "__main__":

    print("PLZA+ MEDIA INTELLIGENCE v2.0")

    pruebas = [
        "Mbappe marca un doblete con el Real Madrid",
        "Fernando Alonso consigue un podio",
        "Alcaraz conquista Wimbledon",
        "Doncic lidera la victoria de los Lakers",
        "El Bernabeu acogera una final",
        "Los deseos de Laporta para 2027: otra Liga y la Champions",
        "Chapecoense vuelve a competir",
        "Jenni Hermoso habla de Luis Rubiales"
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
