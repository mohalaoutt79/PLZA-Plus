"""PLZA+ motor recuperado. Importar no publica ni consulta RSS."""

from pathlib import Path
import os
BASE_PLZA = Path(__file__).resolve().parent

import feedparser

FUENTES_DEPORTIVAS = {
    "MARCA": "https://www.marca.com/rss/googlenews/portada.xml",
    "MUNDO DEPORTIVO": "https://www.mundodeportivo.com/feed/rss/home/"
}

def comprobar_fuentes():

    for nombre, url in FUENTES_DEPORTIVAS.items():

        feed = feedparser.parse(url)

        print("\n" + "=" * 50)
        print(nombre)
        print("=" * 50)

        print("Estado HTTP:", feed.get("status", "Desconocido"))
        print("Noticias disponibles:", len(feed.entries))

        for i, noticia_rss in enumerate(feed.entries[:5], 1):

            print(f"\n{i}. {noticia_rss.get('title', 'Sin título')}")
            print("Enlace:", noticia_rss.get("link", "Sin enlace"))

import feedparser

import requests

import hashlib

import re

import html

import calendar
from urllib.parse import urljoin, urlsplit

from datetime import datetime, timezone

def limpiar_texto(texto):

    texto = re.sub(r"<[^>]+>", " ", texto)
    texto = html.unescape(texto)

    return " ".join(texto.split())

def extraer_imagen_rss(entrada, enlace):
    candidatos = []
    for campo in ("media_content", "media_thumbnail", "enclosures", "links"):
        for recurso in entrada.get(campo, []):
            tipo = str(recurso.get("type", "")).lower()
            medio = str(recurso.get("medium", "")).lower()
            url = recurso.get("url") or recurso.get("href")
            if not isinstance(url, str):
                continue
            url = urljoin(enlace, url)
            partes = urlsplit(url)
            if partes.scheme != "https" or not partes.hostname:
                continue
            if (campo == "media_thumbnail" or medio == "image"
                    or tipo.startswith("image/")
                    or (campo in ("media_content", "enclosures")
                        and not tipo and medio in ("", "image")
                        and partes.path.lower().endswith((".jpg", ".jpeg", ".png", ".webp")))):
                candidatos.append(url)
    return candidatos[0] if candidatos else None


def recopilar_noticias():

    noticias = []
    identificadores = set()

    for medio, url in FUENTES_DEPORTIVAS.items():

        try:

            respuesta = requests.get(url, timeout=30)
            respuesta.raise_for_status()

            feed = feedparser.parse(respuesta.content)

            contador = 0

            for entrada in feed.entries:

                titular = limpiar_texto(
                    entrada.get("title", "")
                )

                enlace = entrada.get("link", "")

                if not titular or not enlace:
                    continue

                identificador = hashlib.sha256(
                    enlace.encode("utf-8")
                ).hexdigest()

                if identificador in identificadores:
                    continue

                identificadores.add(identificador)

                resumen = limpiar_texto(
                    entrada.get("summary", "")
                )

                fecha_rss = (
                    entrada.get("published_parsed")
                    or entrada.get("updated_parsed")
                )

                fecha = (
                    datetime.fromtimestamp(
                        calendar.timegm(fecha_rss),
                        tz=timezone.utc
                    ).isoformat()
                    if fecha_rss else None
                )

                categorias = [
                    etiqueta.get("term", "")
                    for etiqueta in entrada.get("tags", [])
                ]

                imagen = extraer_imagen_rss(entrada, enlace)

                noticia = {
                    "id": identificador,
                    "fuente": medio,
                    "titular": titular,
                    "resumen": resumen,
                    "enlace": enlace,
                    "fecha": fecha,
                    "categorias": categorias,
                    "imagen": imagen,
                    "imagen_autorizada": False
                }

                if not es_noticia_deportiva(noticia):
                    print(f"[RSS] Descartada por filtro: {titular}")
                    continue

                noticias.append(noticia)
                print(f"[RSS] Imagen detectada: {'SI' if imagen else 'NO'} | {titular}")

                contador += 1

            print(f"✓ {medio}: {contador} noticias")

        except Exception as error:

            print(f"✗ {medio}: {error}")

    noticias.sort(
        key=lambda n: n["fecha"] or "",
        reverse=True
    )

    return noticias

import unicodedata

import re

from collections import Counter

