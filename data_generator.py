import os
import json
from tropycal import realtime
from datetime import datetime
import matplotlib.pyplot as plt

# --------------------------------------------------------------------------
# ESTAS SON LAS FUNCIONES AUXILIARES DE TU CELDA 6 (para guardar JSONs)
# ------------------------------------- -------------------------------------
def save_realtime_storm_json(storm, filename):
    data = {
        "id": storm.id, "name": storm.name, "year": storm.year, "basin": storm.basin,
        "invest": storm.invest, "ace": storm.ace, "realtime": storm.realtime, "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "history": []
    }
    for i in range(len(storm.time)):
        entry = {
            "time": str(storm.time[i]), "lat": float(storm.lat[i]), "lon": float(storm.lon[i]),
            "vmax": int(storm.vmax[i]),
            "mslp": int(storm.mslp[i]) if storm.mslp[i] is not None else None,
            "type": storm.type[i]
        }
        data["history"].append(entry)
    try:
        forecast = storm.get_forecast_realtime()
        forecast_data = {
            "init": str(forecast["init"]), "fhr": forecast["fhr"],
            "lat": [float(x) for x in forecast["lat"]], "lon": [float(x) for x in forecast["lon"]],
            "vmax": forecast["vmax"],
            "mslp": [None if x is None else int(x) for x in forecast["mslp"]],
            "type": forecast["type"]
        }
        data["forecast"] = forecast_data
    except:
        data["forecast"] = None
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)
    print(f" Datos JSON guardados en {os.path.basename(filename)}")

def save_invest_json(invest, filename):
    data = {
        "id": invest.id, "name": invest.name, "invest": invest.invest,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "realtime_formation_prob": invest.get_realtime_formation_prob()
    }
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)
    print(f" Datos del invest guardados en {os.path.basename(filename)}")

# --------------------------------------------------------------------------
# ESTA ES LA FUNCIÓN PRINCIPAL QUE ORQUESTA TODA LA LÓGICA DE TU NOTEBOOK
# --------------------------------------------------------------------------
def generar_datos_tormentas(ruta_mapas, ruta_info):
    """
    Se conecta a Tropycal, busca tormentas activas en el Atlántico y Pacífico Este,
    y guarda sus mapas e información JSON en las rutas especificadas.
    """
    print("Iniciando la generación de datos de tormentas...")

    try:
        realtime_obj = realtime.Realtime()
    except Exception as e:
        print(f" Error al inicializar Tropycal: {e}")
        return

    # Mostrar todas las tormentas activas
    tormentas_activas_ids = realtime_obj.list_active_storms(basin='north_atlantic') + \
                             realtime_obj.list_active_storms(basin='east_pacific')

    if not tormentas_activas_ids:
        print(" No hay tormentas activas en este momento.")
        return

    print(" Tormentas activas encontradas:\n")
    for storm_id in tormentas_activas_ids:
        try:
            storm = realtime_obj.get_storm(storm_id)
            print(f"- {storm.name} ({storm.id})")
        except Exception as e:
            print(f"- No se pudo obtener información para {storm_id}: {e}")

    # Procesamiento de cada tormenta
    for storm_id in tormentas_activas_ids:
        try:
            storm = realtime_obj.get_storm(storm_id)
            storm_name = storm.name
            print(f"\n Procesando tormenta: {storm_name} ({storm_id})")

            # Crear nombres de archivo usando os.path.join para compatibilidad
            forecast_path = os.path.join(ruta_mapas, f'Forecast_{storm_id}.png')
            models_path = os.path.join(ruta_mapas, f'Modelos_{storm_id}.png')
            json_path = os.path.join(ruta_info, f'Info_{storm_id}.json')

            if not storm.invest:
                try:
                    storm.plot_forecast_realtime(save_path=forecast_path)
                    print(f" Mapa Forecast guardado en {os.path.basename(forecast_path)}")
                except Exception as e:
                    print(f" No se pudo generar forecast para {storm_name}: {e}")

                try:
                    ax = storm.plot_models_wind()
                    plt.savefig(models_path, dpi=150, bbox_inches='tight')
                    plt.close()
                    print(f" Mapa de Modelos guardado en {os.path.basename(models_path)}")
                except Exception as e:
                    print(f" No se pudo generar modelos para {storm_name}: {e}")
            else:
                print(f" Invest detectado: {storm_name}, solo guardando información JSON")

            # Guardar info en JSON (siempre)
            if storm.invest:
                save_invest_json(storm, json_path)
            else:
                save_realtime_storm_json(storm, json_path)

        except Exception as e:
            print(f" Error fatal procesando {storm_id}: {e}")

    print("\Generación de datos completada.")