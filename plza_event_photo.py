"""Event Photo: contextual search and review-only source references."""
import re
from urllib.parse import urlsplit
from plza_media_intelligence import detectar_entidades, normalizar, disciplina_noticia, contexto_foto_valido, foto_relevante
from plza_media import buscar_imagenes_wikimedia

def referencias_originales(n):
    url = n.get("imagen")
    if isinstance(url,str) and urlsplit(url).scheme == "https" and urlsplit(url).hostname:
        return [{"url":url,"articulo":n.get("enlace"),"estado":"PERMISO_NO_VERIFICADO"}]
    return []

def consultas_evento(n, entidades):
    nombres = [e["nombre"] for e in entidades if e["tipo"] != "LUGAR"][:3]
    if not nombres:
        return []
    disciplina = disciplina_noticia(n) or ""
    consultas = [" ".join(nombres + [disciplina]).strip()]
    if len(nombres) > 1:
        consultas.append(" ".join(nombres[:2]))
    return list(dict.fromkeys(consultas))

def buscar_evento(n):
    entidades = detectar_entidades(n)
    if len(entidades) < 2:
        return []
    resultados = {}
    for consulta in consultas_evento(n, entidades):
        for f in buscar_imagenes_wikimedia(consulta):
            if not contexto_foto_valido(n,f):
                continue
            if not all(foto_relevante(e,f) for e in entidades[:2]):
                continue
            if not f.get("origen"):
                continue
            resultados[f["origen"]] = dict(f, tipo_imagen="ARCHIVO", tipo_entidad="CONJUNTO", evidencia_identidad="METADATOS_TITULO", revision_pendiente=True, identidad_verificada=False, puntuacion=150)
    return list(resultados.values())[:4]
