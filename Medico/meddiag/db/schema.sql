-- ============================================================
-- SISTEMA DE DIAGNÓSTICO MÉDICO
-- Base de datos: meddiag.db (SQLite)
-- Normalización: 1FN, 2FN, 3FN aplicadas
-- ============================================================

PRAGMA foreign_keys = ON;

-- ============================================================
-- TABLAS AUXILIARES (3FN - eliminan dependencias transitivas)
-- ============================================================

CREATE TABLE IF NOT EXISTS especialidad (
    id_especialidad INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre          TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS categoria_enfermedad (
    id_categoria INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre       TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS medicamento (
    id_medicamento  INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre          TEXT NOT NULL,
    principio_activo TEXT NOT NULL,
    presentacion    TEXT
);

-- ============================================================
-- USUARIOS Y MÉDICOS
-- ============================================================

CREATE TABLE IF NOT EXISTS usuario (
    id_usuario      INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre          TEXT NOT NULL,
    apellido        TEXT NOT NULL,
    email           TEXT NOT NULL UNIQUE,
    password_hash   TEXT NOT NULL,
    rol             TEXT NOT NULL CHECK(rol IN ('admin','medico')),
    fecha_registro  TEXT DEFAULT (date('now')),
    activo          INTEGER DEFAULT 1
);

CREATE TABLE IF NOT EXISTS medico (
    id_medico           INTEGER PRIMARY KEY AUTOINCREMENT,
    id_usuario          INTEGER NOT NULL UNIQUE,
    cedula_profesional  TEXT NOT NULL UNIQUE,
    id_especialidad     INTEGER NOT NULL,
    telefono            TEXT,
    FOREIGN KEY (id_usuario)      REFERENCES usuario(id_usuario),
    FOREIGN KEY (id_especialidad) REFERENCES especialidad(id_especialidad)
);

-- ============================================================
-- PACIENTES
-- ============================================================

CREATE TABLE IF NOT EXISTS paciente (
    id_paciente         INTEGER PRIMARY KEY AUTOINCREMENT,
    id_medico_creador   INTEGER NOT NULL,
    nombre              TEXT NOT NULL,
    apellido            TEXT NOT NULL,
    fecha_nacimiento    TEXT NOT NULL,
    sexo                TEXT CHECK(sexo IN ('M','F','Otro')),
    curp                TEXT UNIQUE,
    telefono            TEXT,
    email               TEXT,
    fecha_registro      TEXT DEFAULT (date('now')),
    FOREIGN KEY (id_medico_creador) REFERENCES medico(id_medico)
);

-- ============================================================
-- CATÁLOGOS DE SIGNOS, SÍNTOMAS Y PRUEBAS (1FN aplicada)
-- ============================================================

CREATE TABLE IF NOT EXISTS signo (
    id_signo        INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre          TEXT NOT NULL UNIQUE,
    descripcion     TEXT,
    unidad_medida   TEXT
);

CREATE TABLE IF NOT EXISTS sintoma (
    id_sintoma  INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre      TEXT NOT NULL UNIQUE,
    descripcion TEXT
);

CREATE TABLE IF NOT EXISTS prueba_laboratorio (
    id_prueba           INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre              TEXT NOT NULL UNIQUE,
    descripcion         TEXT,
    valores_referencia  TEXT
);

-- ============================================================
-- ENFERMEDADES
-- ============================================================

CREATE TABLE IF NOT EXISTS enfermedad (
    id_enfermedad       INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre              TEXT NOT NULL UNIQUE,
    descripcion         TEXT,
    codigo_cie10        TEXT UNIQUE,
    id_categoria        INTEGER,
    id_usuario_registro INTEGER,
    fecha_registro      TEXT DEFAULT (date('now')),
    FOREIGN KEY (id_categoria)        REFERENCES categoria_enfermedad(id_categoria),
    FOREIGN KEY (id_usuario_registro) REFERENCES usuario(id_usuario)
);

-- ============================================================
-- TABLAS DE RELACIÓN N:M (2FN - solo atributos propios)
-- ============================================================

-- Peso de inferencia: qué tan fuerte es la asociación
CREATE TABLE IF NOT EXISTS signo_enfermedad (
    id_enfermedad    INTEGER NOT NULL,
    id_signo         INTEGER NOT NULL,
    peso_inferencia  REAL NOT NULL DEFAULT 1.0 CHECK(peso_inferencia BETWEEN 0 AND 1),
    PRIMARY KEY (id_enfermedad, id_signo),
    FOREIGN KEY (id_enfermedad) REFERENCES enfermedad(id_enfermedad),
    FOREIGN KEY (id_signo)      REFERENCES signo(id_signo)
);

CREATE TABLE IF NOT EXISTS sintoma_enfermedad (
    id_enfermedad    INTEGER NOT NULL,
    id_sintoma       INTEGER NOT NULL,
    peso_inferencia  REAL NOT NULL DEFAULT 1.0 CHECK(peso_inferencia BETWEEN 0 AND 1),
    PRIMARY KEY (id_enfermedad, id_sintoma),
    FOREIGN KEY (id_enfermedad) REFERENCES enfermedad(id_enfermedad),
    FOREIGN KEY (id_sintoma)    REFERENCES sintoma(id_sintoma)
);

CREATE TABLE IF NOT EXISTS prueba_enfermedad (
    id_enfermedad       INTEGER NOT NULL,
    id_prueba           INTEGER NOT NULL,
    resultado_esperado  TEXT,
    PRIMARY KEY (id_enfermedad, id_prueba),
    FOREIGN KEY (id_enfermedad) REFERENCES enfermedad(id_enfermedad),
    FOREIGN KEY (id_prueba)     REFERENCES prueba_laboratorio(id_prueba)
);

-- ============================================================
-- DIAGNÓSTICOS Y TRATAMIENTOS
-- ============================================================

CREATE TABLE IF NOT EXISTS diagnostico (
    id_diagnostico  INTEGER PRIMARY KEY AUTOINCREMENT,
    id_paciente     INTEGER NOT NULL,
    id_medico       INTEGER NOT NULL,
    id_enfermedad   INTEGER NOT NULL,
    fecha           TEXT DEFAULT (date('now')),
    observaciones   TEXT,
    estado          TEXT DEFAULT 'activo' CHECK(estado IN ('activo','resuelto','seguimiento','cancelado')),
    FOREIGN KEY (id_paciente)   REFERENCES paciente(id_paciente),
    FOREIGN KEY (id_medico)     REFERENCES medico(id_medico),
    FOREIGN KEY (id_enfermedad) REFERENCES enfermedad(id_enfermedad)
);

CREATE TABLE IF NOT EXISTS tratamiento (
    id_tratamiento  INTEGER PRIMARY KEY AUTOINCREMENT,
    id_diagnostico  INTEGER NOT NULL,
    id_medicamento  INTEGER NOT NULL,
    dosis           TEXT NOT NULL,
    frecuencia      TEXT NOT NULL,
    fecha_inicio    TEXT,
    fecha_fin       TEXT,
    indicaciones    TEXT,
    FOREIGN KEY (id_diagnostico) REFERENCES diagnostico(id_diagnostico),
    FOREIGN KEY (id_medicamento) REFERENCES medicamento(id_medicamento)
);

-- ============================================================
-- HISTORIAL MÉDICO
-- ============================================================

CREATE TABLE IF NOT EXISTS historial_medico (
    id_historial    INTEGER PRIMARY KEY AUTOINCREMENT,
    id_paciente     INTEGER NOT NULL,
    id_diagnostico  INTEGER,
    fecha_evento    TEXT DEFAULT (date('now')),
    descripcion     TEXT NOT NULL,
    tipo_evento     TEXT CHECK(tipo_evento IN ('diagnostico','tratamiento','seguimiento','alta','ingreso')),
    FOREIGN KEY (id_paciente)    REFERENCES paciente(id_paciente),
    FOREIGN KEY (id_diagnostico) REFERENCES diagnostico(id_diagnostico)
);

-- ============================================================
-- DATOS INICIALES DE DEMOSTRACIÓN
-- ============================================================

INSERT OR IGNORE INTO especialidad(nombre) VALUES
('Medicina General'),('Cardiología'),('Neumología'),('Neurología'),('Infectología');

INSERT OR IGNORE INTO categoria_enfermedad(nombre) VALUES
('Respiratoria'),('Cardiovascular'),('Neurológica'),('Infecciosa'),('Metabólica');

INSERT OR IGNORE INTO medicamento(nombre, principio_activo, presentacion) VALUES
('Amoxicilina 500mg','Amoxicilina','Cápsula'),
('Losartán 50mg','Losartán potásico','Tableta'),
('Metformina 850mg','Metformina HCl','Tableta'),
('Paracetamol 500mg','Paracetamol','Tableta'),
('Ibuprofeno 400mg','Ibuprofeno','Tableta'),
('Azitromicina 500mg','Azitromicina','Tableta'),
('Oseltamivir 75mg','Oseltamivir','Cápsula');

-- Usuario admin (password: admin123)
INSERT OR IGNORE INTO usuario(nombre,apellido,email,password_hash,rol) VALUES
('Admin','Sistema','admin@meddiag.mx','240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9','admin');

-- Usuario médico demo (password: medico123)
INSERT OR IGNORE INTO usuario(nombre,apellido,email,password_hash,rol) VALUES
('Carlos','Ramos','c.ramos@meddiag.mx','673ab82a6530ee3bd9b04ee72a4d66afa7fa059aedc685cf44e35d29d90ebafa','medico');

INSERT OR IGNORE INTO medico(id_usuario,cedula_profesional,id_especialidad,telefono) VALUES
(2,'CED-001234',1,'3312345678');

-- Enfermedades con códigos CIE-10
INSERT OR IGNORE INTO enfermedad(nombre,descripcion,codigo_cie10,id_categoria,id_usuario_registro) VALUES
('Neumonía bacteriana','Infección bacteriana del parénquima pulmonar','J18',1,1),
('Influenza','Infección viral respiratoria aguda','J11',1,1),
('COVID-19','Enfermedad por coronavirus SARS-CoV-2','U07.1',4,1),
('Hipertensión arterial','Presión arterial sistémica elevada','I10',2,1),
('Diabetes tipo 2','Trastorno metabólico de glucosa','E11',5,1),
('Migraña','Cefalea episódica o crónica','G43',3,1),
('Faringitis aguda','Inflamación de la faringe','J02',1,1),
('Anemia','Reducción de hemoglobina en sangre','D64',5,1);

-- Signos
INSERT OR IGNORE INTO signo(nombre,descripcion,unidad_medida) VALUES
('Fiebre','Temperatura corporal > 38°C','°C'),
('Taquicardia','Frecuencia cardíaca > 100 lpm','lpm'),
('Hipotensión','Presión arterial < 90/60 mmHg','mmHg'),
('Saturación O2 baja','SpO2 < 94%','%'),
('Hipertensión','Presión arterial > 140/90 mmHg','mmHg'),
('Glucosa elevada','Glucosa en ayuno > 126 mg/dL','mg/dL'),
('Palidez','Coloración pálida de piel y mucosas',NULL),
('Rigidez nucal','Resistencia a la flexión del cuello',NULL);

-- Síntomas
INSERT OR IGNORE INTO sintoma(nombre,descripcion) VALUES
('Tos seca','Tos sin expectoración'),
('Disnea','Dificultad para respirar'),
('Dolor de cabeza','Cefalea de intensidad variable'),
('Náuseas','Sensación de malestar gástrico'),
('Fatiga','Cansancio generalizado'),
('Fiebre subjetiva','Sensación de alza térmica referida'),
('Mialgia','Dolor muscular generalizado'),
('Odinofagia','Dolor al deglutir'),
('Poliuria','Aumento en frecuencia urinaria'),
('Polidipsia','Sed excesiva'),
('Fotofobia','Sensibilidad a la luz'),
('Tos productiva','Tos con expectoración');

-- Asociaciones signo-enfermedad con pesos
INSERT OR IGNORE INTO signo_enfermedad(id_enfermedad,id_signo,peso_inferencia) VALUES
(1,1,0.90),(1,2,0.60),(1,3,0.50),(1,4,0.80),  -- Neumonía
(2,1,0.85),(2,2,0.55),                          -- Influenza
(3,1,0.88),(3,2,0.60),(3,4,0.85),              -- COVID-19
(4,5,0.95),                                     -- Hipertensión
(5,6,0.90),(5,7,0.50),                          -- Diabetes
(8,7,0.85);                                     -- Anemia

-- Asociaciones síntoma-enfermedad con pesos
INSERT OR IGNORE INTO sintoma_enfermedad(id_enfermedad,id_sintoma,peso_inferencia) VALUES
(1,1,0.80),(1,2,0.90),(1,5,0.60),(1,12,0.70), -- Neumonía
(2,1,0.75),(2,5,0.80),(2,7,0.85),(2,6,0.70),  -- Influenza
(3,1,0.80),(3,2,0.88),(3,5,0.85),(3,7,0.70),  -- COVID-19
(4,4,0.40),(4,3,0.30),                          -- Hipertensión
(5,9,0.90),(5,10,0.85),(5,5,0.60),             -- Diabetes
(6,3,0.95),(6,11,0.80),(6,4,0.60),             -- Migraña
(7,8,0.90),(7,1,0.70),(7,6,0.65),              -- Faringitis
(8,5,0.80),(8,3,0.50);                          -- Anemia

-- Pruebas de laboratorio
INSERT OR IGNORE INTO prueba_laboratorio(nombre,descripcion,valores_referencia) VALUES
('Biometría hemática','Conteo completo de células sanguíneas','Hgb: 12-17 g/dL'),
('Química sanguínea','Glucosa, urea, creatinina','Glucosa: 70-100 mg/dL'),
('Rx tórax','Radiografía de tórax PA y lateral','Sin infiltrados'),
('PCR COVID-19','Prueba molecular SARS-CoV-2','Negativo'),
('Cultivo faríngeo','Identificación de patógenos faríngeos','Sin crecimiento'),
('Hemocultivo','Cultivo de muestra sanguínea','Sin crecimiento'),
('Glucosa en ayuno','Glucosa plasmática en ayuno','70-100 mg/dL'),
('Hemoglobina glucosilada','HbA1c','< 5.7%');

INSERT OR IGNORE INTO prueba_enfermedad(id_enfermedad,id_prueba,resultado_esperado) VALUES
(1,1,'Leucocitosis > 11,000'),(1,3,'Infiltrado pulmonar'),(1,6,'Positivo en neumonía grave'),
(2,1,'Leucopenia'),(2,4,'Negativo — descarta COVID'),
(3,4,'Positivo'),(3,3,'Vidrio despulido bilateral'),
(4,2,'Función renal alterada posible'),
(5,7,'> 126 mg/dL en 2 ocasiones'),(5,8,'> 6.5%'),
(7,5,'Streptococcus A posible'),
(8,1,'Hgb < 12 g/dL');
