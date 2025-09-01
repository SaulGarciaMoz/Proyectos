import pandas as pd
import requests
from urllib.parse import quote  

# API de Google Maps
API_KEY = ''

# Coordenadas de la planta de producción (origen y destino)
origen = XXXX
destino = origen  # El repartidor regresa a la planta después de la última entrega

# Leer el archivo CSV 
try:
    df = pd.read_csv('.csv', encoding='latin-1', header=1)
except UnicodeDecodeError:
    # Si latin-1 no funciona, prueba con ISO-8859-1
    df = pd.read_csv('.csv', encoding='ISO-8859-1', header=1)

# Limpiar nombres de columnas (eliminar espacios y convertir a minúsculas)
df.columns = df.columns.str.strip().str.lower()

# Verifica las columnas disponibles
print("Columnas disponibles:", df.columns)

# Filtrar las direcciones por vuelta
primera_vuelta = df[df['vuelta'] == 1]['dirección'].tolist()
segunda_vuelta = df[df['vuelta'] == 2]['dirección'].tolist()
tercera_vuelta = df[df['vuelta'] == 3]['dirección'].tolist()

# Función para dividir las direcciones entre los conductores
def dividir_direcciones_entre_conductores(direcciones, num_conductores=3):
    divisiones = []
    for i in range(num_conductores):
        divisiones.append(direcciones[i::num_conductores])
    return divisiones

# Dividir las direcciones entre los 3 conductores en cada vuelta
primera_vuelta_conductores = dividir_direcciones_entre_conductores(primera_vuelta)
segunda_vuelta_conductores = dividir_direcciones_entre_conductores(segunda_vuelta)
tercera_vuelta_conductores = dividir_direcciones_entre_conductores(tercera_vuelta)

# calcular la ruta optimizada 
def calcular_ruta_optimizada(origen, destino, waypoints):
    url = f"https://routes.googleapis.com/directions/v2:computeRoutes"
    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": API_KEY,
        "X-Goog-FieldMask": "routes.optimizedIntermediateWaypointIndex,routes.duration,routes.distanceMeters,routes.legs",
    }
    payload = {
        "origin": origen,
        "destination": destino,
        "intermediates": [{"address": wp} for wp in waypoints],
        "travelMode": "DRIVE",
        "routingPreference": "TRAFFIC_AWARE",  # Considera el tráfico en tiempo real
        "optimizeWaypointOrder": True,  # Optimiza el orden de los waypoints
    }
    response = requests.post(url, headers=headers, json=payload)
    if response.status_code == 200:
        return response.json()
    else:
        print("Error al calcular la ruta:", response.status_code, response.text)
        return None

# generar enlaces de Google Maps con waypoints optimizados
def generar_enlace_maps(origen, destino, waypoints, optimized_order):
    # Convertir las coordenadas a formato "lat,lng"
    origen_str = f"{origen['location']['latLng']['latitude']},{origen['location']['latLng']['longitude']}"
    destino_str = f"{destino['location']['latLng']['latitude']},{destino['location']['latLng']['longitude']}"

    # Ordenar los waypoints según el orden optimizado
    waypoints_optimizados = [waypoints[i] for i in optimized_order]
    # Codificar cada waypoint en formato URL
    waypoints_encoded = [quote(wp) for wp in waypoints_optimizados]
    waypoints_str = "|".join(waypoints_encoded)

    # Construir el enlace de Google Maps
    return f"https://www.google.com/maps/dir/?api=1&origin={origen_str}&destination={destino_str}&waypoints={waypoints_str}&travelmode=driving"

# Generar enlaces para cada conductor en cada vuelta
for i, waypoints in enumerate(primera_vuelta_conductores):
    ruta = calcular_ruta_optimizada(origen, destino, waypoints)
    if ruta:
        optimized_order = ruta['routes'][0]['optimizedIntermediateWaypointIndex']
        enlace = generar_enlace_maps(origen, destino, waypoints, optimized_order)
        print(f"Enlace para la 1ra vuelta, conductor {i+1}:", enlace)

for i, waypoints in enumerate(segunda_vuelta_conductores):
    ruta = calcular_ruta_optimizada(origen, destino, waypoints)
    if ruta:
        optimized_order = ruta['routes'][0]['optimizedIntermediateWaypointIndex']
        enlace = generar_enlace_maps(origen, destino, waypoints, optimized_order)
        print(f"Enlace para la 2da vuelta, conductor {i+1}:", enlace)

for i, waypoints in enumerate(tercera_vuelta_conductores):
    ruta = calcular_ruta_optimizada(origen, destino, waypoints)
    if ruta:
        optimized_order = ruta['routes'][0]['optimizedIntermediateWaypointIndex']
        enlace = generar_enlace_maps(origen, destino, waypoints, optimized_order)
        print(f"Enlace para la 3ra vuelta, conductor {i+1}:", enlace)
