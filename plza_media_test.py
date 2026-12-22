
from PIL import Image, ImageDraw
from plza_images import resolver_fotografia
from pathlib import Path

print("PLZA+ MEDIA TEST")

ruta = Path("fotografia_prueba.jpg")

imagen = Image.new("RGB", (1600, 1000), "#174D32")
dibujo = ImageDraw.Draw(imagen)

dibujo.rectangle(
    (100, 100, 1500, 900),
    outline="white",
    width=8
)

dibujo.line(
    (800, 100, 800, 900),
    fill="white",
    width=8
)

dibujo.ellipse(
    (650, 350, 950, 650),
    outline="white",
    width=8
)

imagen.save(ruta)

datos = {
    "fotografia": str(ruta.resolve()),
    "imagen_autorizada": True
}

resultado = resolver_fotografia(datos)

assert resultado, "Error al procesar imagen"
assert Path(resultado).is_file()

print("Fotografia procesada correctamente")
print("Archivo:", resultado)
print("PLZA+ MEDIA TEST SUPERADO")