DEPORTES = {
    "FÚTBOL": [
        "futbol", "laliga", "champions league",
        "premier league", "bundesliga", "serie a",
        "liga europa", "copa del rey", "ligue 1"
    ],
    "BALONCESTO": [
        "baloncesto", "basket", "nba",
        "euroliga", "acb", "wnba"
    ],
    "FÓRMULA 1": [
        "formula 1", "formula1", "f1"
    ],
    "MOTOCICLISMO": [
        "motogp", "moto2", "moto3",
        "motociclismo", "superbikes"
    ],
    "TENIS": [
        "tenis", "atp", "wta",
        "wimbledon", "roland garros"
    ],
    "CICLISMO": [
        "ciclismo", "tour de francia",
        "giro de italia", "vuelta a espana"
    ],
    "BALONMANO": [
        "balonmano", "asobal"
    ],
    "ATLETISMO": [
        "atletismo", "maraton"
    ],
    "NATACIÓN": [
        "natacion", "waterpolo"
    ],
    "PÁDEL": [
        "padel", "premier padel"
    ],
    "GOLF": [
        "golf", "ryder cup", "pga"
    ],
    "VOLEIBOL": [
        "voleibol", "volleyball"
    ],
    "RUGBY": [
        "rugby", "seis naciones"
    ],
    "BOXEO": [
        "boxeo"
    ],
    "MMA": [
        "mma", "ufc"
    ],
    "DEPORTES OLÍMPICOS": [
        "juegos olimpicos", "olimpiadas"
    ],
    "AUTOMOVILISMO": [
        "automovilismo", "rally",
        "dakar", "nascar", "indycar"
    ]
}

def normalizar(texto):

    texto = unicodedata.normalize("NFD", texto.lower())

    return "".join(
        c for c in texto
        if unicodedata.category(c) != "Mn"
    )

def detectar_deporte(noticia):

    campos = [
        (" ".join(noticia["categorias"]), 5),
        (noticia["enlace"], 3),
        (noticia["titular"], 2),
        (noticia["resumen"], 1)
    ]

    puntuaciones = Counter()

    for texto, peso in campos:

        texto = normalizar(texto)
        texto = re.sub(r"[-_/]", " ", texto)

        for deporte, palabras in DEPORTES.items():

            for palabra in palabras:

                patron = (
                    r"\b" + re.escape(palabra) + r"\b"
                )

                if re.search(patron, texto):

                    puntuaciones[deporte] += peso

    if not puntuaciones:
        return "SIN CLASIFICAR"

    ranking = puntuaciones.most_common()

    if len(ranking) > 1 and ranking[0][1] == ranking[1][1]:
        return "SIN CLASIFICAR"

    return ranking[0][0]

def es_noticia_deportiva(noticia):
    # Filtro conservador: no publicar contenido sin evidencia deportiva.
    secciones = normalizar(urlsplit(noticia.get("enlace", "")).path)
    categorias = normalizar(" ".join(noticia.get("categorias", [])))
    titular = normalizar(noticia.get("titular", ""))
    ajenas = r"\b(loteria|loterias|euromillones|primitiva|horoscopo|recetas|sucesos|television|gente|el gordo)\b"
    if re.search(ajenas, secciones.replace("-", " ")) or re.search(ajenas, categorias):
        return False
    if re.search(r"\b(loteria de navidad|sorteo de navidad|euromillones|horoscopo)\b", titular):
        return False
    return detectar_deporte(noticia) != "SIN CLASIFICAR"


COMPETICIONES = {
    "FÚTBOL": {
        "LALIGA": ["laliga", "liga ea sports", "primera division"],
        "LALIGA HYPERMOTION": ["hypermotion", "segunda division"],
        "CHAMPIONS LEAGUE": ["champions league", "liga de campeones"],
        "EUROPA LEAGUE": ["europa league"],
        "CONFERENCE LEAGUE": ["conference league"],
        "PREMIER LEAGUE": ["premier league"],
        "BUNDESLIGA": ["bundesliga"],
        "SERIE A": ["serie a"],
        "LIGUE 1": ["ligue 1"],
        "COPA DEL REY": ["copa del rey"],
        "MUNDIAL": ["mundial de futbol", "copa mundial fifa"],
        "EUROCOPA": ["eurocopa"]
    },

    "BALONCESTO": {
        "NBA": ["nba"],
        "WNBA": ["wnba"],
        "EUROLIGA": ["euroliga", "euroleague"],
        "LIGA ENDESA": ["liga endesa", "acb"],
        "EUROCUP": ["eurocup"]
    },

    "FÓRMULA 1": {
        "FÓRMULA 1": ["formula 1", "formula1", "f1"]
    },

    "MOTOCICLISMO": {
        "MOTOGP": ["motogp"],
        "MOTO2": ["moto2"],
        "MOTO3": ["moto3"],
        "SUPERBIKES": ["superbikes", "wsbk"]
    },

    "TENIS": {
        "WIMBLEDON": ["wimbledon"],
        "ROLAND GARROS": ["roland garros"],
        "US OPEN": ["us open"],
        "AUSTRALIAN OPEN": ["australian open"],
        "ATP": ["atp"],
        "WTA": ["wta"]
    },

    "CICLISMO": {
        "TOUR DE FRANCIA": ["tour de francia"],
        "GIRO DE ITALIA": ["giro de italia"],
        "LA VUELTA": ["vuelta a espana"]
    },

    "PÁDEL": {
        "PREMIER PADEL": ["premier padel"]
    },

    "BALONMANO": {
        "LIGA ASOBAL": ["asobal"]
    },

    "MMA": {
        "UFC": ["ufc"]
    },

    "AUTOMOVILISMO": {
        "DAKAR": ["dakar"],
        "WRC": ["wrc"],
        "NASCAR": ["nascar"],
        "INDYCAR": ["indycar"]
    }
}

