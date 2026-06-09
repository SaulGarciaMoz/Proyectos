# ⚕ MedDiag — Sistema de Diagnóstico Médico
## Documentación técnica completa

---

## Estructura del proyecto

```
meddiag/
│
├── main.py                  ← PUNTO DE ENTRADA · Interfaz gráfica Tkinter
│
├── db/
│   ├── __init__.py
│   ├── database.py          ← Conexión SQLite · Patrón Singleton
│   └── schema.sql           ← DDL completo + datos demo (1FN/2FN/3FN)
│
├── motor/
│   ├── __init__.py
│   └── inferencia.py        ← MOTOR DE INFERENCIA DIAGNÓSTICA ← AQUÍ
│
└── utils/
    ├── __init__.py
    ├── crud.py              ← CRUD de todas las entidades
    └── sesion.py            ← Gestión de sesión activa
```

---

## Cómo ejecutar

```bash
# Requisitos: Python 3.10+, solo librerías estándar (tkinter, sqlite3)
cd meddiag
python main.py
```

**Credenciales de demo:**
| Rol   | Email                 | Contraseña |
|-------|-----------------------|------------|
| Admin | admin@meddiag.mx      | admin123   |
| Médico| c.ramos@meddiag.mx    | medico123  |

---

## Motor de inferencia (`motor/inferencia.py`)

### Algoritmo — Sistema Basado en Reglas con Pesos

```
ENTRADA:
  signos_presentes   = [id_signo, ...]
  sintomas_presentes = [id_sintoma, ...]

PARA CADA enfermedad en catálogo:

  max_score = Σ peso_signo(signo, enfermedad)
            + Σ peso_sintoma(sintoma, enfermedad)

  score_obtenido = Σ peso  (solo signos/síntomas marcados como presentes)

  porcentaje = (score_obtenido / max_score) × 100

FILTRAR enfermedades con porcentaje < 20%
ORDENAR de mayor a menor porcentaje
RETORNAR lista con coincidencias y pruebas sugeridas
```

### Pesos de inferencia (almacenados en BD)

| Rango  | Significado                                |
|--------|--------------------------------------------|
| 0.9–1.0| Signo/síntoma altamente específico         |
| 0.7–0.8| Moderadamente específico                   |
| 0.4–0.6| Inespecífico (común en varias enfermedades)|
| < 0.4  | Débil / no discriminante                   |

### Ejemplo de inferencia

```
Paciente presenta: Fiebre (peso 0.90), Tos seca (0.80), Disnea (0.90)

Neumonía:
  max_score = 0.90+0.60+0.50+0.80 + 0.80+0.90+0.60+0.70 = 5.80
  obtenido  = 0.90 (fiebre) + 0.80 (tos seca) + 0.90 (disnea) = 2.60
  score     = 2.60/5.80 = 44.8% ← aparece en resultados

COVID-19:
  max_score = 0.88+0.60+0.85 + 0.80+0.88+0.85+0.70 = 5.56
  obtenido  = 0.88 + 0.80 + 0.88 = 2.56
  score     = 2.56/5.56 = 46.0%
```

---

## Base de datos — Tablas (3FN)

### Tablas principales

| Tabla              | Descripción                         |
|--------------------|-------------------------------------|
| usuario            | Todos los usuarios del sistema      |
| medico             | Extensión de usuario con cedula     |
| paciente           | Pacientes registrados por médico    |
| enfermedad         | Catálogo de enfermedades CIE-10     |
| signo              | Catálogo de signos vitales          |
| sintoma            | Catálogo de síntomas                |
| prueba_laboratorio | Pruebas diagnósticas disponibles    |
| diagnostico        | Diagnósticos confirmados            |
| tratamiento        | Tratamientos por diagnóstico        |
| historial_medico   | Historial cronológico por paciente  |

### Tablas de relación (N:M) con peso de inferencia

| Tabla                | Relación                      | Atributo propio  |
|----------------------|-------------------------------|------------------|
| signo_enfermedad     | signo ↔ enfermedad            | peso_inferencia  |
| sintoma_enfermedad   | sintoma ↔ enfermedad          | peso_inferencia  |
| prueba_enfermedad    | prueba_laboratorio ↔ enfermedad| resultado_esperado|

### Tablas auxiliares (3FN — eliminan dependencias transitivas)

| Tabla               | Justificación                                    |
|---------------------|--------------------------------------------------|
| especialidad        | nombre_especialidad dependía de código, no de id_medico |
| categoria_enfermedad| categoría dependía de id_categoría, no de id_enfermedad |
| medicamento         | principio_activo dependía del nombre del medicamento    |

---

## Normalización aplicada

### 1FN — Atomicidad
- Signos, síntomas y pruebas que estaban como listas de texto → tablas independientes
- Tratamientos que estaban en campo multi-valor → tabla TRATAMIENTO separada
- Datos de médico mezclados con usuario → separados en USUARIO y MEDICO

### 2FN — Sin dependencias parciales
- En tablas de relación (PK compuesta): solo se guarda el atributo propio de la relación
- nombre_signo se eliminó de SIGNO_ENFERMEDAD → queda solo en SIGNO
- nombre_prueba se eliminó de PRUEBA_ENFERMEDAD → queda solo en PRUEBA_LABORATORIO

### 3FN — Sin dependencias transitivas
- MEDICO: especialidad separada a tabla ESPECIALIDAD
- PACIENTE: localización separada a tabla CODIGO_POSTAL (extensión futura)
- ENFERMEDAD: categoría a CATEGORIA_ENFERMEDAD
- TRATAMIENTO: medicamento a tabla MEDICAMENTO con principio_activo

---

## Roles y funciones

### Administrador
- CRUD Usuarios (crear médicos y admins)
- CRUD Médicos (asignar especialidad, cédula)
- CRUD Enfermedades (con signos, síntomas y pesos)
- CRUD Signos
- CRUD Síntomas

### Médico
- Panel de inicio con resumen del día
- CRUD Pacientes (solo los propios)
- Motor de inferencia diagnóstica
- Registro y confirmación de diagnósticos
- Historial médico por paciente
- Gráfica de seguimiento

---

## Metodología: Scrum (adaptada)

| Sprint | Entregable                                      |
|--------|-------------------------------------------------|
| 1      | BD normalizada + CRUD básico                    |
| 2      | Autenticación + roles + interfaz gráfica base   |
| 3      | Motor de inferencia + catálogos de signos/síntomas |
| 4      | Historial médico + gráfica de seguimiento       |
| 5      | Pruebas, ajuste de pesos, datos demo            |

---

## Tecnologías

- **Lenguaje**: Python 3.10+
- **Interfaz**: Tkinter (stdlib — sin instalación extra)
- **Base de datos**: SQLite3 (stdlib — sin instalación extra)
- **Motor de inferencia**: Sistema Basado en Reglas con pesos ponderados
- **Instalación extra requerida**: Ninguna
