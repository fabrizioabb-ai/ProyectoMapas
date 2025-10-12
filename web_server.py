import os
import uvicorn
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from PIL import Image, ImageDraw

# --- CONFIGURACIÓN DE LA APP Y RUTAS ---
app = FastAPI(title="Visor de Tormentas")

RUTA_BASE_DATOS = os.path.join(os.path.dirname(__file__), '..', 'datos')
RUTA_IMAGENES_PROCESADAS_DIR = os.path.join(os.path.dirname(__file__), 'static')

os.makedirs(RUTA_IMAGENES_PROCESADAS_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory=RUTA_IMAGENES_PROCESADAS_DIR), name="static")


# --- FUNCIONES AUXILIARES (LÓGICA ADAPTADA) ---

def encontrar_ruta_mapa(nombre_mapa: str) -> Optional[str]:
    """
    Busca un mapa en todas las carpetas de ejecución (ej: '2025-10-09_10-30-05').
    """
    if not os.path.exists(RUTA_BASE_DATOS):
        return None

    # Recorremos cada carpeta de ejecución dentro de 'datos'
    for nombre_carpeta_ejecucion in os.listdir(RUTA_BASE_DATOS):
        ruta_carpeta_ejecucion = os.path.join(RUTA_BASE_DATOS, nombre_carpeta_ejecucion)
        if os.path.isdir(ruta_carpeta_ejecucion):
            ruta_mapa_potencial = os.path.join(ruta_carpeta_ejecucion, 'mapas_generados', nombre_mapa)
            if os.path.exists(ruta_mapa_potencial):
                return ruta_mapa_potencial  # ¡Encontrado!
    return None


def decorar_imagen(ruta_origen: str, nombre_archivo: str, bb: list = [20, 20, 150, 150], color: tuple = (0, 255, 0)):
    # (Esta función no necesita cambios)
    try:
        imagen = Image.open(ruta_origen)
    except FileNotFoundError:
        return None

    imagen = imagen.convert("RGBA")
    lienzo = Image.new("RGBA", imagen.size, (255, 255, 255, 0))
    dibujante = ImageDraw.Draw(lienzo)

    x0, y0, x1, y1 = bb
    dibujante.rectangle(((x0, y0), (x1, y1)), fill=None, outline=color, width=3)
    imagen_compuesta = Image.alpha_composite(imagen, lienzo)

    ruta_destino = os.path.join(RUTA_IMAGENES_PROCESADAS_DIR, nombre_archivo)
    imagen_compuesta.save(ruta_destino)
    return f"/static/{nombre_archivo}"


# --- ENDPOINTS (ADAPTADOS A LA NUEVA ESTRUCTURA) ---

@app.get("/")
def leer_raiz():
    """Endpoint que lista los mapas disponibles, agrupados por ciclo de ejecución."""
    mapas_por_ejecucion = {}
    if not os.path.exists(RUTA_BASE_DATOS):
        return {"mensaje": "La carpeta de datos aún no existe. Ejecuta el monitoreo primero."}

    # Ordenamos las carpetas en orden inverso para mostrar la más reciente primero
    carpetas_ejecucion = sorted(os.listdir(RUTA_BASE_DATOS), reverse=True)

    for nombre_carpeta in carpetas_ejecucion:
        ruta_carpeta = os.path.join(RUTA_BASE_DATOS, nombre_carpeta)
        if os.path.isdir(ruta_carpeta):
            ruta_mapas_generados = os.path.join(ruta_carpeta, 'mapas_generados')
            if os.path.exists(ruta_mapas_generados):
                mapas_png = [m for m in os.listdir(ruta_mapas_generados) if m.endswith(".png")]
                if mapas_png:
                    mapas_por_ejecucion[nombre_carpeta] = mapas_png

    return {
        "mensaje": "Bienvenido al Visor de Tormentas",
        "instrucciones": "Para ver un mapa con un recuadro, visita la URL /ver/{nombre_del_mapa.png}",
        "mapas_disponibles_por_ejecucion": mapas_por_ejecucion
    }


@app.get("/ver/{nombre_mapa}")
def obtener_mapa_decorado(nombre_mapa: str):
    """
    Busca un mapa por su nombre en todas las carpetas de ejecución, lo decora y lo sirve.
    """
    print(f"Petición recibida para decorar el mapa: {nombre_mapa}")

    ruta_origen_mapa = encontrar_ruta_mapa(nombre_mapa)

    if not ruta_origen_mapa:
        raise HTTPException(status_code=404, detail="El mapa solicitado no fue encontrado en ninguna ejecución.")

    nueva_url = decorar_imagen(ruta_origen_mapa, nombre_mapa)

    if not nueva_url:
        raise HTTPException(status_code=500, detail="Error al procesar la imagen.")

    return {"mapa_original": nombre_mapa, "url_mapa_decorado": nueva_url}


if __name__ == "__main__":
    print(f"Para iniciar el servidor, ejecuta en la terminal:")
    print(f"uvicorn web_server:app --reload --port 8000")