def detectar_competicion(noticia):

    deporte = noticia["deporte"]

    opciones = COMPETICIONES.get(deporte, {})

    campos = [
        (" ".join(noticia["categorias"]), 5),
        (noticia["enlace"], 3),
        (noticia["titular"], 2),
        (noticia["resumen"], 1)
    ]

    puntuaciones = Counter()

    for texto, peso in campos:

        texto = normalizar(texto)
        texto = re.sub(r"[-_/]", " ", texto)

        for competicion, palabras in opciones.items():

            for palabra in palabras:

                patron = r"\b" + re.escape(palabra) + r"\b"

                if re.search(patron, texto):

                    puntuaciones[competicion] += peso

    ranking = puntuaciones.most_common()

    if not ranking:
        return "ACTUALIDAD DEPORTIVA"

    if len(ranking) > 1 and ranking[0][1] == ranking[1][1]:
        return "ACTUALIDAD DEPORTIVA"

    return ranking[0][0]

TIPOS_NOTICIAS = {
    "TRANSFERENCIA": [
        "fichaje", "ficha por", "traspaso",
        "mercado de fichajes", "cesion",
        "renovacion", "nuevo fichaje"
    ],

    "BREAKING_NEWS": [
        "ultima hora", "comunicado oficial",
        "destituido", "dimision"
    ],

    "DECLARACIONES": [
        "rueda de prensa", "declaraciones",
        "confiesa", "asegura", "entrevista"
    ],

    "ALINEACIONES": [
        "alineacion oficial", "once inicial",
        "once titular", "alineaciones confirmadas"
    ],

    "CLASIFICACION": [
        "tabla de clasificacion",
        "asi queda la clasificacion",
        "clasificacion general"
    ],

    "MVP": [
        "jugador del partido",
        "mejor jugador del partido",
        "man of the match"
    ],

    "ESTADISTICAS": [
        "estadisticas", "comparativa",
        "datos del partido"
    ],

    "CRONOLOGIA": [
        "minuto a minuto",
        "momentos clave", "cronologia"
    ]
}

def detectar_tipo(noticia):

    titular = normalizar(noticia["titular"])
    resumen = normalizar(noticia["resumen"])

    texto = titular + " " + resumen

    if noticia["deporte"] in [
        "FÓRMULA 1",
        "MOTOCICLISMO",
        "AUTOMOVILISMO"
    ]:

        if re.search(
            r"\b(gana|victoria|podio|pole|resultado)\b",
            titular
        ):
            return "MOTORSPORT"

    if noticia["deporte"] in [
        "FÚTBOL", "BALONCESTO", "BALONMANO"
    ]:

        if re.search(
            r"\b\d{1,3}\s*[-–]\s*\d{1,3}\b",
            titular
        ):
            return "RESULTADO_FINAL"

    puntuaciones = Counter()

    for tipo, palabras in TIPOS_NOTICIAS.items():

        for palabra in palabras:

            patron = r"\b" + re.escape(palabra) + r"\b"

            if re.search(patron, titular):
                puntuaciones[tipo] += 3

            elif re.search(patron, resumen):
                puntuaciones[tipo] += 1

    ranking = puntuaciones.most_common()

    if not ranking:
        return "EDITORIAL"

    if len(ranking) > 1 and ranking[0][1] == ranking[1][1]:
        return "EDITORIAL"

    return ranking[0][0]

