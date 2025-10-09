import os
import uvicorn
from typing import Union
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from PIL import Image, ImageDraw

# --- CONFIGURACIÓN DE LA APP Y RUTAS ---
app = FastAPI(title="Visor de Tormentas")
#3

# Rutas relativas al archivo web_server.py
RUTA_MAPAS_ORIGEN = os.path.join(os.path.dirname(__file__), '..', 'datos', 'mapas_generados')
RUTA_IMAGENES_PROCESADAS_DIR = os.path.join(os.path.dirname(__file__), 'static')

# Asegurarse de que la carpeta static exista
os.makedirs(RUTA_IMAGENES_PROCESADAS_DIR, exist_ok=True)

# Montar la carpeta 'static' para que las imágenes sean accesibles desde la URL /static
app.mount("/static", StaticFiles(directory=RUTA_IMAGENES_PROCESADAS_DIR), name="static")


# --- LÓGICA DE LA APLICACIÓN (Tu función InsertBB, ahora mejorada) ---
def decorar_imagen(nombre_archivo: str, bb: list = [20, 20, 150, 150], color: tuple = (0, 255, 0)):
    """
    Abre una imagen desde la carpeta de origen, le dibuja un cuadro,
    la guarda en la carpeta 'static' y devuelve la URL pública.
    """
    ruta_origen = os.path.join(RUTA_MAPAS_ORIGEN, nombre_archivo)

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

    # Devuelve la URL pública, no la ruta del disco
    return f"/static/{nombre_archivo}"


# --- ENDPOINTS (Las URLs que el usuario puede visitar) ---
@app.get("/")
def leer_raiz():
    """Endpoint principal que lista los mapas disponibles para procesar."""
    try:
        nombres_mapas = os.listdir(RUTA_MAPAS_ORIGEN)
        mapas_png = [m for m in nombres_mapas if m.endswith(".png")]
        return {
            "mensaje": "Bienvenido al Visor de Tormentas",
            "instrucciones": "Para ver un mapa con un recuadro, visita la URL /ver/{nombre_del_mapa.png}",
            "mapas_disponibles": mapas_png
        }
    except FileNotFoundError:
        return {"mensaje": "La carpeta de mapas generados aún no existe. Ejecuta el monitoreo primero."}

@app.get("/ver/{nombre_mapa}")
def obtener_mapa_decorado(nombre_mapa: str, q: Union[str, None] = None):
    """
    Toma el nombre de un mapa, lo decora y devuelve la ruta a la nueva imagen.
    """
    print(f"Petición recibida para decorar el mapa: {nombre_mapa}")
    nueva_url = decorar_imagen(nombre_mapa)
    if not nueva_url:
        raise HTTPException(status_code=404, detail="El mapa solicitado no fue encontrado.")

    return {"mapa_original": nombre_mapa, "url_mapa_decorado": nueva_url, "q": q}


# --- PUNTO DE ENTRADA PARA EJECUTAR EL SERVIDOR ---
if __name__ == "__main__":
    print(f"Para iniciar el servidor, ejecuta en la terminal:")
    print(f"uvicorn web_server:app --reload --port 8000")
    # Este comando inicia el servidor. Lo ejecutaremos manualmente en la terminal.```v