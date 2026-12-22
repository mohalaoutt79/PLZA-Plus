
import plza_graphics
from plza_adapter import adaptar_datos_plza
from plza_images import resolver_fotografia

def seleccionar_motor_plza(noticia, motor):

    datos, faltantes = adaptar_datos_plza(
        noticia, motor
    )

    fotografia = resolver_fotografia(datos)

    datos.pop("fotografia", None)

    if fotografia:
        datos["fotografia"] = fotografia

    datos, faltantes = adaptar_datos_plza(
        datos, motor
    )

    if not fotografia:
        datos.pop("fotografia", None)

        if motor in (
            "generar_editorial",
            "generar_photo_mode",
            "generar_breaking",
            "generar_transferencia",
            "generar_resultado",
            "generar_mvp",
            "generar_motor",
            "generar_declaraciones"
        ):
            faltantes = list(set(
                faltantes + ["fotografia"]
            ))

    if not faltantes:
        if callable(getattr(plza_graphics, motor, None)):
            return motor, datos

    if fotografia:
        datos, pendientes = adaptar_datos_plza(
            datos, "generar_photo_mode"
        )

        if not pendientes:
            return "generar_photo_mode", datos

    datos, pendientes = adaptar_datos_plza(
        datos, "generar_text_mode"
    )

    if pendientes or not datos.get("titular"):
        raise ValueError(
            "Datos insuficientes para publicar"
        )

    return "generar_text_mode", datos


def renderizar_inteligente_plza(noticia, motor):

    seleccionado, datos = seleccionar_motor_plza(
        noticia, motor
    )

    print("Motor solicitado:", motor)
    print("Motor seleccionado:", seleccionado)

    generador = getattr(
        plza_graphics, seleccionado
    )

    return generador(datos)
