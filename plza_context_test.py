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
print("[REGRESSION] 8 comprobaciones superadas")
