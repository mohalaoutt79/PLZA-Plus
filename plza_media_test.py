from pathlib import Path
from PIL import Image, ImageDraw
from plza_images import resolver_fotografia
from plza_renderer import seleccionar_motor_plza, renderizar_inteligente_plza

BASE = Path(__file__).resolve().parent
SALIDA = BASE / 'cloud_preview' / 'media_test'
SALIDA.mkdir(parents=True, exist_ok=True)

print('PLZA+ MEDIA TEST V2.0')
url = 'https://raw.githubusercontent.com/mohalaoutt79/PLZA-Plus/main/fotografia_prueba.jpg'
assert resolver_fotografia({'imagen': url, 'imagen_autorizada': False}) is None
foto = resolver_fotografia({'imagen': url, 'imagen_autorizada': True})
assert foto, 'No se pudo descargar la imagen de prueba propia'

escudos = []
for letra, color in [('A', '#3676DB'), ('R', '#E34848')]:
    ruta = SALIDA / f'escudo_{letra}.png'
    im = Image.new('RGBA', (400, 400))
    d = ImageDraw.Draw(im)
    d.polygon([(40,30),(360,30),(340,260),(200,380),(60,260)], fill=color, outline='white', width=8)
    d.ellipse((140,100,260,220), fill='white')
    im.save(ruta)
    escudos.append(str(ruta))

base = dict(color='#D5FF40', competicion='PARTIDO FICTICIO', deporte='FUTBOL', etiqueta='PRUEBA INTERNA', fuente='PLZA+ / DATOS FICTICIOS', fotografia=foto, imagen_autorizada=True, titular='Atletico Placita gana 3-0', resumen='Simulacion grafica. No corresponde a un encuentro real.')
pruebas = [
    ('generar_editorial', dict(base, pagina='01 / 03')),
    ('generar_resultado', dict(base, local='Atletico Placita', visitante='Deportivo Recreo', goles_local=3, goles_visitante=0, escudo_local=escudos[0], escudo_visitante=escudos[1], titular_1='ATLETICO PLACITA', titular_2='VICTORIA DE PRUEBA', pagina='02 / 03')),
    ('generar_estadisticas', dict(base, color_a='#3676DB', color_b='#E34848', fotografia_a=foto, fotografia_b=foto, jugador_a='Atletico Placita', jugador_b='Deportivo Recreo', titular='ESTADISTICAS DE PRUEBA', periodo='PARTIDO FICTICIO', pagina='03 / 03', estadisticas=[{'nombre':'Posesion (%)','a':65,'b':35},{'nombre':'Tiros','a':14,'b':7},{'nombre':'Tiros a puerta','a':8,'b':2},{'nombre':'Corners','a':6,'b':3}]))
]
for i, (motor, datos) in enumerate(pruebas, 1):
    elegido, _ = seleccionar_motor_plza(datos, motor)
    assert elegido == motor, f'Se esperaba {motor}, se obtuvo {elegido}'
    tarjeta = renderizar_inteligente_plza(datos, motor)
    assert tarjeta.size == (1080, 1350)
    destino = SALIDA / f'slide_{i:02d}.jpg'
    tarjeta.convert('RGB').save(destino, quality=92)
    with Image.open(destino) as im:
        im.verify()
    print('OK:', motor, destino)
for ruta in escudos:
    Path(ruta).unlink()
print('PLZA+ MEDIA TEST V2.0 SUPERADO - SIN ENVIO A DISCORD')

# Prueba determinista de la nueva integracion editorial.
from unittest.mock import patch
from plza_renderer import componer_editorial
local = SALIDA / 'beta_fixture.png'
Image.new('RGB', (1000, 800), '#38576B').save(local)
creditos = dict(autor='PLZA+ (recurso sintetico)', licencia='Prueba interna', enlace_licencia='https://example.invalid/licencia', origen='https://example.invalid/fixture')
datos_beta = dict(base, fotografia=str(local), pagina=None, creditos_imagen=creditos)
with patch('plza_renderer.componer_editorial', wraps=componer_editorial) as compositor:
    tarjeta = renderizar_inteligente_plza(datos_beta, 'generar_editorial')
    assert compositor.call_count == 1
    assert compositor.call_args.kwargs['revision'] is False
    assert tarjeta.size == (1080,1350)
    tarjeta.convert('RGB').save(SALIDA / 'beta_editorial.jpg', quality=94)
print('[BETA TEST] Integracion editorial autorizada superada')

