import json
import os
import sqlite3

# Definición de rutas del Data Lake y la Base de Datos
RUTA_SILVER = "data_lake/silver/telemetria_filtrada.json"
CARPETA_GOLD = "data_lake/gold"
RUTA_BASE_DATOS = os.path.join(CARPETA_GOLD, "analytics_mina.db")

# Nos aseguramos de que la carpeta Gold exista para guardar la DB
os.makedirs(CARPETA_GOLD, exist_ok=True)

def ejecutar_pipeline_sql():
    print("🗄️ Iniciando Pipeline de Persistencia en SQL...")
    
    if not os.path.exists(RUTA_SILVER):
        print(f"❌ Error: No se encontró el archivo Silver en {RUTA_SILVER}")
        return

    # 1. Conexión a la Base de Datos (Se crea el archivo si no existe)
    conexion = sqlite3.connect(RUTA_BASE_DATOS)
    cursor = conexion.cursor()
    
    # 2. Creación de la Tabla para la Capa Silver
    # Limpiamos la tabla anterior para evitar duplicar datos en cada prueba
    cursor.execute("DROP TABLE IF EXISTS alertas_mantenimiento;")
    
    cursor.execute("""
        CREATE TABLE alertas_mantenimiento (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            camion_id TEXT,
            temperatura_motor_c REAL,
            freno_sobrecalentado BOOLEAN,
            severidad_alerta TEXT
        );
    """)
    print("✅ Tabla 'alertas_mantenimiento' creada con éxito en la base de datos.")

    # 3. Lectura de la Capa Silver (JSON) e Inserción en SQL (DML)
    registros_insertados = 0
    with open(RUTA_SILVER, "r") as archivo_silver:
        for linea in archivo_silver:
            if not linea.strip():
                continue
            reg = json.loads(linea)
            
            # Insertar registro por registro en la base de datos
            cursor.execute("""
                INSERT INTO alertas_mantenimiento (
                    timestamp, camion_id, temperatura_motor_c, freno_sobrecalentado, severidad_alerta
                ) VALUES (?, ?, ?, ?, ?);
            """, (
                reg["timestamp"], 
                reg["camion_id"], 
                reg["temperatura_motor_c"], 
                reg["freno_sobrecalentado"], 
                reg["severidad_alerta"]
            ))
            registros_insertados += 1
            
    # Guardamos los cambios en la DB
    conexion.commit()
    print(f"💾 Se migraron exitosamente {registros_insertados} registros a la base de datos SQL.")

    # 4. CREACIÓN DE LA CAPA GOLD MEDIANTE UNA VISTA SQL (El toque maestro)
    # Una Vista calcula los KPIs en tiempo real cada vez que alguien la consulta.
    cursor.execute("DROP VIEW IF EXISTS v_kpis_mantenimiento_gold;")
    
    cursor.execute("""
        CREATE VIEW v_kpis_mantenimiento_gold AS
        SELECT 
            camion_id,
            COUNT(*) AS total_alertas,
            SUM(CASE WHEN severidad_alerta = 'ALERTA_TEMPERATURA' THEN 1 ELSE 0 END) AS alertas_temperatura,
            SUM(CASE WHEN severidad_alerta = 'FALLA_DE_FRENO' THEN 1 ELSE 0 END) AS fallas_freno,
            SUM(CASE WHEN severidad_alerta = 'CRÍTICA_MÁXIMA' THEN 1 ELSE 0 END) AS criticas_maximas
        FROM alertas_mantenimiento
        GROUP BY camion_id
        ORDER BY total_alertas DESC;
    """)
    print("🥇 Vista Analítica 'v_kpis_mantenimiento_gold' (Capa Gold) desplegada.")

    # 5. Consulta de validación (Simulamos lo que haría un analista de Power BI)
    print("\n🏆 ======= REPORTE EXTRAÍDO DIRECTAMENTE DE SQL (CAPA GOLD) =======")
    cursor.execute("SELECT * FROM v_kpis_mantenimiento_gold;")
    filas = cursor.fetchall()
    
    for fila in filas:
        print(f"🚛 Camión: {fila[0]}")
        print(f"   ⚠️ Total Alertas: {fila[1]}")
        print(f"      -> 🔥 Temp: {fila[2]} | 🛑 Frenos: {fila[3]} | 🚨 Críticas Máx: {fila[4]}")
    print("===================================================================\n")

    # Cerramos conexiones de manera limpia
    conexion.close()
    print(f"🚀 Proceso terminado. Archivo de Base de Datos guardado en: {RUTA_BASE_DATOS}")

if __name__ == "__main__":
    ejecutar_pipeline_sql()