IDENTIDAD_COMPETICIONES = {
    "LALIGA": "#FF4B44",
    "LALIGA HYPERMOTION": "#FF914D",
    "CHAMPIONS LEAGUE": "#85ACFF",
    "EUROPA LEAGUE": "#FF7900",
    "CONFERENCE LEAGUE": "#43DB83",
    "PREMIER LEAGUE": "#5CFFB1",
    "BUNDESLIGA": "#FF3333",
    "SERIE A": "#4285FF",
    "LIGUE 1": "#C5FF36",
    "COPA DEL REY": "#EAC66D",
    "MUNDIAL": "#EAC66D",
    "EUROCOPA": "#62AAFF",
    "NBA": "#4285FF",
    "WNBA": "#FF8700",
    "EUROLIGA": "#FF7900",
    "LIGA ENDESA": "#62AAFF",
    "FÓRMULA 1": "#FF3434",
    "MOTOGP": "#FF334D",
    "MOTO2": "#FF914D",
    "MOTO3": "#62AAFF",
    "WIMBLEDON": "#B99AFF",
    "ROLAND GARROS": "#D97742",
    "US OPEN": "#62AAFF",
    "AUSTRALIAN OPEN": "#00BFFF",
    "TOUR DE FRANCIA": "#FFDD00",
    "GIRO DE ITALIA": "#FF79B0",
    "LA VUELTA": "#FF3434",
    "UFC": "#FF3434"
}

IDENTIDAD_DEPORTES = {
    "FÚTBOL": "#D5FF40",
    "BALONCESTO": "#FF8700",
    "FÓRMULA 1": "#FF3434",
    "MOTOCICLISMO": "#FF334D",
    "TENIS": "#C5FF50",
    "CICLISMO": "#FFDD00",
    "BALONMANO": "#62AAFF",
    "ATLETISMO": "#FF914D",
    "NATACIÓN": "#00C8FF",
    "PÁDEL": "#A5FF45",
    "GOLF": "#43DB83",
    "VOLEIBOL": "#FFDD00",
    "RUGBY": "#43DB83",
    "BOXEO": "#FF4141",
    "MMA": "#FF3434",
    "DEPORTES OLÍMPICOS": "#EAC66D",
    "AUTOMOVILISMO": "#FF3434"
}

def obtener_color(noticia):

    if noticia["tipo_detectado"] == "BREAKING_NEWS":
        return "#FF233D"

    competicion = noticia["competicion"]
    deporte = noticia["deporte"]

    return IDENTIDAD_COMPETICIONES.get(
        competicion,
        IDENTIDAD_DEPORTES.get(
            deporte,
            "#D5FF40"
        )
    )

CLUBES_PLZA = {}

def registrar_club(nombre, color, secundario, alias):

    CLUBES_PLZA[nombre] = {
        "nombre": nombre,
        "color": color,
        "color_secundario": secundario,
        "alias": alias
    }

registrar_club("REAL MADRID", "#FFFFFF", "#C9A84C",
               ["real madrid", "real madrid cf", "madrid"])

registrar_club("FC BARCELONA", "#004D98", "#A50044",
               ["barcelona", "fc barcelona", "barça", "barca"])

registrar_club("ATLÉTICO DE MADRID", "#CB3524", "#FFFFFF",
               ["atletico", "atletico de madrid", "atleti"])

registrar_club("ESPANYOL", "#007FC8", "#FFFFFF",
               ["espanyol", "rcd espanyol", "español"])

registrar_club("VALENCIA", "#F58220", "#FFFFFF",
               ["valencia", "valencia cf"])

registrar_club("REAL BETIS", "#00954C", "#FFFFFF",
               ["betis", "real betis", "real betis balompie"])

registrar_club("SEVILLA", "#D71920", "#FFFFFF",
               ["sevilla", "sevilla fc"])

registrar_club("ATHLETIC CLUB", "#EE2523", "#FFFFFF",
               ["athletic", "athletic club", "athletic de bilbao"])

registrar_club("REAL SOCIEDAD", "#0067B1", "#FFFFFF",
               ["real sociedad", "la real"])

registrar_club("VILLARREAL", "#FFE500", "#005187",
               ["villarreal", "villarreal cf"])

registrar_club("GIRONA", "#CD2534", "#FFFFFF",
               ["girona", "girona fc"])

registrar_club("CELTA DE VIGO", "#8AC3EE", "#FFFFFF",
               ["celta", "celta de vigo", "rc celta"])

registrar_club("OSASUNA", "#D91A21", "#002D62",
               ["osasuna", "ca osasuna"])

registrar_club("GETAFE", "#005999", "#FFFFFF",
               ["getafe", "getafe cf"])

registrar_club("RAYO VALLECANO", "#E53027", "#FFFFFF",
               ["rayo", "rayo vallecano"])

registrar_club("MALLORCA", "#E20613", "#000000",
               ["mallorca", "rcd mallorca"])

registrar_club("ALAVÉS", "#0055A4", "#FFFFFF",
               ["alaves", "deportivo alaves"])

registrar_club("DEPORTIVO", "#0067B1", "#FFFFFF",
               ["deportivo", "deportivo de la coruña", "depor"])

