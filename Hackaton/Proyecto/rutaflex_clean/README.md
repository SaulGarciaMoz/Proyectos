# RutaFlex — Sistema de Redistribución Inteligente de Transporte Público
## Saul Alberto Gracia Mozqueda · CUCEI · UDG · Sistemas Basados en Conocimiento

---

## Cómo ejecutar el proyecto

### 1. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 2. Iniciar el servidor
```bash
python app.py
```

### 3. Abrir la interfaz
Abre tu navegador en: http://localhost:5000

---

## Estructura del proyecto

```
rutaflex/
├── app.py               ← Servidor Flask · endpoints de la API
├── motor_inferencia.py  ← Motor de inferencia · reglas · base de hechos
├── rutas.py             ← Modelo del dominio · Ruta · Unidad · Terminal
├── requirements.txt     ← Dependencias Python
├── README.md            ← Este archivo
└── static/
    └── index.html       ← Interfaz visual conectada al backend
```

---

## Descripción de archivos

### rutas.py
Define las entidades del dominio:
- `Unidad`: representa un camión con su estado (disponible, redistribuida, ruta actual)
- `Ruta`: línea de transporte con su nivel de ocupación
- `Terminal`: administra la flota de unidades disponibles

### motor_inferencia.py
Núcleo del sistema basado en conocimiento:
- `BaseDeHechos`: estado actual del mundo (memoria de trabajo)
- `Regla`: estructura IF condición THEN acción con prioridad
- `MotorInferencia`: evalúa reglas con encadenamiento hacia adelante

Reglas implementadas:
1. DETECTAR_SATURACION  — clasifica rutas como críticas
2. REDISTRIBUIR_UNIDAD  — asigna unidades a rutas saturadas
3. NORMALIZAR_RUTA      — retorna unidades al normalizarse
4. ALERTA_SIN_UNIDADES  — alerta cuando no hay unidades disponibles

### app.py
Servidor Flask con los endpoints:
- GET  /          → sirve la interfaz HTML
- GET  /estado    → estado actual del sistema en JSON
- POST /actualizar → recibe valores de sliders y corre el motor
- POST /simular_hora_pico → ejecuta escenario de saturación máxima
- GET  /historial → log completo de decisiones
- POST /reset     → reinicia el sistema al estado inicial

### static/index.html
Interfaz visual que se comunica con el backend mediante fetch().
Muestra el mapa de rutas, controles de saturación, animaciones
y el log de decisiones del motor en tiempo real.
