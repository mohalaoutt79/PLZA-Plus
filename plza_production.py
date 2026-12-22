
import os
from pathlib import Path

import plza_engine
import plza_graphics
import plza_renderer
import plza_history


def conectar_motores_plza():

    plza_engine.conectar_graficos(plza_graphics)

    def conectar(generador):

        nombre = generador.__name__

        def generar(datos):
            return plza_renderer.renderizar_inteligente_plza(
                datos, nombre
            )

        return generar

    motores = plza_engine.GENERADORES_MULTISLIDE

    for tipo, generador in list(motores.items()):
        motores[tipo] = conectar(generador)

    return len(motores)


def ejecutar_produccion_plza(
    modo="DRY_RUN",
    limite=3,
    confirmar=False
):

    modo = modo.upper()

    if modo not in ("DRY_RUN", "INITIALIZE", "LIVE"):
        raise ValueError("Modo desconocido")

    if modo != "DRY_RUN" and not confirmar:
        raise RuntimeError("Se requiere confirmacion explicita")

    if limite < 1:
        raise ValueError("Limite incorrecto")

    if modo == "LIVE":
        raise RuntimeError(
            "LIVE bloqueado hasta validar el envio real"
        )

    print("PLZA+ PRODUCTION CONTROLLER v1.0")
    print("=" * 50)
    print("Modo:", modo)

    noticias = plza_engine.recopilar_noticias()

    print("Noticias recopiladas:", len(noticias))

    if not noticias:
        raise RuntimeError("No hay noticias disponibles")

    if modo == "INITIALIZE":

        cantidad = plza_history.inicializar_historial_plza(
            noticias,
            confirmar=True
        )

        print("Noticias inicializadas:", cantidad)
        return

    motores = conectar_motores_plza()
    print("Motores conectados:", motores)

    publicaciones = plza_engine.planificar_noticias_plza(
        noticias
    )

    print("Publicaciones disponibles:", len(publicaciones))

    correctas = 0
    fallidas = 0
    paquetes = []

    for i, publicacion in enumerate(
        publicaciones[:limite], 1
    ):

        print("-" * 50)
        print("PUBLICACION", i)
        print(publicacion["titular"])

        try:

            slides = publicacion["slides"]

            principal = slides[0]["noticia"]

            identificador = (
                plza_engine.identificar_noticia(principal)
            )

            archivos = plza_engine.renderizar_multislide_plza(
                slides,
                f"production_{identificador[:16]}"
            )

            if not archivos:
                raise RuntimeError("No se generaron tarjetas")

            for archivo in archivos:
                if not Path(archivo).is_file():
                    raise RuntimeError("Tarjeta inexistente")

            paquete = plza_engine.preparar_paquete_plza(
                publicacion["titular"],
                archivos,
                principal.get("fuente", ""),
                enlace=principal.get("enlace"),
                prueba=True
            )

            payload = (
                plza_engine.preparar_payload_discord_plza(
                    paquete
                )
            )

            paquetes.append({
                "paquete": paquete,
                "payload": payload
            })

            correctas += 1

            print("Formato:", paquete["formato"])
            print("Tarjetas:", len(archivos))
            print("Publicacion preparada correctamente")

        except Exception as error:

            fallidas += 1
            print("ERROR:", repr(error))

    print("=" * 50)
    print("RESULTADO DE PRODUCCION")
    print("Correctas:", correctas)
    print("Fallidas:", fallidas)
    print("Historial real: SIN MODIFICAR")
    print("Envio a Discord: DESACTIVADO")

    return {
        "correctas": correctas,
        "fallidas": fallidas,
        "paquetes": paquetes
    }


if __name__ == "__main__":

    ejecutar_produccion_plza(
        modo="DRY_RUN",
        limite=3
    )
