"""Adaptive composition, with optional face detection and conservative fallback."""
from PIL import Image, ImageOps, ImageFilter, ImageEnhance, ImageChops, ImageDraw


def rostros(foto):
    try:
        import cv2
        import numpy as np
        detector = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        gris = cv2.cvtColor(np.asarray(foto.convert('RGB')), cv2.COLOR_RGB2GRAY)
        return [tuple(map(int, r)) for r in detector.detectMultiScale(gris, 1.1, 5, minSize=(35,35))]
    except Exception:
        return []


def encuadrar(foto, size=(1080,1350), zona=(35,155,1045,800)):
    foto = ImageOps.exif_transpose(foto).convert('RGBA')
    w,h = size
    x0,y0,x1,y1 = zona
    ancho,alto = x1-x0,y1-y0
    transparente = foto.getchannel('A').getextrema()[0] < 255
    base = Image.new('RGBA', foto.size, '#101116')
    base.alpha_composite(foto)
    fondo = ImageOps.fit(base.convert('RGB'), size, method=Image.Resampling.LANCZOS)
    fondo = ImageEnhance.Brightness(fondo.filter(ImageFilter.GaussianBlur(75))).enhance(.25).convert('RGBA')
    fondo = Image.blend(fondo, Image.new('RGBA', size, '#101116'), .35)
    caras = [] if transparente else rostros(foto)
    # Cover only when all detected faces fit with generous margins and crop is modest.
    escala = max(ancho/foto.width, alto/foto.height)
    cw,ch = ancho/escala,alto/escala
    cx,cy = foto.width/2,foto.height/2
    if caras:
        cx = (min(r[0] for r in caras)+max(r[0]+r[2] for r in caras))/2
        cy = (min(r[1] for r in caras)+max(r[1]+r[3] for r in caras))/2
    left=max(0,min(foto.width-cw,cx-cw/2)); top=max(0,min(foto.height-ch,cy-ch*.4))
    seguro = bool(caras) and all(left <= x-.25*a and top <= y-.35*b and left+cw >= x+1.25*a and top+ch >= y+1.25*b for x,y,a,b in caras)
    if not transparente and seguro and cw*ch/(foto.width*foto.height)>=.78:
        principal=foto.resize((ancho,alto),Image.Resampling.LANCZOS,box=(left,top,left+cw,top+ch)); modo='cover protegido'
    else:
        principal=ImageOps.contain(foto,(ancho,alto),Image.Resampling.LANCZOS); modo='imagen completa'
    px=x0+(ancho-principal.width)//2; py=y0+(alto-principal.height)//2
    if not transparente:
        pw,ph=principal.size
        # Feather narrow edges; preserve the central photograph.
        mx=Image.new('L',(pw,1)); my=Image.new('L',(1,ph))
        bx=max(1,min(85,pw//10)); by=max(1,min(65,ph//10))
        mx.putdata([round(255*min(1,i/bx,(pw-1-i)/bx)) for i in range(pw)])
        my.putdata([round(255*min(1,i/by,(ph-1-i)/by)) for i in range(ph)])
        mask=ImageChops.multiply(mx.resize((pw,ph)),my.resize((pw,ph)))
        principal.putalpha(ImageChops.multiply(principal.getchannel('A'),mask))
    fondo.alpha_composite(principal,(px,py))
    # Darken only below the photo zone, leaving text readable.
    capa=Image.new('RGBA',size); d=ImageDraw.Draw(capa)
    for y in range(h):
        a=round(235*max(0,min(1,(y-y1)/max(1, h-y1)*2)))
        d.line((0,y,w,y),fill=(12,14,18,a))
    print('[FRAMING v1.8]',modo,'rostros:',len(caras),'original:',foto.size,'principal:',principal.size)
    return Image.alpha_composite(fondo,capa)