# Prueba controlada de Wikimedia. No habilita publicaciones reales.
from plza_wikidata import obtener_archivos, validar_archivo
from urllib.parse import urlsplit
from PIL import ImageFont
import json
import html
import re

print('PLZA+ WIKIMEDIA EDITORIAL TEST v1.6')
archivo = 'Alonso 2016.jpg'
if archivo not in obtener_archivos('Q10514'):
    raise RuntimeError('No se pudo confirmar la fotografia P18 de Fernando Alonso')
recurso = validar_archivo(archivo)
if not recurso or recurso['licencia'] != 'CC BY 2.0':
    raise RuntimeError('No se pudo confirmar la licencia esperada')
url = recurso['imagen']
partes = urlsplit(url)
if partes.scheme != 'https' or partes.hostname not in {'upload.wikimedia.org', 'thumb.wikimedia.org'} or partes.username or partes.password:
    raise RuntimeError('Origen de imagen no permitido')
if recurso['enlace_licencia'].rstrip('/') not in {'https://creativecommons.org/licenses/by/2.0', 'http://creativecommons.org/licenses/by/2.0'}:
    raise RuntimeError('Enlace de licencia inesperado')
autor = ' '.join(html.unescape(re.sub(r'<[^>]+>', '', recurso['autor'])).split())
if not autor:
    raise RuntimeError('Autor no disponible')
# Permiso limitado a esta prueba privada de una imagen con licencia verificada.
foto = resolver_fotografia({'imagen': url, 'imagen_autorizada': True})
if not foto:
    print('::warning::Wikimedia: descarga no disponible; prueba externa NO VALIDADA')
else:
    datos = dict(color='#D5FF40', competicion='FORMULA 1', deporte='MOTOR', etiqueta='PRUEBA INTERNA', fuente='Wikimedia Commons', fotografia=foto, imagen_autorizada=True, titular='Fernando Alonso', resumen='Prueba de integracion multimedia. Fotografia de archivo de 2016; no representa una noticia actual.', pagina='01 / 01')
    elegido, _ = seleccionar_motor_plza(datos, 'generar_editorial')
    assert elegido == 'generar_editorial', elegido
    tarjeta = renderizar_inteligente_plza(datos, 'generar_editorial').convert('RGB')
    assert tarjeta.size == (1080, 1350)
    d = ImageDraw.Draw(tarjeta)
    d.rounded_rectangle((60, 1170, 1020, 1255), radius=8, fill='#101116')
    f = ImageFont.truetype('BarlowCondensed-ExtraBold.ttf', 29)
    d.text((80, 1175), 'FOTO DE ARCHIVO | 2016', font=f, fill='#D5FF40')
    credito = f'{autor} | CC BY 2.0 | Wikimedia Commons'
    for tam in range(26, 11, -1):
        f = ImageFont.truetype('BarlowCondensed-Medium.ttf', tam)
        if d.textlength(credito, font=f) <= 920:
            break
    assert d.textlength(credito, font=f) <= 920, 'Credito demasiado largo'
    d.text((80, 1210), credito, font=f, fill='white')
    destino = SALIDA / 'alonso_wikimedia.jpg'
    tarjeta.save(destino, quality=94)
    with Image.open(destino) as im:
        im.verify()
    (SALIDA / 'alonso_creditos.json').write_text(json.dumps({**recurso, 'autor_visible': autor, 'wikidata_id': 'Q10514', 'modificaciones': 'Redimensionado, degradado y composicion editorial', 'uso': 'Prueba interna; pendiente de revision visual'}, ensure_ascii=False, indent=2), encoding='utf-8')
    print('WIKIMEDIA EDITORIAL TEST SUPERADO:', destino)

# Pruebas adicionales de encuadre con recursos sinteticos.
from plza_framing import encuadrar
for nombre, dimensiones in [('vertical',(600,1000)),('horizontal',(1200,600)),('cuadrada',(800,800)),('transparente',(600,900))]:
    im = Image.new('RGBA', dimensiones, (0,0,0,0) if nombre == 'transparente' else '#38576B')
    d = ImageDraw.Draw(im)
    w,h = dimensiones
    d.ellipse((w//4,h//8,3*w//4,7*h//8), fill='#D5FF40')
    tarjeta = encuadrar(im)
    assert tarjeta.size == (1080,1350)
    tarjeta.convert('RGB').save(SALIDA / f'encuadre_{nombre}.jpg', quality=92)
    print('OK ENCUADRE:', nombre)
