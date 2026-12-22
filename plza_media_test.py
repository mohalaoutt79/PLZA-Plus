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
