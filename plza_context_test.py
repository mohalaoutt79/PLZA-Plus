from unittest.mock import patch
from plza_media_intelligence import detectar_entidades, disciplina_noticia, contexto_foto_valido, foto_relevante

real = {"titular": "Salto de gigante de la Real Sociedad fuera de casa"}
assert disciplina_noticia(real) == "futbol"
with patch("plza_media_intelligence.resolver_nombre", return_value=None):
    entidades = detectar_entidades(real)
    assert any(e["nombre"] == "Real Sociedad football team" for e in entidades)
    assert not any(e["nombre"].lower() == "salto" for e in entidades)
assert not contexto_foto_valido(real, {"titulo": "Racing gravity - Summer Olympics Beijing 2008.jpg"})
assert contexto_foto_valido(real, {"titulo": "Real Sociedad football match.jpg"})
moto = {"titular": "Trackhouse anuncia el fichaje de Manu González"}
assert disciplina_noticia(moto) == "motociclismo"
assert not contexto_foto_valido(moto, {"titulo": "Manu González Comic Barcelona.jpg"})
assert not foto_relevante({"nombre": "Manu González"}, {"titulo": "Manu González Comic Barcelona.jpg"})
assert contexto_foto_valido(moto, {"titulo": "FIM CEV Repsol Estoril Manu González.jpg"})
jugador = {"nombre":"Robert Lewandowski","tipo":"PROTAGONISTA","qid":"Q151269"}
assert not foto_relevante(jugador, {"titulo":"Robert Lewandowski Bayern locker room.jpg","categoria_qid":"Q151269"})
assert not foto_relevante(jugador, {"titulo":"Bayern dressing room.jpg","categoria_qid":"Q151269"})
equipo = {"nombre":"Real Madrid football team","tipo":"EQUIPO","qid":"Q8682"}
assert not foto_relevante(equipo, {"titulo":"Juventus goalkeeper.jpg","categoria_qid":"Q8682"})
assert foto_relevante(jugador, {"titulo":"Robert Lewandowski football match.jpg"})
from plza_approval import grafica
assert grafica({"titular":"Una nueva jornada de fútbol","fuente":"Prueba"},True).size == (1080,1350)
from plza_approval import tipo_noticia, clave_evento
assert disciplina_noticia({"titular":"La Euroliga pendiente del Real Madrid"}) == "baloncesto"
assert tipo_noticia({"titular":"El Madrid estudia un fichaje"}) == "FICHAJE"
assert tipo_noticia({"titular":"Estrella Roja - Baskonia, en directo"}) == "DIRECTO"
assert clave_evento({"titular":"Estrella Roja - Baskonia, en directo"}) == clave_evento({"titular":"Estrella Roja-Baskonia, en vivo"})
assert tipo_noticia({"titular":"¿Está dejando de ser intocable Nike?"}) == "MARCA"
padel = {"titular":"El método de M3, la academia que fabrica campeones","categorias":["Pádel"],"resumen":"LeBron James como ejemplo"}
assert disciplina_noticia(padel) == "padel"
assert not contexto_foto_valido(padel, {"titulo":"LeBron James NBA.jpg"})
with patch("plza_media_intelligence.resolver_nombre", return_value=None):
    assert not detectar_entidades(padel)
print("[REGRESSION] 21 comprobaciones superadas")
