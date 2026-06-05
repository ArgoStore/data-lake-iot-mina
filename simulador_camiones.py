import json
import time
import random
import datetime
import os

CAMIONES = [
    "CAM-CAT-797F-01",
    "CAM-CAT-797F-02",
    "CAM-KOMATSU-980E-01",
    "CAM-KOMATSU-980E-02"
]

# Creamos una carpeta para que actúe como nuestro Data Lake Local
CARPETA_RAW = "data_lake/bronze"
os.makedirs(CARPETA_RAW, exist_ok=True)
ARCHIVO_DATA_LAKE = os.path.join(CARPETA_RAW, "telemetria_raw.json")

def generar_datos_sensores():
    print("🚀 Simulador IoT con Almacenamiento en Data Lake Activo...")
    print(f"Guardando datos crudos en: {ARCHIVO_DATA_LAKE}")
    print("Deja correr el script unos 15 o 20 segundos y luego lo detienes con 'Ctrl + C'.\n")
    
    while True:
        for camion in CAMIONES:
            temperatura = round(random.uniform(85.0, 115.0), 2)
            presion_llantas = round(random.uniform(110.0, 130.0), 2)
            carga = round(random.uniform(350.0, 400.0), 2)
            alerta_frenos = random.choices([True, False], weights=[0.08, 0.92])[0] # 8% prob de falla
            
            payload = {
                "timestamp": datetime.datetime.now().isoformat(),
                "camion_id": camion,
                "temperatura_motor_c": temperatura,
                "presion_llantas_psi": presion_llantas,
                "carga_util_toneladas": carga,
                "freno_sobrecalentado": alerta_frenos,
                "ubicacion": "Tajo_Abierto_Zona_Norte"
            }
            
            # 💾 SIMULACIÓN DE INGESTA: Guardamos la línea en nuestro archivo local (formato JSON Lines)
            with open(ARCHIVO_DATA_LAKE, "a") as f:
                f.write(json.dumps(payload) + "\n")
                
            print(f"📡 [INGESTADO] {camion} -> Temp: {temperatura}°C | Freno Crítico: {alerta_frenos}")
            
        time.sleep(3)

if __name__ == "__main__":
    try:
        generar_datos_sensores()
    except KeyboardInterrupt:
        print("\n🛑 Ingesta pausada. Los datos quedaron guardados a salvo en el Data Lake.")