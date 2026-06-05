import json
import os

# Rutas del Data Lake
RUTA_SILVER = "data_lake/silver/telemetria_filtrada.json"
CARPETA_GOLD = "data_lake/gold"
RUTA_GOLD_REPORTE = os.path.join(CARPETA_GOLD, "kpis_mantenimiento.json")

# Asegurar que la carpeta Gold exista
os.makedirs(CARPETA_GOLD, exist_ok=True)

def generar_capa_gold():
    print("🥇 Procesador de la Capa Gold Activo...")
    print("Calculando KPIs estratégicos para la gerencia...\n")
    
    if not os.path.exists(RUTA_SILVER):
        print(f"❌ Error: No se encontró la capa Silver en {RUTA_SILVER}")
        return

    # Diccionario para acumular las alertas por cada camión
    resumen_camiones = {}
    total_alertas = 0

    with open(RUTA_SILVER, "r") as archivo_silver:
        for linea in archivo_silver:
            if not linea.strip():
                continue
            
            registro = json.loads(linea)
            camion = registro["camion_id"]
            severidad = registro["severidad_alerta"]
            total_alertas += 1
            
            # Si el camión no está en el mapa, lo inicializamos
            if camion not in resumen_camiones:
                resumen_camiones[camion] = {
                    "total_incidencias": 0,
                    "tipos_alerta": {}
                }
            
            # Sumamos la incidencia general
            resumen_camiones[camion]["total_incidencias"] += 1
            
            # Clasificamos y sumamos por tipo de alerta específica
            if severidad not in resumen_camiones[camion]["tipos_alerta"]:
                resumen_camiones[camion]["tipos_alerta"][severidad] = 0
            resumen_camiones[camion]["tipos_alerta"][severidad] += 1

    # Estructuramos el JSON final de la capa Gold
    reporte_ejecutivo = {
        "meta_data": {
            "descripcion": "KPIs de Criticidad de Flota Pesada",
            "origen": "Data Lake Silver - Telemetría Filtrada",
            "total_alertas_analizadas": total_alertas
        },
        "resumen_flota": resumen_camiones
    }

    # 💾 Guardamos los KPIs refinados en la Capa Gold
    with open(RUTA_GOLD_REPORTE, "w") as archivo_gold:
        json.dump(reporte_ejecutivo, archivo_gold, indent=4, ensure_ascii=False)

    # Mostramos el resultado final elegante por consola
    print("🏆 ======= CUADRO DE MANDO - CAPA GOLD =======")
    for camion, info in resumen_camiones.items():
        print(f"🚛 {camion}:")
        print(f"   ⚠️ Total Alertas: {info['total_incidencias']}")
        for tipo, cant in info["tipos_alerta"].items():
            print(f"      -> {tipo}: {cant}")
    print("==============================================")
    print(f"💾 Reporte Gold guardado con éxito en: {RUTA_GOLD_REPORTE}")

if __name__ == "__main__":
    generar_capa_gold()