registrar_club("ELCHE", "#00843D", "#FFFFFF",
               ["elche", "elche cf"])

registrar_club("LEVANTE", "#005CA9", "#A50044",
               ["levante", "levante ud"])

registrar_club("OVIEDO", "#0055A4", "#FFFFFF",
               ["oviedo", "real oviedo"])

registrar_club("LAS PALMAS", "#FFE500", "#0055A4",
               ["las palmas", "ud las palmas"])

import unicodedata

import re

def normalizar_club(texto):

    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(
        c for c in texto
        if not unicodedata.combining(c)
    )

    return re.sub(r"\s+", " ", texto.lower()).strip()

def resolver_club(nombre):

    nombre = normalizar_club(nombre)

    if nombre in ["madrid", "espanol"]:
        return None

    for club in CLUBES_PLZA.values():

        nombres = [club["nombre"]] + club["alias"]

        for alias in nombres:

            if nombre == normalizar_club(alias):
                return club

    return None

import re

import unicodedata

ESTADOS_FICHAJES = {
    "OFICIAL": "#D5FF40",
    "ACUERDO": "#32D399",
    "NEGOCIACIONES": "#FFB800",
    "OFERTA": "#FF8A35",
    "INTERÉS": "#409CFF",
    "RUMOR": "#A970FF",
    "DESCARTADO": "#FF4055"
}

def detectar_estado_fichaje(noticia):

    texto = noticia.get("titular", "").lower()

    texto = "".join(
        c for c in unicodedata.normalize("NFKD", texto)
        if not unicodedata.combining(c)
    )

    reglas = [
        ("DESCARTADO", [
            "fichaje descartado",
            "operacion descartada",
            "no fichara"
        ]),
        ("OFICIAL", [
            "fichaje oficial",
            "anuncia el fichaje",
            "oficializa su fichaje"
        ]),
        ("OFERTA", [
            "oferta", "propuesta", "contraoferta"
        ]),
        ("ACUERDO", [
            "acuerdo cerrado", "acuerdo alcanzado"
        ]),
        ("NEGOCIACIONES", [
            "negocia", "negociaciones",
            "conversaciones"
        ]),
        ("INTERÉS", [
            "interes", "pretende",
            "en su agenda", "objetivo"
        ])
    ]

    for estado, palabras in reglas:
        if any(
            re.search(r"\b" + re.escape(p) + r"\b", texto)
            for p in palabras
        ):
            return estado

    return "RUMOR"

def detectar_clubes_fichaje(noticia):

    texto = normalizar_club(
        noticia.get("titular", "")
    )

    encontrados = []

    for club in CLUBES_PLZA.values():

        nombres = [club["nombre"]] + club["alias"]

        for alias in nombres:

            alias = normalizar_club(alias)

            if alias in ["madrid", "espanol"]:
                continue

            patron = r"\b" + re.escape(alias) + r"\b"

            if re.search(patron, texto):

                encontrados.append(club)
                break

    return encontrados

def detectar_estado_fichaje(noticia):

    texto = normalizar_club(
        noticia.get("titular", "")
    )

    deporte = normalizar_club(
        noticia.get("deporte", "")
    )

    if deporte != "futbol":
        return None

    if any(x in texto for x in [
        "en directo",
        "mercado de fichajes hoy",
        "rumores, altas y bajas"
    ]):
        return None

    reglas = [
        ("DESCARTADO", [
            "fichaje descartado",
            "operacion descartada",
            "no fichara"
        ]),
        ("OFICIAL", [
            "hace oficial el fichaje",
            "fichaje oficial",
            "anuncia el fichaje",
            "oficializa su fichaje",
            "anuncia la incorporacion"
        ]),
        ("OFERTA", [
            "oferta",
            "contraoferta",
            "propuesta economica"
        ]),
        ("ACUERDO", [
            "acuerdo cerrado",
            "acuerdo alcanzado",
            "principio de acuerdo"
        ]),
        ("NEGOCIACIONES", [
            "negocia",
            "negociaciones",
            "conversaciones"
        ]),
        ("INTERÉS", [
            "interes",
            "pretende fichar",
            "en su agenda"
        ]),
        ("RUMOR", [
            "posible fichaje",
            "podria fichar",
            "rumor de fichaje"
        ])
    ]

    for estado, expresiones in reglas:

        for expresion in expresiones:

            patron = r"\b" + re.escape(expresion) + r"\b"

            if re.search(patron, texto):
                return estado

    return None

