import json
import os

# Definición de las rutas de nuestro Data Lake Local
RUTA_BRONZE = "data_lake/bronze/telemetria_raw.json"
CARPETA_SILVER = "data_lake/silver"
RUTA_SILVER = os.path.join(CARPETA_SILVER, "telemetria_filtrada.json")

# Garantizamos que la carpeta de la Capa Silver exista
os.makedirs(CARPETA_SILVER, exist_ok=True)

def procesar_datos_silver():
    print("🧠 Procesador de la Capa Silver Iniciado...")
    print("Analizando telemetría bruta en busca de anomalías críticas...\n")
    
    if not os.path.exists(RUTA_BRONZE):
        print(f"❌ Error: El archivo bruto {RUTA_BRONZE} no fue encontrado.")
        return

    registros_procesados = 0
    alertas_generadas = 0
    datos_silver = []

    # Abrimos el archivo de la Capa Bronze para lectura línea por línea
    with open(RUTA_BRONZE, "r") as archivo_bronze:
        for linea in archivo_bronze:
            if not linea.strip():
                continue
            
            # Convertimos la línea de texto de vuelta a un diccionario Python (JSON)
            registro = json.loads(linea)
            registros_procesados += 1
            
            # --- AQUI ENTRA LA REGLA DE NEGOCIO ---
            # Filtramos si el freno está sobrecalentado O si la temperatura del motor pasó los 110°C
            temperatura = registro["temperatura_motor_c"]
            freno_critico = registro["freno_sobrecalentado"]
            
            if freno_critico or temperatura > 110.0:
                # Enriquecemos el dato creando una nueva columna de Severidad del Alerta
                if freno_critico and temperatura > 110.0:
                    registro["severidad_alerta"] = "CRÍTICA_MÁXIMA"
                elif freno_critico:
                    registro["severidad_alerta"] = "FALLA_DE_FRENO"
                else:
                    registro["severidad_alerta"] = "ALERTA_TEMPERATURA"
                
                datos_silver.append(registro)
                alertas_generadas += 1

    # 💾 Salvamos los datos limpios y enriquecidos en la Capa Silver
    with open(RUTA_SILVER, "w") as archivo_silver:
        for registro_limpio in datos_silver:
            archivo_silver.write(json.dumps(registro_limpio) + "\n")

    # Resumen ejecutivo para la consola
    print("📊 --- REPORTE DE PROCESAMIENTO DATA LAKE ---")
    print(f"✅ Total de registros brutos analizados (Bronze): {registros_procesados}")
    print(f"⚠️ Incidentes críticos aislados y refinados (Silver): {alertas_generadas}")
    print(f"💾 Destino de los datos limpios: {RUTA_SILVER}")
    print("------------------------------------------------")

if __name__ == "__main__":
    procesar_datos_silver()