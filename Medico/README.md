# ⚕ MedDiag — Sistema de Diagnóstico Médico

![Python](https://img.shields.io/badge/Python-3.10%2B-3B82F6?style=flat-square&logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Tkinter](https://img.shields.io/badge/UI-Tkinter-1E293B?style=flat-square)
![Licencia](https://img.shields.io/badge/Licencia-MIT-10B981?style=flat-square)
![Sin dependencias](https://img.shields.io/badge/Dependencias_externas-Ninguna-F59E0B?style=flat-square)

Sistema de escritorio para diagnóstico médico asistido por reglas, desarrollado en Python con Tkinter y SQLite. Incluye motor de inferencia diagnóstica con pesos ponderados, gestión de pacientes, historial médico y panel de administración.

---

## Capturas de pantalla

| Login | Motor de inferencia | Panel de administración |
|:-----:|:-------------------:|:-----------------------:|
| ![Login](docs/screenshots/01_login.svg) | ![Inferencia](docs/screenshots/02_inferencia.svg) | ![Admin](docs/screenshots/03_admin_enfermedades.svg) |

---

## Características

- **Motor de inferencia** basado en reglas con pesos ponderados (0.0–1.0) por enfermedad
- **Dos roles** diferenciados: Administrador y Médico, con paneles independientes
- **50+ enfermedades** cargables desde script de demostración (`cargar_50_enfermedades.py`)
- **Historial médico** cronológico por paciente con línea de tiempo visual
- **CRUD completo** de usuarios, médicos, pacientes, enfermedades, signos y síntomas
- **Base de datos normalizada** (1FN, 2FN, 3FN) con restricciones de integridad referencial
- **Sin dependencias externas** — solo librería estándar de Python

---

## Requisitos

- **Python 3.10 o superior**
- `tkinter` (incluido en Python estándar; en Linux puede requerir instalación separada — ver abajo)
- `sqlite3` (incluido en Python estándar)

No se necesita `pip install` de ningún paquete.

### Instalación de tkinter en Linux

```bash
# Ubuntu / Debian
sudo apt-get install python3-tk

# Fedora / RHEL
sudo dnf install python3-tkinter
```

En Windows y macOS con el instalador oficial de [python.org](https://python.org), tkinter ya viene incluido.

---

## Instalación y ejecución

```bash
# 1. Clonar el repositorio
git clone https://github.com/tu-usuario/meddiag.git
cd meddiag

# 2. Ejecutar (la base de datos se crea automáticamente)
python main.py

# 3. Opcional: cargar catálogo de 50 enfermedades de demo
python cargar_50_enfermedades.py
```

La primera vez que se ejecuta, `schema.sql` inicializa la base de datos con datos de demostración automáticamente.

---

## Credenciales de demo

| Rol      | Email                  | Contraseña  |
|----------|------------------------|-------------|
| Admin    | `admin@meddiag.mx`     | `admin123`  |
| Médico   | `c.ramos@meddiag.mx`   | `medico123` |

---

## Estructura del proyecto

```
meddiag/
│
├── main.py                  ← Punto de entrada — interfaz gráfica Tkinter
│
├── db/
│   ├── __init__.py
│   ├── database.py          ← Conexión SQLite — patrón Singleton
│   ├── meddiag.db           ← Base de datos (generada al ejecutar)
│   └── schema.sql           ← DDL completo + datos demo
│
├── motor/
│   ├── __init__.py
│   └── inferencia.py        ← Motor de inferencia diagnóstica
│
├── utils/
│   ├── __init__.py
│   ├── crud.py              ← CRUD de todas las entidades
│   └── sesion.py            ← Gestión de sesión activa
│
├── cargar_50_enfermedades.py ← Script de carga masiva de datos demo
├── requirements.txt
└── .gitignore
```

---

## Motor de inferencia

### Algoritmo — Sistema Basado en Reglas con Pesos

El motor evalúa cada enfermedad del catálogo contra los signos y síntomas seleccionados por el médico:

```
score(enfermedad) = Σ peso(signo/síntoma presente)
                   ─────────────────────────────────
                   Σ peso(todos los signos/síntomas de la enfermedad)
```

Solo se muestran enfermedades con score ≥ 20%. Los resultados se ordenan de mayor a menor y se acompañan de pruebas de laboratorio sugeridas.

### Escala de pesos de inferencia

| Rango     | Significado                                |
|-----------|--------------------------------------------|
| 0.9 – 1.0 | Altamente específico (evidencia muy fuerte)|
| 0.7 – 0.8 | Moderadamente específico                   |
| 0.4 – 0.6 | Inespecífico (común en varias enfermedades)|
| < 0.4     | Débil / no discriminante                   |

---

## Base de datos

Diseño en **3FN** con tablas auxiliares para eliminar dependencias transitivas:

| Tabla                | Descripción                                   |
|----------------------|-----------------------------------------------|
| `usuario`            | Usuarios del sistema (admin / médico)         |
| `medico`             | Extensión de usuario con cédula y especialidad|
| `paciente`           | Pacientes registrados por médico              |
| `enfermedad`         | Catálogo con código CIE-10                    |
| `signo`              | Signos vitales disponibles                    |
| `sintoma`            | Síntomas disponibles                          |
| `signo_enfermedad`   | Relación N:M con `peso_inferencia`            |
| `sintoma_enfermedad` | Relación N:M con `peso_inferencia`            |
| `prueba_enfermedad`  | Pruebas sugeridas por enfermedad              |
| `diagnostico`        | Diagnósticos confirmados                      |
| `historial_medico`   | Eventos cronológicos por paciente             |

---

## Roles y funcionalidades

### Administrador
- CRUD de usuarios y médicos
- CRUD de enfermedades con asignación de signos, síntomas y pesos
- CRUD de signos y síntomas del catálogo

### Médico
- Panel de inicio con resumen del día
- CRUD de sus propios pacientes
- Motor de inferencia diagnóstica
- Registro y confirmación de diagnósticos
- Historial médico cronológico por paciente
- Gráfica de línea de tiempo de seguimiento

---

## Metodología

Proyecto desarrollado con **Scrum adaptado** en 5 sprints:

| Sprint | Entregable                                       |
|--------|--------------------------------------------------|
| 1      | BD normalizada + CRUD básico                     |
| 2      | Autenticación + roles + interfaz gráfica base    |
| 3      | Motor de inferencia + catálogos de signos/síntomas|
| 4      | Historial médico + gráfica de seguimiento        |
| 5      | Pruebas, ajuste de pesos, datos demo             |

---

## Tecnologías

| Componente     | Tecnología                              |
|----------------|-----------------------------------------|
| Lenguaje       | Python 3.10+                            |
| Interfaz       | Tkinter (stdlib)                        |
| Base de datos  | SQLite3 (stdlib)                        |
| Motor          | Sistema Basado en Reglas con pesos      |
| Extras         | Ninguno — solo librería estándar        |

---

## Licencia

MIT — libre para uso académico y personal.

---

> Proyecto universitario — Universidad de Guadalajara