def extraer_datos_fichaje(noticia):

    estado = detectar_estado_fichaje(noticia)

    if estado is None:
        return None

    titular = noticia["titular"]
    clubes = detectar_clubes_fichaje(noticia)

    jugador = None
    destino = None

    patrones = [
        r"oferta (?:del|de la|de)\s+(.+?)\s+por\s+(.+)",
        r"^(.+?)\s+hace oficial el fichaje de\s+(.+)",
        r"^(.+?)\s+anuncia el fichaje de\s+(.+)",
        r"^(.+?)\s+oficializa el fichaje de\s+(.+)"
    ]

    for patron in patrones:

        coincidencia = re.search(
            patron,
            titular,
            re.IGNORECASE
        )

        if coincidencia:

            nombre_club = coincidencia.group(1).strip()

            jugador = re.split(
                r'[,;:|]',
                coincidencia.group(2)
            )[0].strip().rstrip(".")

            destino = resolver_club(nombre_club)

            break

    return {
        "estado": estado,
        "color_estado": ESTADOS_FICHAJES[estado],
        "jugador": jugador,
        "club_origen": None,
        "club_destino": destino,
        "clubes_mencionados": [
            c["nombre"] for c in clubes
        ]
    }

resolver_club_original = globals().get(
    "resolver_club_original",
    resolver_club
)

def resolver_club(nombre):

    if not nombre:
        return None

    nombre = normalizar_club(nombre)

    nombre = re.sub(
        r"^(el|la|los|las)\s+",
        "",
        nombre
    )

    return resolver_club_original(nombre)

import hashlib

import json

import re

import unicodedata

from pathlib import Path

from urllib.parse import urlsplit, urlunsplit

def normalizar_titular_plza(texto):

    texto = unicodedata.normalize("NFKD", texto)

    texto = "".join(
        c for c in texto
        if not unicodedata.combining(c)
    )

    texto = texto.lower()
    texto = re.sub(r"[^\w\s]", " ", texto)

    return " ".join(texto.split())

def identificar_noticia(noticia):

    enlace = (
        noticia.get("enlace")
        or noticia.get("link")
        or noticia.get("url")
    )

    if enlace:
        partes = urlsplit(enlace)

        identidad = urlunsplit((
            partes.scheme.lower(),
            partes.netloc.lower(),
            partes.path.rstrip("/"),
            partes.query,
            ""
        ))

    else:
        identidad = normalizar_titular_plza(
            noticia["titular"]
        )

    return hashlib.sha256(
        identidad.encode("utf-8")
    ).hexdigest()

def cargar_historial_plza():

    if HISTORIAL_PLZA.exists():

        return set(json.loads(
            HISTORIAL_PLZA.read_text(encoding="utf-8")
        ))

    return set()

def filtrar_duplicados_plza(noticias):

    vistos = cargar_historial_plza()
    nuevas = []

    for noticia in noticias:

        identificador = identificar_noticia(noticia)

        if identificador in vistos:
            continue

        vistos.add(identificador)
        nuevas.append(noticia)

    return nuevas

from difflib import SequenceMatcher

PALABRAS_VACIAS = {
    "el", "la", "los", "las", "de", "del",
    "en", "un", "una", "por", "para",
    "con", "y", "a", "que", "segun"
}

def palabras_clave_plza(titular):

    texto = normalizar_titular_plza(titular)

    return {
        palabra for palabra in texto.split()
        if palabra not in PALABRAS_VACIAS
    }

def similitud_noticias(a, b):

    texto_a = normalizar_titular_plza(a["titular"])
    texto_b = normalizar_titular_plza(b["titular"])

    similitud_texto = SequenceMatcher(
        None, texto_a, texto_b
    ).ratio()

    palabras_a = palabras_clave_plza(a["titular"])
    palabras_b = palabras_clave_plza(b["titular"])

    union = palabras_a | palabras_b

    similitud_palabras = (
        len(palabras_a & palabras_b) / len(union)
        if union else 0
    )

    return max(similitud_texto, similitud_palabras)

import re

def contexto_compatible_plza(a, b):

    texto_a = normalizar_titular_plza(a["titular"])
    texto_b = normalizar_titular_plza(b["titular"])

    patron = r"\b\d+\s*[-–:]\s*\d+\b"

    marcador_a = re.search(patron, a["titular"])
    marcador_b = re.search(patron, b["titular"])

    # No agrupar resultados diferentes
    if marcador_a and marcador_b:

        numeros_a = re.findall(r"\d+", marcador_a.group())
        numeros_b = re.findall(r"\d+", marcador_b.group())

        if numeros_a != numeros_b:
            return False

    palabras_genericas = {
        "resumen", "partido", "resultado",
        "confirma", "confirman", "peores",
        "presagios", "ultima", "hora",
        "temporada", "futbol", "noticia"
    }

    palabras_a = (
        palabras_clave_plza(a["titular"])
        - palabras_genericas
    )

    palabras_b = (
        palabras_clave_plza(b["titular"])
        - palabras_genericas
    )

    comunes = palabras_a & palabras_b

    return len(comunes) >= 2

