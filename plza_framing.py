"""Conservative editorial framing: never crop the sharp foreground."""
from PIL import Image, ImageOps, ImageFilter, ImageEnhance


def encuadrar(foto, size=(1080, 1350), zona=(35, 155, 1045, 800)):
    foto = ImageOps.exif_transpose(foto).convert('RGBA')
    w, h = size
    base = Image.new('RGBA', foto.size, '#101116')
    base.alpha_composite(foto)
    fondo = ImageOps.fit(base.convert('RGB'), size, method=Image.Resampling.LANCZOS)
    fondo = ImageEnhance.Brightness(fondo.filter(ImageFilter.GaussianBlur(65))).enhance(.25).convert('RGBA')
    x0,y0,x1,y1 = zona
    principal = ImageOps.contain(foto, (x1-x0,y1-y0), method=Image.Resampling.LANCZOS)
    fondo.alpha_composite(principal, (x0+(x1-x0-principal.width)//2,y0+(y1-y0-principal.height)//2))
    print('[FRAMING] Imagen completa:', foto.size, '->', principal.size)
    return fondo
