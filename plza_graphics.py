from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

from IPython.display import display

def generar_resultado(noticia):

    W, H = 1080, 1350

    BLANCO = "#FFFFFF"
    GRIS = "#C4CCC7"
    COLOR = noticia["color"]

    # TIPOGRAFÍA

    def fuente(tamano, negrita=True):
        nombre = (
            "BarlowCondensed-ExtraBold.ttf"
            if negrita
            else "BarlowCondensed-Medium.ttf"
        )
        return ImageFont.truetype(nombre, tamano)

    # FOTOGRAFÍA

    foto = Image.open(noticia["fotografia"]).convert("RGB")

    tarjeta = ImageOps.fit(foto, (W, H))
    tarjeta = tarjeta.filter(ImageFilter.GaussianBlur(35))
    tarjeta = tarjeta.convert("RGBA")

    principal = ImageOps.contain(foto, (W, 850))
    principal = principal.convert("RGBA")

    x = (W - principal.width) // 2
    y = 120

    # Transición suave

    mascara = Image.new("L", principal.size, 255)
    m = ImageDraw.Draw(mascara)

    alto = principal.height
    borde = min(100, alto // 2)

    for i in range(borde):
        opacidad = int(255 * i / borde)

        m.line(
            (0, i, principal.width, i),
            fill=opacidad
        )

        m.line(
            (0, alto - 1 - i,
             principal.width, alto - 1 - i),
            fill=opacidad
        )

    principal.putalpha(mascara)
    tarjeta.alpha_composite(principal, (x, y))

    # DEGRADADO

    capa = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(capa)

    for y in range(H):
        opacidad = int(25 + 230 * (y / H)**2.5)
        d.line(
            (0, y, W, y),
            fill=(5, 12, 10, opacidad)
        )

    tarjeta = Image.alpha_composite(tarjeta, capa)
    draw = ImageDraw.Draw(tarjeta)

    # FUNCIÓN PARA LOGOTIPOS

    def colocar_logo(archivo, centro, tamano):

        imagen = Image.open(archivo).convert("RGBA")
        imagen.thumbnail((tamano, tamano))

        x = int(centro[0] - imagen.width / 2)
        y = int(centro[1] - imagen.height / 2)

        tarjeta.alpha_composite(imagen, (x, y))

    # AJUSTE AUTOMÁTICO DEL TEXTO

    def ajustar(texto, tamano, ancho):

        while tamano > 12:
            f = fuente(tamano)

            if draw.textlength(texto, font=f) <= ancho:
                return f

            tamano -= 1

        return fuente(12)

    # CABECERA

    colocar_logo("logo.png", (100, 100), 110)

    draw.text(
        (1020, 75),
        noticia["competicion"],
        font=ajustar(noticia["competicion"], 40, 750),
        fill=BLANCO,
        anchor="ra"
    )

    # ETIQUETA

    draw.rounded_rectangle(
        (350, 735, 730, 790),
        radius=25,
        fill=COLOR
    )

    draw.text(
        (540, 762),
        "FINAL DEL PARTIDO",
        font=fuente(30),
        fill="#101810",
        anchor="mm"
    )

    # ESCUDOS

    colocar_logo(
        noticia["escudo_local"],
        (205, 915),
        180
    )

    colocar_logo(
        noticia["escudo_visitante"],
        (875, 915),
        180
    )

    # MARCADOR DINÁMICO

    marcador = (
        f'{noticia["goles_local"]}'
        f'-'
        f'{noticia["goles_visitante"]}'
    )

    draw.text(
        (540, 915),
        marcador,
        font=ajustar(marcador, 190, 400),
        fill=BLANCO,
        anchor="mm"
    )

    # NOMBRES DE LOS EQUIPOS

    draw.text(
        (205, 1030),
        noticia["local"],
        font=ajustar(noticia["local"], 36, 290),
        fill=BLANCO,
        anchor="mm"
    )

    draw.text(
        (875, 1030),
        noticia["visitante"],
        font=ajustar(noticia["visitante"], 36, 290),
        fill=BLANCO,
        anchor="mm"
    )

    # SEPARADOR

    draw.rectangle(
        (60, 1080, 1020, 1085),
        fill=COLOR
    )

    # TITULAR DINÁMICO

    draw.text(
        (60, 1100),
        noticia["titular_1"],
        font=ajustar(noticia["titular_1"], 85, 960),
        fill=BLANCO
    )

    draw.text(
        (60, 1185),
        noticia["titular_2"],
        font=ajustar(noticia["titular_2"], 85, 960),
        fill=COLOR
    )

    # PIE DE PUBLICACIÓN

    draw.text(
        (60, 1300),
        "LA PLACITA | ACTUALIDAD DEPORTIVA",
        font=fuente(22, False),
        fill=GRIS
    )

    draw.text(
        (1020, 1300),
        f'Fuente: {noticia["fuente"]}',
        font=fuente(22, False),
        fill=GRIS,
        anchor="ra"
    )

    return tarjeta

from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

from IPython.display import display

import textwrap

def generar_breaking(noticia):

    W, H = 1080, 1350

    COLOR = noticia["color"]
    BLANCO = "#FFFFFF"
    GRIS = "#C4CCC7"

    def fuente(tamano, negrita=True):
        nombre = (
            "BarlowCondensed-ExtraBold.ttf"
            if negrita
            else "BarlowCondensed-Medium.ttf"
        )
        return ImageFont.truetype(nombre, tamano)

    # FONDO

    foto = Image.open(noticia["fotografia"]).convert("RGB")

    tarjeta = ImageOps.fit(foto, (W, H))
    tarjeta = tarjeta.filter(ImageFilter.GaussianBlur(40))
    tarjeta = tarjeta.convert("RGBA")

    # FOTOGRAFÍA PRINCIPAL

    principal = ImageOps.contain(foto, (W, 850))
    principal = principal.convert("RGBA")

    mascara = Image.new("L", principal.size, 255)
    m = ImageDraw.Draw(mascara)

    borde = min(120, principal.height // 2)

    for i in range(borde):
        opacidad = int(255 * i / borde)

        m.line(
            (0, i, principal.width, i),
            fill=opacidad
        )

        m.line(
            (0, principal.height - 1 - i,
             principal.width, principal.height - 1 - i),
            fill=opacidad
        )

    principal.putalpha(mascara)

    tarjeta.alpha_composite(
        principal,
        ((W - principal.width) // 2, 130)
    )

    # DEGRADADO OSCURO

    capa = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(capa)

    for y in range(H):
        opacidad = int(35 + 220 * (y / H)**2)
        d.line(
            (0, y, W, y),
            fill=(12, 8, 10, opacidad)
        )

    tarjeta = Image.alpha_composite(tarjeta, capa)

    draw = ImageDraw.Draw(tarjeta)

    # AJUSTE AUTOMÁTICO

    def ajustar(texto, tamano, ancho):

        while tamano > 12:
            f = fuente(tamano)

            if draw.textlength(texto, font=f) <= ancho:
                return f

            tamano -= 1

        return fuente(12)

    # LOGOTIPO

    logo = Image.open("logo.png").convert("RGBA")
    logo.thumbnail((110, 110))
    tarjeta.alpha_composite(logo, (50, 40))

    # CABECERA

    draw.text(
        (1020, 60),
        noticia["deporte"],
        font=fuente(40),
        fill=BLANCO,
        anchor="ra"
    )

    draw.text(
        (1020, 110),
        noticia["competicion"],
        font=fuente(25, False),
        fill=GRIS,
        anchor="ra"
    )

    # ETIQUETA

    etiqueta = noticia["etiqueta"]
    f = ajustar(etiqueta, 35, 900)

    ancho = int(draw.textlength(etiqueta, font=f)) + 60

    draw.rectangle(
        (60, 760, 60 + ancho, 820),
        fill=COLOR
    )

    draw.text(
        (90, 790),
        etiqueta,
        font=f,
        fill=BLANCO,
        anchor="lm"
    )

    # TITULAR

    draw.text(
        (60, 845),
        noticia["titular_1"],
        font=ajustar(noticia["titular_1"], 120, 960),
        fill=BLANCO
    )

    draw.text(
        (60, 965),
        noticia["titular_2"],
        font=ajustar(noticia["titular_2"], 120, 960),
        fill=COLOR
    )

    # RESUMEN

    f_resumen = fuente(32, False)
    lineas = []
    linea = ""

    for palabra in noticia["resumen"].split():
        prueba = (linea + " " + palabra).strip()

        if draw.textlength(prueba, font=f_resumen) <= 960:
            linea = prueba
        else:
            if linea:
                lineas.append(linea)
            linea = palabra

    if linea:
        lineas.append(linea)

    if len(lineas) > 3:
        lineas = lineas[:3]

        while draw.textlength(
            lineas[-1] + "…", font=f_resumen
        ) > 960:
            lineas[-1] = lineas[-1][:-1]

        lineas[-1] += "…"

    draw.multiline_text(
        (60, 1110),
        "\n".join(lineas),
        font=f_resumen,
        fill=GRIS,
        spacing=5
    )

    # PIE DE PUBLICACIÓN

    draw.rectangle(
        (60, 1270, 1020, 1274),
        fill=COLOR
    )

    draw.text(
        (60, 1300),
        "LA PLACITA | ACTUALIDAD DEPORTIVA",
        font=fuente(22, False),
        fill=GRIS
    )

    draw.text(
        (1020, 1300),
        f'Fuente: {noticia["fuente"]}',
        font=fuente(22, False),
        fill=GRIS,
        anchor="ra"
    )

    return tarjeta

from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageColor

from IPython.display import display

def generar_transferencia(noticia):

    W, H = 1080, 1350

    BLANCO = "#FFFFFF"
    GRIS = "#C4CCC7"
    ESTADO = noticia["color_estado"]

    # TIPOGRAFÍA

    def fuente(tamano, negrita=True):
        nombre = (
            "BarlowCondensed-ExtraBold.ttf"
            if negrita
            else "BarlowCondensed-Medium.ttf"
        )
        return ImageFont.truetype(nombre, tamano)

    # FONDO BICOLOR DINÁMICO

    origen = ImageColor.getrgb(noticia["color_origen"])
    destino = ImageColor.getrgb(noticia["color_destino"])

    tarjeta = Image.new("RGBA", (W, H))
    draw = ImageDraw.Draw(tarjeta)

    for x in range(W):

        t = x / (W - 1)

        color = tuple(
            int(origen[i] * (1-t) + destino[i] * t)
            for i in range(3)
        )

        draw.line(
            (x, 0, x, H),
            fill=(*color, 255)
        )

    # ELEMENTOS DECORATIVOS

    decoracion = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(decoracion)

    for x in range(-600, 1500, 240):
        d.polygon(
            [
                (x, 0),
                (x + 80, 0),
                (x - 400, H),
                (x - 480, H)
            ],
            fill=(255, 255, 255, 15)
        )

    tarjeta = Image.alpha_composite(
        tarjeta, decoracion
    )

    # FOTOGRAFÍA PRINCIPAL

    foto = Image.open(
        noticia["fotografia"]
    ).convert("RGBA")

    principal = ImageOps.contain(foto, (W, 850))

    mascara = Image.new("L", principal.size, 255)
    m = ImageDraw.Draw(mascara)

    borde = min(150, principal.height // 2)

    for i in range(borde):

        opacidad = int(255 * i / borde)

        m.line(
            (0, i, principal.width, i),
            fill=opacidad
        )

        m.line(
            (0, principal.height - 1 - i,
             principal.width, principal.height - 1 - i),
            fill=opacidad
        )

    principal.putalpha(mascara)

    tarjeta.alpha_composite(
        principal,
        ((W - principal.width) // 2, 140)
    )

    # DEGRADADO OSCURO

    capa = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(capa)

    for y in range(H):

        opacidad = int(25 + 230 * (y / H)**2.5)

        d.line(
            (0, y, W, y),
            fill=(8, 10, 15, opacidad)
        )

    tarjeta = Image.alpha_composite(tarjeta, capa)

    draw = ImageDraw.Draw(tarjeta)

    # AJUSTE AUTOMÁTICO DEL TEXTO

    def ajustar(texto, tamano, ancho):

        while tamano > 12:

            f = fuente(tamano)

            if draw.textlength(texto, font=f) <= ancho:
                return f

            tamano -= 1

        return fuente(12)

    # FUNCIÓN PARA LOGOTIPOS

    def colocar_logo(archivo, centro, tamano):

        imagen = Image.open(archivo).convert("RGBA")
        imagen.thumbnail((tamano, tamano))

        x = int(centro[0] - imagen.width / 2)
        y = int(centro[1] - imagen.height / 2)

        tarjeta.alpha_composite(imagen, (x, y))

    # CABECERA

    colocar_logo("logo.png", (100, 100), 110)

    draw.text(
        (1020, 75),
        noticia["competicion"],
        font=ajustar(noticia["competicion"], 38, 800),
        fill=BLANCO,
        anchor="ra"
    )

    # ESCUDOS

    colocar_logo(
        noticia["escudo_origen"],
        (205, 810),
        180
    )

    colocar_logo(
        noticia["escudo_destino"],
        (875, 810),
        180
    )

    # FLECHA DE TRASPASO

    draw.line(
        (400, 810, 680, 810),
        fill=BLANCO,
        width=12
    )

    draw.polygon(
        [
            (680, 810),
            (635, 775),
            (635, 845)
        ],
        fill=BLANCO
    )

    # NOMBRES DE LOS CLUBES

    draw.text(
        (205, 925),
        noticia["club_origen"],
        font=ajustar(noticia["club_origen"], 36, 290),
        fill=BLANCO,
        anchor="mm"
    )

    draw.text(
        (875, 925),
        noticia["club_destino"],
        font=ajustar(noticia["club_destino"], 36, 290),
        fill=BLANCO,
        anchor="mm"
    )

    # ESTADO DEL FICHAJE

    estado = noticia["estado"]
    f = ajustar(estado, 38, 850)

    ancho = int(draw.textlength(estado, font=f)) + 80

    draw.rounded_rectangle(
        (
            540 - ancho // 2,
            975,
            540 + ancho // 2,
            1035
        ),
        radius=15,
        fill=ESTADO
    )

    draw.text(
        (540, 1005),
        estado,
        font=f,
        fill="#101010",
        anchor="mm"
    )

    # NOMBRE DEL JUGADOR

    draw.text(
        (540, 1100),
        noticia["jugador"],
        font=ajustar(noticia["jugador"], 110, 960),
        fill=BLANCO,
        anchor="mm"
    )

    # DETALLES DE LA OPERACIÓN

    draw.text(
        (540, 1190),
        noticia["detalle"],
        font=ajustar(noticia["detalle"], 45, 960),
        fill=ESTADO,
        anchor="mm"
    )

    # PIE DE PUBLICACIÓN

    draw.rectangle(
        (60, 1270, 1020, 1274),
        fill=ESTADO
    )

    draw.text(
        (60, 1300),
        "LA PLACITA | ACTUALIDAD DEPORTIVA",
        font=fuente(22, False),
        fill=GRIS
    )

    draw.text(
        (1020, 1300),
        f'Fuente: {noticia["fuente"]}',
        font=fuente(22, False),
        fill=GRIS,
        anchor="ra"
    )

    return tarjeta

from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageColor

from IPython.display import display

def generar_estadisticas(noticia):

    W, H = 1080, 1350

    BLANCO = "#FFFFFF"
    GRIS = "#C4CCC7"
    COLOR_A = noticia["color_a"]
    COLOR_B = noticia["color_b"]

    # TIPOGRAFÍA

    def fuente(tamano, negrita=True):
        nombre = (
            "BarlowCondensed-ExtraBold.ttf"
            if negrita
            else "BarlowCondensed-Medium.ttf"
        )
        return ImageFont.truetype(nombre, tamano)

    # FONDO BICOLOR

    a = ImageColor.getrgb(COLOR_A)
    b = ImageColor.getrgb(COLOR_B)

    tarjeta = Image.new("RGBA", (W, H))
    draw = ImageDraw.Draw(tarjeta)

    for x in range(W):

        t = x / (W - 1)

        color = tuple(
            int((a[i] * (1-t) + b[i] * t) * 0.23)
            for i in range(3)
        )

        draw.line((x, 0, x, H), fill=(*color, 255))

    # FOTOGRAFÍAS

    def colocar_foto(archivo, x):

        foto = Image.open(archivo).convert("RGBA")
        foto = ImageOps.contain(foto, (520, 460))

        mascara = Image.new("L", foto.size, 255)
        m = ImageDraw.Draw(mascara)

        borde = min(100, foto.height // 2)

        for i in range(borde):

            opacidad = int(255 * i / borde)

            m.line(
                (0, foto.height - 1 - i,
                 foto.width, foto.height - 1 - i),
                fill=opacidad
            )

        foto.putalpha(mascara)

        tarjeta.alpha_composite(
            foto,
            (x + (520 - foto.width) // 2, 230)
        )

    colocar_foto(noticia["fotografia_a"], 10)
    colocar_foto(noticia["fotografia_b"], 550)

    draw = ImageDraw.Draw(tarjeta)

    # AJUSTE AUTOMÁTICO

    def ajustar(texto, tamano, ancho):

        while tamano > 12:

            f = fuente(tamano)

            if draw.textlength(texto, font=f) <= ancho:
                return f

            tamano -= 1

        return fuente(12)

    # CABECERA

    logo = Image.open("logo.png").convert("RGBA")
    logo.thumbnail((110, 110))
    tarjeta.alpha_composite(logo, (50, 40))

    draw.text(
        (1020, 65),
        noticia["competicion"],
        font=ajustar(noticia["competicion"], 38, 800),
        fill=BLANCO,
        anchor="ra"
    )

    draw.text(
        (540, 170),
        noticia["titular"],
        font=ajustar(noticia["titular"], 85, 960),
        fill=BLANCO,
        anchor="mm"
    )

    # JUGADORES

    draw.text(
        (270, 690),
        noticia["jugador_a"],
        font=ajustar(noticia["jugador_a"], 48, 450),
        fill=COLOR_A,
        anchor="mm"
    )

    draw.text(
        (810, 690),
        noticia["jugador_b"],
        font=ajustar(noticia["jugador_b"], 48, 450),
        fill=COLOR_B,
        anchor="mm"
    )

    draw.text(
        (540, 450),
        "VS",
        font=fuente(70),
        fill=BLANCO,
        anchor="mm",
        stroke_width=3,
        stroke_fill="#101010"
    )

    # PERIODO ESTADÍSTICO

    draw.text(
        (540, 750),
        noticia["periodo"],
        font=fuente(28, False),
        fill=GRIS,
        anchor="mm"
    )

    # BARRAS COMPARATIVAS

    estadisticas = noticia["estadisticas"][:5]

    if estadisticas:
        espacio = 460 // len(estadisticas)
    else:
        espacio = 460

    for i, dato in enumerate(estadisticas):

        y = 800 + i * espacio

        valor_a = dato["a"]
        valor_b = dato["b"]

        maximo = max(valor_a, valor_b, 1)

        ancho_a = int(400 * valor_a / maximo)
        ancho_b = int(400 * valor_b / maximo)

        # Nombre de la estadística

        draw.text(
            (540, y),
            dato["nombre"],
            font=ajustar(dato["nombre"], 30, 550),
            fill=GRIS,
            anchor="mm"
        )

        # Valores

        draw.text(
            (60, y),
            str(valor_a),
            font=fuente(46),
            fill=BLANCO,
            anchor="lm"
        )

        draw.text(
            (1020, y),
            str(valor_b),
            font=fuente(46),
            fill=BLANCO,
            anchor="rm"
        )

        # Fondo de las barras

        draw.rounded_rectangle(
            (120, y+28, 520, y+43),
            radius=7,
            fill="#343840"
        )

        draw.rounded_rectangle(
            (560, y+28, 960, y+43),
            radius=7,
            fill="#343840"
        )

        # Barras dinámicas

        if ancho_a > 0:
            draw.rounded_rectangle(
                (520-ancho_a, y+28, 520, y+43),
                radius=7,
                fill=COLOR_A
            )

        if ancho_b > 0:
            draw.rounded_rectangle(
                (560, y+28, 560+ancho_b, y+43),
                radius=7,
                fill=COLOR_B
            )

    # PIE DE PUBLICACIÓN

    draw.rectangle(
        (60, 1270, 1020, 1274),
        fill="#FFFFFF"
    )

    draw.text(
        (60, 1300),
        "LA PLACITA | ACTUALIDAD DEPORTIVA",
        font=fuente(22, False),
        fill=GRIS
    )

    draw.text(
        (1020, 1300),
        f'Fuente: {noticia["fuente"]}',
        font=fuente(22, False),
        fill=GRIS,
        anchor="ra"
    )

    # INDICADOR MULTISLIDE OPCIONAL

    if "pagina" in noticia:

        draw.text(
            (1020, 110),
            noticia["pagina"],
            font=fuente(26),
            fill=GRIS,
            anchor="ra"
        )

    return tarjeta

from PIL import Image, ImageDraw, ImageFont, ImageColor

from IPython.display import display

import os

def generar_clasificacion(noticia):

    W, H = 1080, 1350

    BLANCO = "#FFFFFF"
    GRIS = "#A5AAB5"
    COLOR = noticia["color"]

    # TIPOGRAFÍA

    def fuente(tamano, negrita=True):
        nombre = (
            "BarlowCondensed-ExtraBold.ttf"
            if negrita
            else "BarlowCondensed-Medium.ttf"
        )
        return ImageFont.truetype(nombre, tamano)

    # FONDO

    tarjeta = Image.new("RGBA", (W, H), "#10131E")
    draw = ImageDraw.Draw(tarjeta)

    rgb = ImageColor.getrgb(COLOR)

    for y in range(H):

        intensidad = 0.12 * (1 - y / H)

        fondo = tuple(
            int(base * (1-intensidad) + c * intensidad)
            for base, c in zip((16, 19, 30), rgb)
        )

        draw.line(
            (0, y, W, y),
            fill=(*fondo, 255)
        )

    # AJUSTE AUTOMÁTICO

    def ajustar(texto, tamano, ancho):

        texto = str(texto)

        while tamano > 12:

            f = fuente(tamano)

            if draw.textlength(texto, font=f) <= ancho:
                return f

            tamano -= 1

        return fuente(12)

    # LOGOTIPOS

    def colocar_logo(archivo, centro, tamano):

        if not archivo or not os.path.exists(archivo):
            return

        imagen = Image.open(archivo).convert("RGBA")
        imagen.thumbnail((tamano, tamano))

        x = int(centro[0] - imagen.width / 2)
        y = int(centro[1] - imagen.height / 2)

        tarjeta.alpha_composite(imagen, (x, y))

    # CABECERA

    colocar_logo("logo.png", (100, 100), 110)

    draw.text(
        (1020, 65),
        noticia["competicion"],
        font=ajustar(noticia["competicion"], 38, 800),
        fill=BLANCO,
        anchor="ra"
    )

    if "pagina" in noticia:

        draw.text(
            (1020, 110),
            noticia["pagina"],
            font=fuente(26),
            fill=GRIS,
            anchor="ra"
        )

    # TITULAR

    draw.text(
        (60, 175),
        noticia["titular_1"],
        font=ajustar(noticia["titular_1"], 90, 960),
        fill=BLANCO
    )

    draw.text(
        (60, 260),
        noticia["titular_2"],
        font=ajustar(noticia["titular_2"], 90, 960),
        fill=COLOR
    )

    periodo = (
        f'JORNADA {noticia["jornada"]} | '
        f'TEMPORADA {noticia["temporada"]}'
    )

    draw.text(
        (60, 365),
        periodo,
        font=ajustar(periodo, 28, 960),
        fill=GRIS
    )

    # CONFIGURACIÓN DE COLUMNAS

    columnas = noticia["columnas"]

    if not 1 <= len(columnas) <= 4:
        raise ValueError("Se admiten entre 1 y 4 columnas")

    ancho_columnas = 460
    ancho_columna = ancho_columnas / len(columnas)

    posiciones_x = [
        int(560 + ancho_columna * (i + 0.5))
        for i in range(len(columnas))
    ]

    # CABECERA DE LA TABLA

    draw.rounded_rectangle(
        (60, 425, 1020, 480),
        radius=10,
        fill="#292E3A"
    )

    draw.text(
        (100, 452),
        "#",
        font=fuente(28),
        fill=GRIS,
        anchor="mm"
    )

    draw.text(
        (220, 452),
        "EQUIPO",
        font=fuente(28),
        fill=GRIS,
        anchor="lm"
    )

    for columna, x in zip(columnas, posiciones_x):

        draw.text(
            (x, 452),
            columna,
            font=ajustar(
                columna, 28, ancho_columna - 12
            ),
            fill=GRIS,
            anchor="mm"
        )

    # FILAS DE LA CLASIFICACIÓN

    equipos = noticia["equipos"][:10]

    altura_fila = min(
        82,
        680 // max(len(equipos), 1)
    )

    for i, equipo in enumerate(equipos):

        y = 495 + i * altura_fila
        centro_y = y + altura_fila // 2

        fondo = (
            "#303A32"
            if equipo["destacado"]
            else "#1B202C" if i % 2 == 0
            else "#151A25"
        )

        draw.rounded_rectangle(
            (60, y, 1020, y + altura_fila - 5),
            radius=8,
            fill=fondo
        )

        # Indicador de zona

        draw.rounded_rectangle(
            (60, y, 67, y + altura_fila - 5),
            radius=3,
            fill=equipo["zona"]
        )

        # Posición

        draw.text(
            (100, centro_y),
            str(equipo["posicion"]),
            font=fuente(35),
            fill=BLANCO,
            anchor="mm"
        )

        # Movimiento de posición

        movimiento = equipo["movimiento"]

        if movimiento > 0:

            draw.polygon(
                [
                    (145, centro_y-9),
                    (136, centro_y+7),
                    (154, centro_y+7)
                ],
                fill="#4ADE80"
            )

        elif movimiento < 0:

            draw.polygon(
                [
                    (145, centro_y+9),
                    (136, centro_y-7),
                    (154, centro_y-7)
                ],
                fill="#FF5353"
            )

        else:

            draw.line(
                (138, centro_y, 152, centro_y),
                fill=GRIS,
                width=3
            )

        # Escudo

        colocar_logo(
            equipo["escudo"],
            (190, centro_y),
            48
        )

        # Nombre

        draw.text(
            (230, centro_y),
            equipo["nombre"],
            font=ajustar(equipo["nombre"], 36, 310),
            fill=COLOR if equipo["destacado"] else BLANCO,
            anchor="lm"
        )

        # Valores estadísticos

        for j, (valor, x) in enumerate(
            zip(equipo["valores"], posiciones_x)
        ):

            ultimo = j == len(columnas) - 1

            draw.text(
                (x, centro_y),
                str(valor),
                font=ajustar(
                    str(valor), 38, ancho_columna - 12
                ),
                fill=COLOR if ultimo else BLANCO,
                anchor="mm"
            )

    # LEYENDA

    x = 60
    y = 1210

    for color_zona, nombre in noticia["leyenda"]:

        f = fuente(24, False)
        ancho = int(draw.textlength(nombre, font=f)) + 55

        if x + ancho > 1020:
            break

        draw.ellipse(
            (x, y, x+15, y+15),
            fill=color_zona
        )

        draw.text(
            (x+25, y+7),
            nombre,
            font=f,
            fill=GRIS,
            anchor="lm"
        )

        x += ancho

    # PIE DE PUBLICACIÓN

    draw.rectangle(
        (60, 1270, 1020, 1274),
        fill=COLOR
    )

    draw.text(
        (60, 1300),
        "LA PLACITA | ACTUALIDAD DEPORTIVA",
        font=fuente(22, False),
        fill=GRIS
    )

    draw.text(
        (1020, 1300),
        f'Fuente: {noticia["fuente"]}',
        font=fuente(22, False),
        fill=GRIS,
        anchor="ra"
    )

    return tarjeta

from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageColor

from IPython.display import display

def generar_motor(noticia):

    W, H = 1080, 1350

    COLOR = noticia["color"]
    BLANCO = "#FFFFFF"
    GRIS = "#B8BBC5"

    # TIPOGRAFÍA

    def fuente(tamano, negrita=True):
        nombre = (
            "BarlowCondensed-ExtraBold.ttf"
            if negrita
            else "BarlowCondensed-Medium.ttf"
        )
        return ImageFont.truetype(nombre, tamano)

    # FONDO

    tarjeta = Image.new("RGBA", (W, H), "#101116")
    draw = ImageDraw.Draw(tarjeta)

    rgb = ImageColor.getrgb(COLOR)

    for y in range(H):

        intensidad = 0.30 * (1 - y / H)

        fondo = tuple(
            int(base * (1-intensidad) + c * intensidad)
            for base, c in zip((16, 17, 22), rgb)
        )

        draw.line(
            (0, y, W, y),
            fill=(*fondo, 255)
        )

    # DIAGONALES DEPORTIVAS

    decoracion = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(decoracion)

    d.polygon(
        [(750, 0), (1080, 0), (1080, 650)],
        fill=(*rgb, 70)
    )

    d.polygon(
        [(0, 800), (0, 1250), (280, 1250)],
        fill=(*rgb, 35)
    )

    # BANDERA A CUADROS

    for fila in range(6):
        for columna in range(6):

            if (fila + columna) % 2 == 0:

                x = 840 + columna * 40
                y = fila * 40

                d.rectangle(
                    (x, y, x+40, y+40),
                    fill=(255, 255, 255, 18)
                )

    tarjeta = Image.alpha_composite(
        tarjeta, decoracion
    )

    # FOTOGRAFÍA DEL MONOPLAZA

    foto = Image.open(
        noticia["fotografia"]
    ).convert("RGBA")

    principal = ImageOps.contain(foto, (W, 650))

    mascara = Image.new("L", principal.size, 255)
    m = ImageDraw.Draw(mascara)

    borde = min(100, principal.height // 2)

    for i in range(borde):

        opacidad = int(255 * i / borde)

        m.line(
            (0, i, principal.width, i),
            fill=opacidad
        )

        m.line(
            (0, principal.height-1-i,
             principal.width, principal.height-1-i),
            fill=opacidad
        )

    principal.putalpha(mascara)

    tarjeta.alpha_composite(
        principal,
        ((W-principal.width)//2, 240)
    )

    draw = ImageDraw.Draw(tarjeta)

    # AJUSTE AUTOMÁTICO

    def ajustar(texto, tamano, ancho):

        texto = str(texto)

        while tamano > 12:

            f = fuente(tamano)

            if draw.textlength(texto, font=f) <= ancho:
                return f

            tamano -= 1

        return fuente(12)

    # LOGOTIPO

    logo = Image.open("logo.png").convert("RGBA")
    logo.thumbnail((110, 110))
    tarjeta.alpha_composite(logo, (50, 40))

    # CABECERA

    draw.text(
        (1020, 60),
        noticia["competicion"],
        font=ajustar(noticia["competicion"], 42, 800),
        fill=BLANCO,
        anchor="ra"
    )

    draw.text(
        (1020, 110),
        noticia["sesion"],
        font=ajustar(noticia["sesion"], 28, 800),
        fill=GRIS,
        anchor="ra"
    )

    # GRAN PREMIO

    draw.polygon(
        [(60, 170), (1020, 170),
         (990, 230), (60, 230)],
        fill=COLOR
    )

    draw.text(
        (540, 200),
        noticia["evento"],
        font=ajustar(noticia["evento"], 38, 900),
        fill=BLANCO,
        anchor="mm"
    )

    # DORSAL

    draw.text(
        (1020, 690),
        noticia["dorsal"],
        font=ajustar(noticia["dorsal"], 130, 200),
        fill=GRIS,
        anchor="rm"
    )

    # GANADOR

    draw.text(
        (60, 850),
        noticia["posicion"],
        font=fuente(190),
        fill=COLOR,
        anchor="lm"
    )

    draw.text(
        (320, 810),
        noticia["ganador"],
        font=ajustar(noticia["ganador"], 90, 700),
        fill=BLANCO,
        anchor="lm"
    )

    draw.text(
        (320, 900),
        noticia["equipo"],
        font=ajustar(noticia["equipo"], 42, 700),
        fill=GRIS,
        anchor="lm"
    )

    draw.rectangle(
        (60, 960, 1020, 965),
        fill=COLOR
    )

    # RESTO DEL PODIO

    for i, piloto in enumerate(noticia["podio"][:2]):

        y = 990 + i * 105

        draw.rounded_rectangle(
            (60, y, 1020, y+90),
            radius=10,
            fill="#232630"
        )

        draw.rectangle(
            (60, y, 68, y+90),
            fill=piloto["color"]
        )

        draw.text(
            (90, y+45),
            piloto["posicion"],
            font=fuente(45),
            fill=GRIS,
            anchor="lm"
        )

        draw.text(
            (200, y+30),
            piloto["piloto"],
            font=ajustar(piloto["piloto"], 42, 560),
            fill=BLANCO,
            anchor="lm"
        )

        draw.text(
            (200, y+65),
            piloto["equipo"],
            font=ajustar(piloto["equipo"], 25, 560),
            fill=GRIS,
            anchor="lm"
        )

        draw.text(
            (990, y+45),
            piloto["diferencia"],
            font=ajustar(piloto["diferencia"], 35, 210),
            fill=BLANCO,
            anchor="rm"
        )

    # PIE DE PUBLICACIÓN

    draw.rectangle(
        (60, 1270, 1020, 1274),
        fill=COLOR
    )

    draw.text(
        (60, 1300),
        "LA PLACITA | ACTUALIDAD DEPORTIVA",
        font=fuente(22, False),
        fill=GRIS
    )

    draw.text(
        (1020, 1300),
        f'Fuente: {noticia["fuente"]}',
        font=fuente(22, False),
        fill=GRIS,
        anchor="ra"
    )

    # MULTISLIDE

    if "pagina" in noticia:

        draw.text(
            (1020, 145),
            noticia["pagina"],
            font=fuente(24),
            fill=GRIS,
            anchor="ra"
        )

    return tarjeta

from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageColor

from IPython.display import display

def generar_editorial(noticia):

    W, H = 1080, 1350

    COLOR = noticia["color"]
    BLANCO = "#FFFFFF"
    GRIS = "#B8BBC5"

    tarjeta = Image.new("RGBA", (W, H), "#101116")

    def fuente(tamano, negrita=True):

        return ImageFont.truetype(
            "BarlowCondensed-ExtraBold.ttf"
            if negrita
            else "BarlowCondensed-Medium.ttf",
            tamano
        )

    # FOTOGRAFÍA PRINCIPAL

    foto = Image.open(
        noticia["fotografia"]
    ).convert("RGBA")

    principal = ImageOps.contain(foto, (W, 800))

    tarjeta.alpha_composite(
        principal,
        ((W-principal.width)//2, 170)
    )

    # DEGRADADO INFERIOR

    degradado = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(degradado)

    for y in range(H):

        intensidad = max(
            0, min(1, (y-420)/400)
        )

        d.line(
            (0, y, W, y),
            fill=(16, 17, 22, int(255*intensidad))
        )

    tarjeta = Image.alpha_composite(
        tarjeta, degradado
    )

    draw = ImageDraw.Draw(tarjeta)

    # DIVISIÓN AUTOMÁTICA DEL TEXTO

    def dividir(texto, f, ancho):

        lineas = []
        actual = ""

        for palabra in texto.split():

            prueba = (
                actual + " " + palabra
            ).strip()

            if draw.textlength(prueba, font=f) <= ancho:
                actual = prueba
            else:
                if actual:
                    lineas.append(actual)
                actual = palabra

        if actual:
            lineas.append(actual)

        return lineas

    # LOGOTIPO PLZA+

    logo = Image.open("logo.png").convert("RGBA")
    logo.thumbnail((110, 110))

    tarjeta.alpha_composite(logo, (60, 40))

    # CABECERA

    draw.text(
        (1020, 60),
        noticia["deporte"].upper(),
        font=fuente(40),
        fill=BLANCO,
        anchor="ra"
    )

    draw.text(
        (1020, 110),
        noticia["competicion"].upper(),
        font=fuente(26, False),
        fill=GRIS,
        anchor="ra"
    )

    # ETIQUETA EDITORIAL

    draw.rectangle(
        (60, 750, 70, 800),
        fill=COLOR
    )

    draw.text(
        (90, 775),
        noticia["etiqueta"].upper(),
        font=fuente(35),
        fill=COLOR,
        anchor="lm"
    )

    # TITULAR ADAPTABLE

    titular = noticia["titular"].upper()
    tamano = 105

    while tamano > 12:

        f = fuente(tamano)
        lineas = dividir(titular, f, 960)

        if (
            len(lineas)*(tamano+5) <= 300
            and all(
                draw.textlength(l, font=f) <= 960
                for l in lineas
            )
        ):
            break

        tamano -= 2

    y = 825

    for linea in lineas:

        draw.text(
            (60, y),
            linea,
            font=f,
            fill=BLANCO
        )

        y += tamano + 5

    # RESUMEN

    y += 20

    resumen = noticia["resumen"]
    f_resumen = fuente(34, False)

    for linea in dividir(resumen, f_resumen, 960):

        if y + 42 > 1250:
            break

        draw.text(
            (60, y),
            linea,
            font=f_resumen,
            fill=GRIS
        )

        y += 42

    # PIE DE PUBLICACIÓN

    draw.rectangle(
        (60, 1270, 1020, 1274),
        fill=COLOR
    )

    draw.text(
        (60, 1300),
        "PLZA+ | ACTUALIDAD DEPORTIVA",
        font=fuente(22, False),
        fill=GRIS
    )

    draw.text(
        (1020, 1300),
        f'Fuente: {noticia["fuente"]}',
        font=fuente(22, False),
        fill=GRIS,
        anchor="ra"
    )

    # MULTISLIDE

    if noticia.get("pagina"):

        draw.text(
            (1020, 145),
            noticia["pagina"],
            font=fuente(24),
            fill=GRIS,
            anchor="ra"
        )

    return tarjeta

from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

from IPython.display import display

def generar_declaraciones(noticia):

    W, H = 1080, 1350

    COLOR = noticia["color"]
    BLANCO = "#FFFFFF"
    GRIS = "#B8BBC5"

    def fuente(tamano, negrita=True):

        return ImageFont.truetype(
            "BarlowCondensed-ExtraBold.ttf"
            if negrita
            else "BarlowCondensed-Medium.ttf",
            tamano
        )

    # FONDO FOTOGRÁFICO

    foto = Image.open(
        noticia["fotografia"]
    ).convert("RGBA")

    tarjeta = ImageOps.fit(
        foto, (W, H)
    ).filter(ImageFilter.GaussianBlur(40))

    oscuridad = Image.new(
        "RGBA", (W, H), (10, 11, 15, 180)
    )

    tarjeta = Image.alpha_composite(
        tarjeta, oscuridad
    )

    # FOTOGRAFÍA PRINCIPAL

    principal = ImageOps.contain(foto, (W, 750))

    mascara = Image.new("L", principal.size, 255)
    m = ImageDraw.Draw(mascara)

    borde = min(150, principal.height // 2)

    for i in range(borde):

        opacidad = int(255 * i / borde)

        m.line(
            (0, i, principal.width, i),
            fill=opacidad
        )

        m.line(
            (0, principal.height-1-i,
             principal.width, principal.height-1-i),
            fill=opacidad
        )

    principal.putalpha(mascara)

    tarjeta.alpha_composite(
        principal,
        ((W-principal.width)//2, 150)
    )

    # DEGRADADO INFERIOR

    degradado = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(degradado)

    for y in range(H):

        intensidad = max(
            0, min(1, (y-480)/380)
        )

        d.line(
            (0, y, W, y),
            fill=(10, 11, 15, int(255*intensidad))
        )

    tarjeta = Image.alpha_composite(
        tarjeta, degradado
    )

    draw = ImageDraw.Draw(tarjeta)

    # AJUSTE AUTOMÁTICO

    def ajustar(texto, tamano, ancho):

        while tamano > 12:

            f = fuente(tamano)

            if draw.textlength(texto, font=f) <= ancho:
                return f

            tamano -= 1

        return fuente(12)

    def dividir(texto, f, ancho):

        lineas = []
        actual = ""

        for palabra in texto.split():

            prueba = (actual + " " + palabra).strip()

            if draw.textlength(prueba, font=f) <= ancho:
                actual = prueba
            else:
                if actual:
                    lineas.append(actual)
                actual = palabra

        if actual:
            lineas.append(actual)

        return lineas

    # LOGOTIPO PLZA+

    logo = Image.open("logo.png").convert("RGBA")
    logo.thumbnail((110, 110))

    tarjeta.alpha_composite(logo, (60, 40))

    # CABECERA

    draw.text(
        (1020, 60),
        "DECLARACIONES",
        font=fuente(40),
        fill=BLANCO,
        anchor="ra"
    )

    draw.text(
        (1020, 110),
        noticia["competicion"].upper(),
        font=fuente(28, False),
        fill=GRIS,
        anchor="ra"
    )

    # MULTISLIDE

    if noticia.get("pagina"):

        draw.text(
            (1020, 145),
            noticia["pagina"],
            font=fuente(24),
            fill=GRIS,
            anchor="ra"
        )

    # ETIQUETA

    etiqueta = noticia["etiqueta"].upper()
    f_etiqueta = ajustar(etiqueta, 30, 860)

    ancho = draw.textlength(
        etiqueta, font=f_etiqueta
    )

    draw.rounded_rectangle(
        (60, 620, 100+ancho, 670),
        radius=6,
        fill=COLOR
    )

    draw.text(
        (80, 645),
        etiqueta,
        font=f_etiqueta,
        fill="#101116",
        anchor="lm"
    )

    # COMILLAS DECORATIVAS

    draw.text(
        (50, 675),
        "“",
        font=fuente(210),
        fill=COLOR,
        anchor="lt"
    )

    # DECLARACIÓN PRINCIPAL

    cita = noticia["cita"].upper()
    tamano = 90

    while True:

        f_cita = fuente(tamano)
        lineas = dividir(cita, f_cita, 940)

        cabe = (
            len(lineas)*(tamano+8) <= 285
            and all(
                draw.textlength(l, font=f_cita) <= 940
                for l in lineas
            )
        )

        if cabe:
            break

        if tamano <= 24:
            raise ValueError(
                "La declaración es demasiado larga. "
                "Utiliza un fragmento textual más breve."
            )

        tamano -= 2

    y = 790

    for linea in lineas:

        draw.text(
            (60, y),
            linea,
            font=f_cita,
            fill=BLANCO,
            anchor="lt"
        )

        y += tamano + 8

    # IDENTIFICACIÓN DEL PROTAGONISTA

    draw.rectangle(
        (60, 1100, 160, 1106),
        fill=COLOR
    )

    draw.text(
        (60, 1125),
        noticia["protagonista"].upper(),
        font=ajustar(noticia["protagonista"].upper(), 48, 960),
        fill=BLANCO
    )

    draw.text(
        (60, 1180),
        noticia["cargo"],
        font=ajustar(noticia["cargo"], 30, 960),
        fill=GRIS
    )

    draw.text(
        (60, 1220),
        noticia["contexto"],
        font=ajustar(noticia["contexto"], 25, 960),
        fill=GRIS
    )

    # PIE DE PUBLICACIÓN

    draw.rectangle(
        (60, 1270, 1020, 1274),
        fill=COLOR
    )

    draw.text(
        (60, 1300),
        "PLZA+ | ACTUALIDAD DEPORTIVA",
        font=fuente(22, False),
        fill=GRIS
    )

    draw.text(
        (1020, 1300),
        f'Fuente: {noticia["fuente"]}',
        font=fuente(22, False),
        fill=GRIS,
        anchor="ra"
    )

    return tarjeta

from PIL import Image, ImageDraw, ImageFont

from IPython.display import display

def generar_alineacion(noticia):

    W, H = 1080, 1350

    COLOR = noticia["color"]
    SECUNDARIO = noticia["color_secundario"]
    BLANCO = "#FFFFFF"
    GRIS = "#B8BBC5"
    VERDE = "#D5FF40"

    tarjeta = Image.new("RGBA", (W, H), "#101116")
    draw = ImageDraw.Draw(tarjeta)

    def fuente(tamano, negrita=True):

        return ImageFont.truetype(
            "BarlowCondensed-ExtraBold.ttf"
            if negrita
            else "BarlowCondensed-Medium.ttf",
            tamano
        )

    def ajustar(texto, tamano, ancho):

        while tamano > 12:

            f = fuente(tamano)

            if draw.textlength(texto, font=f) <= ancho:
                return f

            tamano -= 1

        return fuente(12)

    # VALIDAR ALINEACIÓN

    jugadores = noticia["jugadores"]

    formacion = [
        int(n) for n in noticia["formacion"].split("-")
    ]

    if sum(len(fila) for fila in jugadores) != 11:
        raise ValueError("La alineación debe tener 11 jugadores.")

    if [len(fila) for fila in jugadores] != [1] + formacion:
        raise ValueError("Los jugadores no coinciden con la formación.")

    # LOGOTIPO PLZA+

    logo = Image.open("logo.png").convert("RGBA")
    logo.thumbnail((110, 110))

    tarjeta.alpha_composite(logo, (60, 40))

    # CABECERA

    draw.text(
        (1020, 60),
        noticia["competicion"],
        font=fuente(40),
        fill=BLANCO,
        anchor="ra"
    )

    draw.text(
        (1020, 110),
        noticia["etiqueta"],
        font=fuente(28, False),
        fill=GRIS,
        anchor="ra"
    )

    if noticia.get("pagina"):

        draw.text(
            (1020, 145),
            noticia["pagina"],
            font=fuente(24),
            fill=GRIS,
            anchor="ra"
        )

    # TITULAR

    draw.text(
        (540, 210),
        "EL ONCE INICIAL",
        font=fuente(95),
        fill=BLANCO,
        anchor="mm"
    )

    # ESCUDOS

    def colocar_escudo(archivo, centro, tamano):

        escudo = Image.open(archivo).convert("RGBA")
        escudo.thumbnail((tamano, tamano))

        tarjeta.alpha_composite(
            escudo,
            (
                centro[0] - escudo.width//2,
                centro[1] - escudo.height//2
            )
        )

    colocar_escudo(noticia["escudo"], (120, 330), 105)

    colocar_escudo(
        noticia["escudo_rival"], (960, 330), 80
    )

    draw.text(
        (200, 300),
        noticia["equipo"],
        font=ajustar(noticia["equipo"], 55, 650),
        fill=BLANCO
    )

    draw.text(
        (200, 360),
        f'VS {noticia["rival"]}',
        font=fuente(28, False),
        fill=GRIS
    )

    draw.text(
        (850, 330),
        noticia["formacion"],
        font=fuente(48),
        fill=VERDE,
        anchor="rm"
    )

    # CAMPO DE FÚTBOL

    x1, y1 = 60, 420
    x2, y2 = 1020, 1160

    draw.rounded_rectangle(
        (x1, y1, x2, y2),
        radius=15,
        fill="#133B2D"
    )

    # FRANJAS DEL CÉSPED

    altura = (y2-y1)/10

    for i in range(10):

        if i % 2 == 0:

            draw.rectangle(
                (
                    x1+10,
                    y1+i*altura+10,
                    x2-10,
                    y1+(i+1)*altura-10
                ),
                fill="#194936"
            )

    LINEA = "#739A86"

    # LÍMITES

    draw.rectangle(
        (85, 445, 995, 1135),
        outline=LINEA,
        width=4
    )

    # CENTRO DEL CAMPO

    draw.line(
        (85, 790, 995, 790),
        fill=LINEA,
        width=4
    )

    draw.ellipse(
        (440, 690, 640, 890),
        outline=LINEA,
        width=4
    )

    draw.ellipse(
        (534, 784, 546, 796),
        fill=LINEA
    )

    # ÁREAS SUPERIOR E INFERIOR

    draw.rectangle(
        (280, 445, 800, 570),
        outline=LINEA,
        width=4
    )

    draw.rectangle(
        (400, 445, 680, 490),
        outline=LINEA,
        width=4
    )

    draw.rectangle(
        (280, 1010, 800, 1135),
        outline=LINEA,
        width=4
    )

    draw.rectangle(
        (400, 1090, 680, 1135),
        outline=LINEA,
        width=4
    )

    # POSICIONES DINÁMICAS

    filas = len(jugadores)

    for i, fila in enumerate(jugadores):

        y = 1070 - i * (570 / (filas-1))

        cantidad = len(fila)

        for j, jugador in enumerate(fila):

            x = 85 + (910 * (j+1)/(cantidad+1))

            radio = 39

            # SOMBRA

            draw.ellipse(
                (
                    x-radio+4,
                    y-radio+5,
                    x+radio+4,
                    y+radio+5
                ),
                fill="#0B251B"
            )

            # CÍRCULO DEL JUGADOR

            draw.ellipse(
                (
                    x-radio,
                    y-radio,
                    x+radio,
                    y+radio
                ),
                fill="#FFCF55" if i == 0 else SECUNDARIO,
                outline=COLOR,
                width=5
            )

            # DORSAL

            draw.text(
                (x, y),
                str(jugador["dorsal"]),
                font=fuente(40),
                fill="#101116",
                anchor="mm"
            )

            # NOMBRE

            nombre = jugador["nombre"].upper()

            ancho = min(
                180,
                910/(cantidad+1)-10
            )

            f = ajustar(nombre, 28, ancho)

            texto_ancho = draw.textlength(
                nombre, font=f
            )

            draw.rounded_rectangle(
                (
                    x-texto_ancho/2-8,
                    y+44,
                    x+texto_ancho/2+8,
                    y+77
                ),
                radius=5,
                fill="#10271F"
            )

            draw.text(
                (x, y+60),
                nombre,
                font=f,
                fill=BLANCO,
                anchor="mm"
            )

    # ENTRENADOR

    draw.text(
        (60, 1190),
        "ENTRENADOR",
        font=fuente(24, False),
        fill=GRIS
    )

    draw.text(
        (60, 1220),
        noticia["entrenador"],
        font=ajustar(noticia["entrenador"], 35, 960),
        fill=BLANCO
    )

    # PIE DE PUBLICACIÓN

    draw.rectangle(
        (60, 1270, 1020, 1274),
        fill=VERDE
    )

    draw.text(
        (60, 1300),
        "PLZA+ | ACTUALIDAD DEPORTIVA",
        font=fuente(22, False),
        fill=GRIS
    )

    draw.text(
        (1020, 1300),
        f'Fuente: {noticia["fuente"]}',
        font=fuente(22, False),
        fill=GRIS,
        anchor="ra"
    )

    return tarjeta

from PIL import Image, ImageDraw, ImageFont, ImageOps

from IPython.display import display

def generar_mvp(noticia):

    W, H = 1080, 1350

    COLOR = "#D5FF40"
    BLANCO = "#FFFFFF"
    GRIS = "#B8BBC5"

    def fuente(tamano, negrita=True):

        return ImageFont.truetype(
            "BarlowCondensed-ExtraBold.ttf"
            if negrita
            else "BarlowCondensed-Medium.ttf",
            tamano
        )

    # FOTOGRAFÍA A PANTALLA COMPLETA

    foto = Image.open(
        noticia["fotografia"]
    ).convert("RGB")

    tarjeta = ImageOps.fit(
        foto,
        (W, H),
        method=Image.Resampling.LANCZOS,
        centering=(0.5, 0.35)
    ).convert("RGBA")

    # DEGRADADO SUPERIOR E INFERIOR

    degradado = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(degradado)

    for y in range(H):

        superior = max(0, 1-y/240)*0.70

        inferior = max(
            0, min(1, (y-550)/550)
        )**1.5

        opacidad = int(
            255*max(superior, inferior)
        )

        d.line(
            (0, y, W, y),
            fill=(8, 10, 13, opacidad)
        )

    tarjeta = Image.alpha_composite(
        tarjeta, degradado
    )

    draw = ImageDraw.Draw(tarjeta)

    # AJUSTE AUTOMÁTICO

    def ajustar(texto, tamano, ancho):

        texto = str(texto)

        while tamano > 12:

            f = fuente(tamano)

            if draw.textlength(texto, font=f) <= ancho:
                return f

            tamano -= 1

        return fuente(12)

    # LOGOTIPO PLZA+

    logo = Image.open("logo.png").convert("RGBA")
    logo.thumbnail((110, 110))

    tarjeta.alpha_composite(logo, (60, 40))

    # CABECERA

    draw.text(
        (1020, 60),
        noticia["competicion"].upper(),
        font=fuente(40),
        fill=BLANCO,
        anchor="ra"
    )

    if noticia.get("pagina"):

        draw.text(
            (1020, 110),
            noticia["pagina"],
            font=fuente(26),
            fill=BLANCO,
            anchor="ra"
        )

    # ETIQUETA MVP

    etiqueta = "MAN OF THE MATCH"
    f_etiqueta = fuente(32)

    ancho_etiqueta = draw.textlength(
        etiqueta, font=f_etiqueta
    )

    draw.rectangle(
        (60, 805, 100+ancho_etiqueta, 855),
        fill=COLOR
    )

    draw.text(
        (80, 830),
        etiqueta,
        font=f_etiqueta,
        fill="#101010",
        anchor="lm"
    )

    # NOMBRE DEL JUGADOR

    nombre = noticia["jugador"].upper()

    draw.text(
        (60, 875),
        nombre,
        font=ajustar(nombre, 150, 960),
        fill=BLANCO,
        anchor="lt"
    )

    # EQUIPO

    equipo = noticia["equipo"].upper()

    draw.text(
        (60, 1020),
        equipo,
        font=ajustar(equipo, 38, 960),
        fill=GRIS,
        anchor="lt"
    )

    # SEPARADOR

    draw.rectangle(
        (60, 1080, 1020, 1085),
        fill=COLOR
    )

    # ESTADÍSTICAS SIN RECUADROS

    estadisticas = noticia["estadisticas"][:4]
    cantidad = len(estadisticas)

    if cantidad:

        ancho = 960/cantidad

        for i, dato in enumerate(estadisticas):

            x = 60 + ancho*(i+0.5)

            valor = str(dato["valor"])
            etiqueta = dato["nombre"].upper()

            draw.text(
                (x, 1150),
                valor,
                font=ajustar(valor, 95, ancho-30),
                fill=BLANCO,
                anchor="mm"
            )

            draw.text(
                (x, 1220),
                etiqueta,
                font=ajustar(etiqueta, 30, ancho-25),
                fill=GRIS,
                anchor="mm"
            )

            if i < cantidad-1:

                separador = 60+ancho*(i+1)

                draw.line(
                    (separador, 1110, separador, 1235),
                    fill="#454545",
                    width=2
                )

    # PIE DE PUBLICACIÓN

    draw.line(
        (60, 1270, 1020, 1270),
        fill="#454545",
        width=2
    )

    draw.text(
        (60, 1300),
        "PLZA+ | ACTUALIDAD DEPORTIVA",
        font=fuente(22, False),
        fill=GRIS
    )

    draw.text(
        (1020, 1300),
        f'Fuente: {noticia["fuente"]}',
        font=fuente(22, False),
        fill=GRIS,
        anchor="ra"
    )

    return tarjeta

from PIL import Image, ImageDraw, ImageFont

from IPython.display import display

def generar_cronologia(noticia):

    W, H = 1080, 1350

    COLOR = noticia["color"]
    BLANCO = "#FFFFFF"
    GRIS = "#B8BBC5"

    tarjeta = Image.new("RGBA", (W, H), "#101116")
    draw = ImageDraw.Draw(tarjeta)

    def fuente(tamano, negrita=True):

        return ImageFont.truetype(
            "BarlowCondensed-ExtraBold.ttf"
            if negrita
            else "BarlowCondensed-Medium.ttf",
            tamano
        )

    def ajustar(texto, tamano, ancho):

        texto = str(texto)

        while tamano > 12:

            f = fuente(tamano)

            if draw.textlength(texto, font=f) <= ancho:
                return f

            tamano -= 1

        return fuente(12)

    # COLORES DE LOS ACONTECIMIENTOS

    colores = {
        "GOL": "#D5FF40",
        "AMARILLA": "#F5CB42",
        "ROJA": "#ED2335",
        "SUSTITUCION": "#62AAFF",
        "VAR": "#B99AFF",
        "PENALTI": "#FFFFFF",
        "INICIO": "#FFFFFF",
        "DESCANSO": "#B8BBC5",
        "FINAL": "#FFFFFF",
        "VUELTA_RAPIDA": "#B99AFF",
        "BOXES": "#62AAFF"
    }

    # LOGOTIPO PLZA+

    logo = Image.open("logo.png").convert("RGBA")
    logo.thumbnail((110, 110))

    tarjeta.alpha_composite(logo, (60, 40))

    # CABECERA

    draw.text(
        (1020, 60),
        noticia["competicion"].upper(),
        font=fuente(40),
        fill=BLANCO,
        anchor="ra"
    )

    draw.text(
        (1020, 110),
        noticia["etiqueta"].upper(),
        font=ajustar(noticia["etiqueta"].upper(), 28, 800),
        fill=GRIS,
        anchor="ra"
    )

    if noticia.get("pagina"):

        draw.text(
            (1020, 145),
            noticia["pagina"],
            font=fuente(24),
            fill=GRIS,
            anchor="ra"
        )

    # ESCUDOS

    def colocar_escudo(archivo, centro):

        if not archivo:
            return

        escudo = Image.open(archivo).convert("RGBA")
        escudo.thumbnail((150, 150))

        tarjeta.alpha_composite(
            escudo,
            (
                centro[0]-escudo.width//2,
                centro[1]-escudo.height//2
            )
        )

    colocar_escudo(
        noticia.get("escudo_local"), (220, 260)
    )

    colocar_escudo(
        noticia.get("escudo_visitante"), (860, 260)
    )

    # MARCADOR

    draw.text(
        (540, 260),
        noticia["marcador"],
        font=ajustar(noticia["marcador"], 130, 430),
        fill=BLANCO,
        anchor="mm"
    )

    draw.text(
        (220, 355),
        noticia["local"].upper(),
        font=ajustar(noticia["local"].upper(), 32, 300),
        fill=GRIS,
        anchor="mm"
    )

    draw.text(
        (860, 355),
        noticia["visitante"].upper(),
        font=ajustar(noticia["visitante"].upper(), 32, 300),
        fill=GRIS,
        anchor="mm"
    )

    # TITULAR

    titular = noticia["titular"].upper()

    draw.text(
        (60, 405),
        titular,
        font=ajustar(titular, 75, 960),
        fill=BLANCO
    )

    draw.rectangle(
        (60, 500, 1020, 505),
        fill=COLOR
    )

    # ACONTECIMIENTOS

    eventos = noticia["eventos"]

    if not eventos:
        raise ValueError("No hay acontecimientos.")

    if len(eventos) > 8:
        raise ValueError(
            "Máximo 8 acontecimientos por tarjeta. "
            "Divide la cronología en varias páginas."
        )

    cantidad = len(eventos)

    espacio = min(115, 680/cantidad)

    posiciones = [
        565+i*espacio
        for i in range(cantidad)
    ]

    # LÍNEA TEMPORAL

    draw.line(
        (225, posiciones[0], 225, posiciones[-1]),
        fill="#454850",
        width=4
    )

    for i, evento in enumerate(eventos):

        y = posiciones[i]

        tipo = evento["tipo"].upper()

        color_evento = colores.get(
            tipo, GRIS
        )

        # MINUTO O VUELTA

        momento = str(evento["momento"])

        draw.text(
            (190, y),
            momento,
            font=ajustar(momento, 42, 130),
            fill=color_evento,
            anchor="rm"
        )

        # SÍMBOLO DEL ACONTECIMIENTO

        draw.ellipse(
            (207, y-18, 243, y+18),
            fill="#101116",
            outline=color_evento,
            width=4
        )

        if tipo in ["AMARILLA", "ROJA"]:

            draw.rounded_rectangle(
                (217, y-12, 233, y+12),
                radius=2,
                fill=color_evento
            )

        elif tipo == "GOL":

            draw.ellipse(
                (215, y-10, 235, y+10),
                fill=color_evento
            )

        elif tipo == "SUSTITUCION":

            draw.line(
                (216, y-5, 234, y-5),
                fill=color_evento,
                width=3
            )

            draw.line(
                (216, y+5, 234, y+5),
                fill=color_evento,
                width=3
            )

            draw.polygon(
                [(234, y-10), (240, y-5), (234, y)],
                fill=color_evento
            )

            draw.polygon(
                [(216, y), (210, y+5), (216, y+10)],
                fill=color_evento
            )

        else:

            draw.ellipse(
                (220, y-5, 230, y+5),
                fill=color_evento
            )

        # TÍTULO DEL ACONTECIMIENTO

        titulo = evento["titulo"].upper()

        draw.text(
            (280, y-16),
            titulo,
            font=ajustar(titulo, 38, 720),
            fill=BLANCO,
            anchor="lm"
        )

        # INFORMACIÓN ADICIONAL

        detalle = evento.get("detalle", "")

        draw.text(
            (280, y+23),
            detalle,
            font=ajustar(detalle, 27, 720),
            fill=GRIS,
            anchor="lm"
        )

        # SEPARADOR

        if i < cantidad-1:

            draw.line(
                (
                    280,
                    y+espacio/2,
                    1020,
                    y+espacio/2
                ),
                fill="#292C34",
                width=2
            )

    # PIE DE PUBLICACIÓN

    draw.rectangle(
        (60, 1270, 1020, 1274),
        fill=COLOR
    )

    draw.text(
        (60, 1300),
        "PLZA+ | ACTUALIDAD DEPORTIVA",
        font=fuente(22, False),
        fill=GRIS
    )

    draw.text(
        (1020, 1300),
        f'Fuente: {noticia["fuente"]}',
        font=fuente(22, False),
        fill=GRIS,
        anchor="ra"
    )

    return tarjeta

from PIL import Image, ImageDraw, ImageFont, ImageOps

def generar_photo_mode(noticia):

    W, H = 1080, 1350
    color = noticia.get("color", "#D5FF40")

    def fuente(tamano, negrita=True):
        archivo = (
            "BarlowCondensed-ExtraBold.ttf"
            if negrita else
            "BarlowCondensed-Medium.ttf"
        )
        return ImageFont.truetype(archivo, tamano)

    # Fotografía a pantalla completa
    foto = Image.open(noticia["fotografia"])
    foto = ImageOps.exif_transpose(foto)

    lienzo = ImageOps.fit(
        foto.convert("RGB"),
        (W, H),
        method=Image.Resampling.LANCZOS,
        centering=noticia.get("encuadre", (0.5, 0.3))
    ).convert("RGBA")

    # Degradado superior e inferior
    capa = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(capa)

    for y in range(H):
        superior = 180 * max(0, 1 - y / 280)
        inferior = 255 * max(0, (y - 550) / 800)**0.8
        opacidad = int(min(255, superior + inferior))

        d.line(
            (0, y, W, y),
            fill=(8, 10, 14, opacidad)
        )

    lienzo = Image.alpha_composite(lienzo, capa)
    draw = ImageDraw.Draw(lienzo)

    # Logotipo
    logo = Image.open("logo.png").convert("RGBA")
    logo.thumbnail((115, 115))
    lienzo.paste(logo, (45, 40), logo)

    # Cabecera
    draw.text(
        (1020, 45),
        noticia["deporte"].upper(),
        font=fuente(48),
        fill="white",
        anchor="ra"
    )

    draw.text(
        (1020, 100),
        noticia["competicion"].upper(),
        font=fuente(30, False),
        fill="#DDDDDD",
        anchor="ra"
    )

    # Ajuste automático del titular
    titular = noticia["titular"].upper()

    for tamano in range(100, 19, -2):
        f = fuente(tamano)
        lineas = []
        linea = ""

        for palabra in titular.split():
            prueba = (linea + " " + palabra).strip()

            if draw.textlength(prueba, font=f) <= 980:
                linea = prueba
            else:
                if linea:
                    lineas.append(linea)
                linea = palabra

        if linea:
            lineas.append(linea)

        texto = "\n".join(lineas)

        caja = draw.multiline_textbbox(
            (0, 0), texto, font=f, spacing=0
        )

        alto = caja[3] - caja[1]

        if alto <= 320 and caja[2] - caja[0] <= 980:
            break
    else:
        raise ValueError("Titular demasiado largo")

    y_titular = 1220 - alto

    # Etiqueta deportiva
    etiqueta = noticia.get("etiqueta", "ACTUALIDAD")
    etiqueta = etiqueta.upper()

    ancho = draw.textlength(etiqueta, font=fuente(36))

    draw.rectangle(
        (50, y_titular - 75,
         90 + ancho, y_titular - 20),
        fill=color
    )

    draw.text(
        (70, y_titular - 48),
        etiqueta,
        font=fuente(36),
        fill="#101114",
        anchor="lm"
    )

    # Titular
    draw.multiline_text(
        (50, y_titular - caja[1]),
        texto,
        font=f,
        fill="white",
        spacing=0
    )

    # Pie de publicación
    draw.rectangle(
        (50, 1270, 1030, 1275),
        fill=color
    )

    draw.text(
        (50, 1305),
        "PLZA+ | ACTUALIDAD DEPORTIVA",
        font=fuente(25, False),
        fill="#DDDDDD",
        anchor="lm"
    )

    draw.text(
        (1030, 1305),
        "Fuente: " + noticia["fuente"],
        font=fuente(25, False),
        fill="#DDDDDD",
        anchor="rm"
    )

    return lienzo

from PIL import Image, ImageDraw, ImageFont, ImageOps

def generar_text_mode(noticia):

    W, H = 1080, 1350

    fondo = "#111216"
    color = noticia.get("color") or "#D5FF40"

    lienzo = Image.new("RGB", (W, H), fondo)
    draw = ImageDraw.Draw(lienzo)

    def fuente(tamano, negrita=True):

        archivo = (
            "BarlowCondensed-ExtraBold.ttf"
            if negrita else
            "BarlowCondensed-Medium.ttf"
        )

        return ImageFont.truetype(archivo, tamano)

    def dividir_texto(texto, font, ancho):

        lineas = []
        linea = ""

        for palabra in texto.split():

            prueba = f"{linea} {palabra}".strip()

            if draw.textlength(prueba, font=font) <= ancho:
                linea = prueba
            else:
                if linea:
                    lineas.append(linea)
                linea = palabra

        if linea:
            lineas.append(linea)

        return lineas

    # Identidad gráfica

    for i in range(15):

        x = 450 + i * 65

        draw.line(
            [(x, 0), (x + 650, 650)],
            fill="#24282A",
            width=3
        )

    draw.text(
        (1010, 520),
        "+",
        font=fuente(500),
        fill="#24282A",
        anchor="rs"
    )

    # Logotipo

    logo = Image.open("logo.png").convert("RGBA")
    logo = ImageOps.contain(logo, (115, 115))

    lienzo.paste(logo, (60, 55), logo)

    # Cabecera

    draw.text(
        (1020, 65),
        noticia.get("deporte", "DEPORTES").upper(),
        font=fuente(42),
        fill="white",
        anchor="ra"
    )

    draw.text(
        (1020, 115),
        noticia.get(
            "competicion",
            "ACTUALIDAD DEPORTIVA"
        ).upper(),
        font=fuente(27, False),
        fill="#AAAAAA",
        anchor="ra"
    )

    # Titular adaptable

    titular = noticia["titular"].upper()

    for tamano in range(135, 23, -2):

        font = fuente(tamano)

        lineas = dividir_texto(
            titular,
            font,
            960
        )

        altura = len(lineas) * int(tamano * 1.05)

        if altura <= 720 and all(
            draw.textlength(l, font=font) <= 960
            for l in lineas
        ):
            break

    else:
        raise ValueError("Titular demasiado largo")

    y = max(300, 1120 - altura)

    # Etiqueta

    etiqueta = noticia.get(
        "etiqueta",
        "ACTUALIDAD"
    ).upper()

    font_etiqueta = fuente(35)

    ancho_etiqueta = int(
        draw.textlength(etiqueta, font=font_etiqueta)
    ) + 40

    draw.rectangle(
        (60, y - 100, 60 + ancho_etiqueta, y - 42),
        fill=color
    )

    draw.text(
        (80, y - 71),
        etiqueta,
        font=font_etiqueta,
        fill="#111216",
        anchor="lm"
    )

    # Dibujar titular

    for linea in lineas:

        draw.text(
            (60, y),
            linea,
            font=font,
            fill="white",
            anchor="lt"
        )

        y += int(tamano * 1.05)

    # Pie de publicación

    draw.line(
        [(60, 1260), (1020, 1260)],
        fill=color,
        width=5
    )

    draw.text(
        (60, 1290),
        "PLZA+ | ACTUALIDAD DEPORTIVA",
        font=fuente(24, False),
        fill="#AAAAAA"
    )

    draw.text(
        (1020, 1290),
        f"Fuente: {noticia.get('fuente', '')}",
        font=fuente(24, False),
        fill="#AAAAAA",
        anchor="ra"
    )

    return lienzo

MOTORES_GRAFICOS = {
    "RESULTADO_FINAL": generar_resultado,
    "BREAKING_NEWS": generar_breaking,
    "TRANSFERENCIA": generar_transferencia,
    "ESTADISTICAS": generar_estadisticas,
    "CLASIFICACION": generar_clasificacion,
    "MOTORSPORT": generar_motor,
    "EDITORIAL": generar_editorial,
    "DECLARACIONES": generar_declaraciones,
    "ALINEACIONES": generar_alineacion,
    "MVP": generar_mvp,
    "CRONOLOGIA": generar_cronologia
}

def generar_publicacion(noticia):

    tipo = noticia.get("tipo")

    if tipo not in MOTORES_GRAFICOS:
        raise ValueError(
            f"Tipo de publicación desconocido: {tipo}"
        )

    motor = MOTORES_GRAFICOS[tipo]

    return motor(noticia)


print("PLZA+ Engine iniciado correctamente")
print(f"Motores disponibles: {len(MOTORES_GRAFICOS)}")
MOTORES_GRAFICOS.update({"PHOTO_MODE": generar_photo_mode, "TEXT_MODE": generar_text_mode})
print(f"Motores disponibles: {len(MOTORES_GRAFICOS)}/13")