def agrupar_historias_plza(coincidencias):

    historias = []

    for coincidencia in coincidencias:

        a = coincidencia["noticia_a"]
        b = coincidencia["noticia_b"]

        titulares = {
            a["titular"],
            b["titular"]
        }

        relacionados = [
            historia for historia in historias
            if titulares & set(historia.keys())
        ]

        nueva_historia = {
            a["titular"]: a,
            b["titular"]: b
        }

        for historia in relacionados:
            nueva_historia.update(historia)
            historias.remove(historia)

        historias.append(nueva_historia)

    return [
        list(historia.values())
        for historia in historias
    ]

def puntuar_noticia_plza(noticia):

    puntos = 0

    if noticia.get("imagen"):
        puntos += 30

    if noticia.get("enlace") or noticia.get("url"):
        puntos += 15

    resumen = noticia.get("resumen") or ""

    puntos += min(len(resumen) // 20, 20)

    tipo = detectar_tipo(noticia)

    if tipo == "RESULTADO_FINAL":
        puntos += 25

    elif tipo == "TRANSFERENCIA":

        datos = extraer_datos_fichaje(noticia)

        if datos:
            puntos += 20

    titular = noticia.get("titular", "")

    if 25 <= len(titular) <= 120:
        puntos += 10

    return puntos

def seleccionar_principal_plza(historia):

    ordenadas = sorted(
        historia,
        key=puntuar_noticia_plza,
        reverse=True
    )

    return {
        "principal": ordenadas[0],
        "relacionadas": ordenadas[1:],
        "total": len(ordenadas)
    }

def planificar_multislide_plza(historia):

    principal = historia["principal"]
    relacionadas = historia["relacionadas"]

    tipo = detectar_tipo(principal)

    slides = [
        {
            "tipo": tipo,
            "funcion": "PORTADA",
            "noticia": principal
        }
    ]

    complementarias = []

    for noticia in relacionadas:

        tipo_relacionado = detectar_tipo(noticia)

        complementarias.append({
            "tipo": tipo_relacionado,
            "noticia": noticia,
            "estado": "PENDIENTE DE VALIDAR"
        })

    return {
        "titular": principal["titular"],
        "slides": slides,
        "complementarias": complementarias,
        "total": len(slides)
    }

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from IPython.display import display

def renderizar_multislide_plza(slides, identificador):

    if not slides:
        return []

    if len(slides) > 5:
        raise ValueError("Máximo de 5 tarjetas")

    tarjetas = []
    total = len(slides)

    for i, datos in enumerate(slides, 1):

        datos = datos.copy()
        tipo = datos["tipo"]

        generador = GENERADORES_MULTISLIDE.get(tipo)

        if generador is None:
            raise ValueError(f"Plantilla desconocida: {tipo}")

        datos["pagina"] = (
            f"{i:02d}/{total:02d}"
            if total > 1 else None
        )

        imagen = generador(datos)

        if not isinstance(imagen, Image.Image):
            raise TypeError(
                f"{tipo} no devolvió una imagen"
            )

        tarjetas.append(imagen.convert("RGB"))

    carpeta = CARPETA_MULTISLIDE / identificador
    carpeta.mkdir(exist_ok=True)

    archivos = []

    for i, imagen in enumerate(tarjetas, 1):

        ruta = carpeta / f"slide_{i:02d}.jpg"

        imagen.save(ruta, quality=95)

        archivos.append(str(ruta))

        print(f"✓ Tarjeta {i}/{total}: {ruta}")

        display(
            imagen.resize((324, 405))
        )

    return archivos

from pathlib import Path

import json

def preparar_paquete_plza(
    titular,
    archivos,
    fuente,
    enlace=None,
    prueba=True
):
    if not 1 <= len(archivos) <= 5:
        raise ValueError("Se requieren entre 1 y 5 tarjetas")

    for archivo in archivos:
        if not Path(archivo).is_file():
            raise FileNotFoundError(archivo)

    return {
        "marca": "PLZA+",
        "titular": titular,
        "fuente": fuente,
        "enlace": enlace,
        "formato": "MULTISLIDE" if len(archivos) > 1 else "SINGLE",
        "total_tarjetas": len(archivos),
        "archivos": [str(a) for a in archivos],
        "modo_prueba": prueba,
        "publicable": False
    }

from pathlib import Path

from urllib.parse import urlparse

import json

def preparar_payload_discord_plza(paquete):

    contenido = (
        f"**{paquete['titular']}**\n"
        f"Fuente: {paquete['fuente']}"
    )

    if paquete["modo_prueba"]:
        contenido = "🧪 PRUEBA INTERNA\n" + contenido

    payload = {
        "content": contenido,
        "allowed_mentions": {
            "parse": []
        },
        "attachments": [
            {
                "id": i,
                "filename": Path(archivo).name
            }
            for i, archivo in enumerate(
                paquete["archivos"]
            )
        ]
    }

    enlace = paquete.get("enlace")

    if enlace:
        url = urlparse(enlace)

        if url.scheme in ("https", "http") and url.netloc:
            payload["components"] = [
                {
                    "type": 1,
                    "components": [
                        {
                            "type": 2,
                            "style": 5,
                            "label": "Leer noticia completa",
                            "url": enlace
                        }
                    ]
                }
            ]

    return payload

import os

import json

import requests

from pathlib import Path

from contextlib import ExitStack

def enviar_publicacion_plza(paquete, simulacion=True):

    payload = preparar_payload_discord_plza(paquete)

    if simulacion:
        print("PLZA+ DELIVERY ENGINE")
        print("=" * 50)
        print("Titular:", paquete["titular"])
        print("Formato:", paquete["formato"])
        print("Archivos:", len(paquete["archivos"]))
        print("Modo: SIMULACIÓN")
        print("Envío real: DESACTIVADO")

        return {
            "estado": "SIMULADO",
            "payload": payload
        }

    if paquete.get("modo_prueba", True):
        raise ValueError("Publicación de prueba bloqueada")

    if not paquete.get("publicable", False):
        raise ValueError("Publicación no autorizada")

    token = os.environ.get("DISCORD_TOKEN")
    canal = os.environ.get("DISCORD_CHANNEL_ID")

    if not token or not canal:
        raise ValueError("Faltan las credenciales de Discord")

    url = f"https://discord.com/api/v10/channels/{canal}/messages"

    headers = {
        "Authorization": f"Bot {token}"
    }

    with ExitStack() as stack:

        archivos = {}

        for i, ruta in enumerate(paquete["archivos"]):

            archivo = stack.enter_context(
                open(ruta, "rb")
            )

            archivos[f"files[{i}]"] = (
                Path(ruta).name,
                archivo,
                "image/jpeg"
            )

        respuesta = requests.post(
            url,
            headers=headers,
            data={
                "payload_json": json.dumps(payload)
            },
            files=archivos,
            timeout=60
        )

    respuesta.raise_for_status()

    print("✓ Publicación enviada correctamente")

    return respuesta.json()

HISTORIAL_PLZA = BASE_PLZA / "historial.json"
CARPETA_MULTISLIDE = BASE_PLZA / "plza_multislide"
GENERADORES_MULTISLIDE = {}

def conectar_graficos(modulo):
    nombres = {"RESULTADO_FINAL":"generar_resultado", "ESTADISTICAS":"generar_estadisticas", "DECLARACIONES":"generar_declaraciones", "CLASIFICACION":"generar_clasificacion", "TRANSFERENCIA":"generar_transferencia", "EDITORIAL":"generar_editorial", "BREAKING_NEWS":"generar_breaking", "MOTORSPORT":"generar_motor", "ALINEACIONES":"generar_alineacion", "MVP":"generar_mvp", "CRONOLOGIA":"generar_cronologia"}
    GENERADORES_MULTISLIDE.update({tipo:getattr(modulo,nombre) for tipo,nombre in nombres.items()})
    CARPETA_MULTISLIDE.mkdir(parents=True, exist_ok=True)
    return len(GENERADORES_MULTISLIDE)

def planificar_noticias_plza(noticias, umbral=0.60):
    nuevas = filtrar_duplicados_plza(noticias)
    for n in nuevas:
        n.setdefault("categorias", [])
        n.setdefault("resumen", "")
        n.setdefault("enlace", "")
        n["deporte"] = detectar_deporte(n)
        n["competicion"] = detectar_competicion(n)
        n["tipo_detectado"] = detectar_tipo(n)
    nuevas = [n for n in nuevas if es_noticia_deportiva(n)]
    coincidencias = []
    for i,a in enumerate(nuevas):
        for b in nuevas[i+1:]:
            similitud = similitud_noticias(a,b)
            if similitud >= umbral and contexto_compatible_plza(a,b):
                coincidencias.append({"noticia_a":a,"noticia_b":b,"similitud":similitud})
    historias = agrupar_historias_plza(coincidencias)
    incluidos = {identificar_noticia(n) for h in historias for n in h}
    historias.extend([n] for n in nuevas if identificar_noticia(n) not in incluidos)
    return [planificar_multislide_plza(seleccionar_principal_plza(h)) for h in historias]
