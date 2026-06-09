"""
db/cargar_50_enfermedades.py
Script para cargar las 50 enfermedades con todos sus signos,
síntomas, pesos de inferencia y pruebas de laboratorio.
Ejecutar una sola vez: python db/cargar_50_enfermedades.py
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from db.database import get_db

db = get_db()
conn = db._conn

# IDs de categorías (se leen de la BD para evitar hardcodeo)
cats = {r['nombre']: r['id_categoria']
        for r in db.fetchall('SELECT * FROM categoria_enfermedad')}
R  = cats['Respiratoria']
I  = cats['Infecciosa']
U  = cats['Urgencia respiratoria']
N  = cats['Neoplásica']
AL = cats['Alérgica']
OC = cats['Ocupacional']
GI = cats['Gastrointestinal']

print("Limpiando tablas anteriores...")
conn.executescript("""
    DELETE FROM prueba_enfermedad;
    DELETE FROM signo_enfermedad;
    DELETE FROM sintoma_enfermedad;
    DELETE FROM diagnostico;
    DELETE FROM historial_medico;
    DELETE FROM enfermedad;
    DELETE FROM sqlite_sequence WHERE name='enfermedad';
""")
conn.commit()

# ─────────────────────────────────────────────
# NUEVOS SIGNOS (los existentes tienen IDs 1-8)
# ─────────────────────────────────────────────
nuevos_signos = [
    ('Fiebre alta',         'Temperatura > 39.5°C',                     '°C'),
    ('Bradipnea',           'Frecuencia respiratoria < 12 rpm',          'rpm'),
    ('Taquipnea',           'Frecuencia respiratoria > 20 rpm',          'rpm'),
    ('Cianosis',            'Coloración azulada de piel/mucosas',        None),
    ('Sibilancias',         'Sonido agudo al auscultar pulmones',        None),
    ('Crepitaciones',       'Ruidos húmedos en auscultación pulmonar',   None),
    ('Estridor',            'Ruido agudo inspiratorio por obstrucción',  None),
    ('Ronquera',            'Voz ronca o afonía objetivada',             None),
    ('Distensión yugular',  'Ingurgitación de venas yugulares',          None),
    ('Exantema',            'Erupción cutánea generalizada',             None),
    ('Petequias',           'Pequeñas manchas hemorrágicas en piel',     None),
    ('Esplenomegalia',      'Bazo palpable agrandado',                   None),
    ('Linfadenopatía',      'Ganglios linfáticos aumentados de tamaño',  None),
    ('Matidez pulmonar',    'Sonido mate a la percusión pulmonar',       None),
    ('Hipoxemia',           'PaO2 < 60 mmHg en gasometría',             'mmHg'),
    ('Diaforesis',          'Sudoración excesiva',                       None),
    ('Acropaquias',         'Dedos en palillo de tambor',                None),
    ('Edema periférico',    'Acumulación de líquido en extremidades',    None),
    ('Pulso paradójico',    'Caída PA > 10 mmHg en inspiración',        'mmHg'),
    ('Hipercapnia',         'CO2 arterial > 45 mmHg',                   'mmHg'),
]
for nombre, desc, unidad in nuevos_signos:
    conn.execute(
        "INSERT OR IGNORE INTO signo(nombre,descripcion,unidad_medida) VALUES(?,?,?)",
        (nombre, desc, unidad)
    )
conn.commit()

# Mapa nombre→id para signos
SM = {r['nombre']: r['id_signo'] for r in db.fetchall("SELECT * FROM signo")}

# ─────────────────────────────────────────────
# NUEVOS SÍNTOMAS (los existentes tienen IDs 1-12)
# ─────────────────────────────────────────────
nuevos_sintomas = [
    ('Estornudos',               'Estornudos frecuentes y repetitivos'),
    ('Rinorrea clara',           'Secreción nasal transparente y fluida'),
    ('Rinorrea purulenta',       'Secreción nasal amarilla o verde espesa'),
    ('Congestión nasal',         'Obstrucción nasal bilateral'),
    ('Anosmia',                  'Pérdida del sentido del olfato'),
    ('Ageusia',                  'Pérdida del sentido del gusto'),
    ('Expectoración purulenta',  'Flema de color amarillo o verde'),
    ('Expectoración hemoptoica', 'Flema con sangre'),
    ('Hemoptisis',               'Tos con sangre franca'),
    ('Dolor torácico',           'Dolor o presión en el pecho'),
    ('Dolor pleurítico',         'Dolor torácico que aumenta al respirar'),
    ('Sibilancias referidas',    'Paciente refiere pecho apretado con silbido'),
    ('Disfagia',                 'Dificultad para tragar'),
    ('Disfonía',                 'Voz ronca o alterada'),
    ('Tos perruna',              'Tos característica como ladrido de perro'),
    ('Prurito nasal',            'Picazón en nariz'),
    ('Prurito ocular',           'Picazón y lagrimeo ocular'),
    ('Escalofríos',              'Sensación de frío intenso con temblores'),
    ('Sudoración nocturna',      'Episodios de sudor excesivo en la noche'),
    ('Pérdida de peso',          'Adelgazamiento involuntario progresivo'),
    ('Dolor lumbar',             'Dolor en zona baja de la espalda'),
    ('Artralgias',               'Dolor en articulaciones sin inflamación'),
    ('Vómito',                   'Expulsión del contenido gástrico'),
    ('Diarrea',                  'Deposiciones líquidas frecuentes'),
    ('Dolor abdominal',          'Molestia o dolor en región abdominal'),
    ('Ictericia',                'Coloración amarilla de piel y escleróticas'),
    ('Confusión mental',         'Desorientación y dificultad para pensar'),
    ('Palpitaciones',            'Sensación de latidos irregulares o rápidos'),
    ('Síncope',                  'Pérdida transitoria de la conciencia'),
    ('Dolor retroesternal',      'Dolor detrás del esternón'),
    ('Regurgitación',            'Retorno de contenido gástrico sin esfuerzo'),
    ('Prurito cutáneo',          'Picazón generalizada en piel'),
    ('Urticaria',                'Ronchas y habones en piel'),
    ('Ansiedad',                 'Sensación de angustia y miedo intenso'),
    ('Cianosis labial',          'Coloración azulada de labios referida'),
    ('Tos nocturna',             'Tos que empeora predominantemente de noche'),
    ('Opresión torácica',        'Sensación de peso o presión en el pecho'),
    ('Expectoración herrumbrosa','Flema de color café-rojizo'),
    ('Estridor referido',        'Paciente refiere ruido al respirar'),
    ('Polaquiuria',              'Aumento en frecuencia urinaria'),
    ('Sensación de ahogo',       'Incapacidad de completar una respiración'),
]
for nombre, desc in nuevos_sintomas:
    conn.execute(
        "INSERT OR IGNORE INTO sintoma(nombre,descripcion) VALUES(?,?)",
        (nombre, desc)
    )
conn.commit()

# Mapa nombre→id para síntomas
TM = {r['nombre']: r['id_sintoma'] for r in db.fetchall("SELECT * FROM sintoma")}

# ─────────────────────────────────────────────
# PRUEBAS DE LABORATORIO ADICIONALES
# ─────────────────────────────────────────────
pruebas_nuevas = [
    ('Espirometría',              'Medición de volúmenes y flujos pulmonares',     'FEV1/FVC > 0.70'),
    ('Gasometría arterial',       'Análisis de gases en sangre arterial',           'pH: 7.35-7.45'),
    ('Antígeno neumocócico',      'Detección de Streptococcus pneumoniae en orina', 'Negativo'),
    ('Antígeno Legionella',       'Detección de Legionella en orina',               'Negativo'),
    ('PCR Influenza',             'Prueba molecular para Influenza A y B',          'Negativo'),
    ('PCR Mycoplasma',            'Prueba molecular para Mycoplasma pneumoniae',    'Negativo'),
    ('BAAR (baciloscopia)',        'Búsqueda de bacilos ácido-alcohol resistentes', 'Negativo'),
    ('Prueba tuberculina (PPD)',   'Intradermorreacción de Mantoux',                 '< 5 mm no reactivo'),
    ('TAC de tórax',              'Tomografía axial computada de tórax',            'Sin alteraciones'),
    ('Dímero D',                  'Marcador de trombosis activa',                   '< 500 ng/mL'),
    ('Angiotomografía pulmonar',  'TAC con contraste para TEP',                    'Sin defectos'),
    ('Gammagrafía V/Q',           'Ventilación/perfusión pulmonar',                'Normal'),
    ('Ecografía pleural',         'Ultrasonido de cavidad pleural',                'Sin derrame'),
    ('Toracocentesis',            'Análisis de líquido pleural',                   'Trasudado vs exudado'),
    ('Peak flow',                 'Flujo espiratorio máximo',                      '> 80% predicho'),
    ('IgE total y específica',    'Niveles de inmunoglobulina E',                  '< 100 UI/mL'),
    ('Prueba de broncoprovocación','Test de metacolina',                            'PC20 > 8 mg/mL'),
    ('Citología de esputo',       'Análisis citológico de esputo',                 'Sin células malignas'),
    ('Broncoscopía',              'Visualización del árbol bronquial',             'Sin lesiones'),
    ('Biopsia pleural',           'Muestra de pleura para análisis',               'Sin células malignas'),
    ('Monospot (Paul-Bunnell)',    'Prueba rápida para mononucleosis',              'Negativo'),
    ('Antiestreptolisinas (ASTO)','Anticuerpos contra estreptococo',               '< 200 UI/mL'),
    ('Cultivo exudado faríngeo',  'Identificación de patógenos en faringe',        'Sin crecimiento'),
    ('Rx senos paranasales',      'Radiografía de senos paranasales',              'Sin opacificación'),
    ('TAC senos paranasales',     'Tomografía de senos paranasales',               'Sin engrosamiento'),
    ('Prueba alérgenos Prick',    'Prueba cutánea de alergias',                    'Sin reacción'),
    ('Oximetría de pulso',        'Saturación de oxígeno periférica',              '> 95%'),
]
for nombre, desc, ref in pruebas_nuevas:
    conn.execute(
        "INSERT OR IGNORE INTO prueba_laboratorio(nombre,descripcion,valores_referencia) VALUES(?,?,?)",
        (nombre, desc, ref)
    )
conn.commit()

PM = {r['nombre']: r['id_prueba']
      for r in db.fetchall("SELECT * FROM prueba_laboratorio")}

# ─────────────────────────────────────────────
# 50 ENFERMEDADES
# ─────────────────────────────────────────────
enfermedades = [
    # (nombre, descripcion, cie10, id_categoria)
    ('Resfriado común',                   'Infección viral aguda de vías respiratorias altas por rinovirus',              'J00',   R),
    ('Influenza A',                        'Infección viral respiratoria por Influenza tipo A, inicio abrupto',            'J10.1', I),
    ('Influenza B',                        'Infección viral respiratoria por Influenza tipo B',                            'J10.0', I),
    ('COVID-19',                           'Enfermedad por coronavirus SARS-CoV-2 con afección respiratoria variable',     'U07.1', I),
    ('Faringitis aguda viral',             'Inflamación aguda de la faringe de origen viral',                              'J02.9', R),
    ('Faringitis estreptocócica',          'Faringitis bacteriana por Streptococcus pyogenes grupo A',                     'J02.0', R),
    ('Amigdalitis aguda',                  'Inflamación aguda de amígdalas palatinas, frecuentemente bacteriana',          'J03.9', R),
    ('Laringitis aguda',                   'Inflamación aguda de la laringe con disfonía prominente',                      'J04.0', R),
    ('Sinusitis aguda',                    'Inflamación aguda de senos paranasales generalmente post-viral',               'J01.9', R),
    ('Sinusitis crónica',                  'Inflamación persistente > 12 semanas de senos paranasales',                    'J32.9', R),
    ('Traqueítis aguda',                   'Inflamación aguda de la tráquea, frecuente en niños',                          'J04.1', R),
    ('Bronquitis aguda',                   'Inflamación aguda del árbol bronquial, casi siempre viral',                    'J20.9', R),
    ('Bronquiolitis aguda',                'Infección viral de bronquiolos, predominante en lactantes',                    'J21.9', R),
    ('Neumonía bacteriana',                'Infección bacteriana del parénquima pulmonar con consolidación',               'J18.9', R),
    ('Neumonía neumocócica',               'Neumonía por Streptococcus pneumoniae, la más frecuente en adultos',           'J13',   R),
    ('Neumonía viral',                     'Neumonía causada por virus respiratorios',                                     'J12.9', R),
    ('Neumonía atípica',                   'Neumonía por Mycoplasma pneumoniae, de evolución subaguda',                    'J15.7', R),
    ('Neumonía por aspiración',            'Neumonía por inhalación de contenido orofaríngeo',                            'J69.0', R),
    ('Absceso pulmonar',                   'Necrosis localizada del parénquima pulmonar con cavidad',                     'J85.1', R),
    ('Pleuritis',                          'Inflamación de la pleura con dolor pleurítico característico',                 'J90',   R),
    ('Empiema pleural',                    'Acumulación de pus en cavidad pleural',                                        'J86.9', R),
    ('Croup (Laringotraqueobronquitis)',   'Infección viral con edema subglótico en niños',                               'J05.0', R),
    ('Epiglotitis aguda',                  'Inflamación aguda de epiglotis, urgencia respiratoria grave',                  'J05.1', U),
    ('Tos ferina (Pertussis)',             'Infección por Bordetella pertussis con tos paroxística',                      'A37.0', I),
    ('Tuberculosis pulmonar',              'Infección crónica por Mycobacterium tuberculosis con afección pulmonar',       'A15.0', I),
    ('Asma bronquial',                     'Enfermedad inflamatoria crónica de vías aéreas con hiperreactividad',          'J45.9', R),
    ('Asma alérgica',                      'Asma desencadenada por alérgenos con componente atópico',                     'J45.0', AL),
    ('EPOC',                               'Limitación irreversible del flujo aéreo por inflamación crónica',              'J44.1', R),
    ('Bronquitis crónica',                 'Tos productiva ≥ 3 meses/año por 2 años consecutivos',                        'J42',   R),
    ('Enfisema pulmonar',                  'Destrucción de paredes alveolares con atrapamiento aéreo',                    'J43.9', R),
    ('Bronquiectasias',                    'Dilatación irreversible de bronquios con infección recurrente',                'J47',   R),
    ('Fibrosis pulmonar idiopática',       'Cicatrización progresiva del tejido pulmonar de causa desconocida',           'J84.1', R),
    ('Rinitis alérgica',                   'Inflamación de mucosa nasal mediada por IgE ante alérgenos',                  'J30.1', AL),
    ('Silicosis',                          'Neumoconiosis por inhalación crónica de polvo de sílice',                     'J62.8', OC),
    ('Asbestosis',                         'Fibrosis pulmonar difusa por inhalación de fibras de asbesto',                'J61',   OC),
    ('Tromboembolismo pulmonar',           'Obstrucción de arterias pulmonares por émbolos de TVP',                       'I26.9', U),
    ('Edema pulmonar agudo',               'Acumulación aguda de líquido en intersticio y alvéolos pulmonares',           'J81',   U),
    ('SDRA',                               'Síndrome de dificultad respiratoria aguda con hipoxemia refractaria',          'J80',   U),
    ('Neumotórax espontáneo',              'Acumulación de aire en cavidad pleural sin traumatismo',                       'J93.1', U),
    ('Hemotórax',                          'Acumulación de sangre en cavidad pleural',                                    'J94.2', U),
    ('Anafilaxia',                         'Reacción alérgica sistémica grave con compromiso respiratorio',                'T78.2', U),
    ('Cáncer pulmón células pequeñas',     'Carcinoma pulmonar de células pequeñas, agresivo y de rápido crecimiento',   'C34.9', N),
    ('Cáncer pulmón no células pequeñas',  'Carcinoma no células pequeñas: adenocarcinoma, escamoso, células grandes',   'C34.1', N),
    ('Mesotelioma pleural',                'Neoplasia maligna de la pleura, asociada a exposición a asbesto',             'C45.0', N),
    ('Linfoma mediastinal',                'Linfoma que afecta ganglios y estructuras del mediastino',                    'C85.9', N),
    ('Mononucleosis infecciosa',           'Infección por virus Epstein-Barr con faringitis, fiebre y linfadenopatía',   'B27.0', I),
    ('Dengue clásico',                     'Infección por arbovirus dengue transmitida por Aedes aegypti',                'A90',   I),
    ('Gastroenteritis viral',              'Infección viral del tracto GI con síntomas sistémicos',                       'A08.4', GI),
    ('Reflujo gastroesofágico',            'Ascenso de contenido gástrico al esófago causando tos crónica',               'K21.0', GI),
    ('Sarcoidosis pulmonar',               'Enfermedad granulomatosa sistémica con afección pulmonar',                    'D86.0', R),
]

print(f"Insertando {len(enfermedades)} enfermedades...")
enf_ids = {}
for nombre, desc, cie, cat in enfermedades:
    cur = conn.execute(
        "INSERT INTO enfermedad(nombre,descripcion,codigo_cie10,id_categoria,id_usuario_registro) VALUES(?,?,?,?,1)",
        (nombre, desc, cie, cat)
    )
    enf_ids[nombre] = cur.lastrowid
conn.commit()
print("  ✓ Enfermedades insertadas")

# ─────────────────────────────────────────────
# RELACIONES SIGNO-ENFERMEDAD
# ─────────────────────────────────────────────
E = enf_ids  # alias corto
S = SM       # signos map

signo_rel = [
    # Resfriado común
    (E['Resfriado común'],             S['Fiebre'],        0.55),
    (E['Resfriado común'],             S['Taquicardia'],   0.25),
    # Influenza A
    (E['Influenza A'],                 S['Fiebre'],        0.90),
    (E['Influenza A'],                 S['Fiebre alta'],   0.85),
    (E['Influenza A'],                 S['Taquicardia'],   0.60),
    (E['Influenza A'],                 S['Diaforesis'],    0.70),
    # Influenza B
    (E['Influenza B'],                 S['Fiebre'],        0.85),
    (E['Influenza B'],                 S['Fiebre alta'],   0.65),
    (E['Influenza B'],                 S['Taquicardia'],   0.50),
    (E['Influenza B'],                 S['Diaforesis'],    0.55),
    # COVID-19
    (E['COVID-19'],                    S['Fiebre'],        0.88),
    (E['COVID-19'],                    S['Taquicardia'],   0.60),
    (E['COVID-19'],                    S['Saturación O2 baja'], 0.85),
    (E['COVID-19'],                    S['Taquipnea'],     0.75),
    # Faringitis viral
    (E['Faringitis aguda viral'],      S['Fiebre'],        0.60),
    (E['Faringitis aguda viral'],      S['Linfadenopatía'],0.50),
    # Faringitis estreptocócica
    (E['Faringitis estreptocócica'],   S['Fiebre'],        0.85),
    (E['Faringitis estreptocócica'],   S['Fiebre alta'],   0.60),
    (E['Faringitis estreptocócica'],   S['Linfadenopatía'],0.80),
    # Amigdalitis aguda
    (E['Amigdalitis aguda'],           S['Fiebre'],        0.85),
    (E['Amigdalitis aguda'],           S['Fiebre alta'],   0.65),
    (E['Amigdalitis aguda'],           S['Linfadenopatía'],0.85),
    # Laringitis aguda
    (E['Laringitis aguda'],            S['Fiebre'],        0.50),
    (E['Laringitis aguda'],            S['Ronquera'],      0.90),
    # Sinusitis aguda
    (E['Sinusitis aguda'],             S['Fiebre'],        0.65),
    # Sinusitis crónica
    (E['Sinusitis crónica'],           S['Fiebre'],        0.25),
    # Traqueítis aguda
    (E['Traqueítis aguda'],            S['Fiebre'],        0.75),
    (E['Traqueítis aguda'],            S['Estridor'],      0.80),
    (E['Traqueítis aguda'],            S['Ronquera'],      0.70),
    # Bronquitis aguda
    (E['Bronquitis aguda'],            S['Fiebre'],        0.60),
    (E['Bronquitis aguda'],            S['Taquipnea'],     0.55),
    # Bronquiolitis aguda
    (E['Bronquiolitis aguda'],         S['Fiebre'],        0.65),
    (E['Bronquiolitis aguda'],         S['Saturación O2 baja'], 0.75),
    (E['Bronquiolitis aguda'],         S['Taquipnea'],     0.80),
    (E['Bronquiolitis aguda'],         S['Cianosis'],      0.65),
    (E['Bronquiolitis aguda'],         S['Sibilancias'],   0.85),
    # Neumonía bacteriana
    (E['Neumonía bacteriana'],         S['Fiebre'],        0.90),
    (E['Neumonía bacteriana'],         S['Fiebre alta'],   0.70),
    (E['Neumonía bacteriana'],         S['Taquicardia'],   0.65),
    (E['Neumonía bacteriana'],         S['Saturación O2 baja'], 0.80),
    (E['Neumonía bacteriana'],         S['Taquipnea'],     0.85),
    (E['Neumonía bacteriana'],         S['Crepitaciones'], 0.80),
    (E['Neumonía bacteriana'],         S['Matidez pulmonar'], 0.70),
    (E['Neumonía bacteriana'],         S['Diaforesis'],    0.65),
    # Neumonía neumocócica
    (E['Neumonía neumocócica'],        S['Fiebre'],        0.92),
    (E['Neumonía neumocócica'],        S['Fiebre alta'],   0.80),
    (E['Neumonía neumocócica'],        S['Taquicardia'],   0.70),
    (E['Neumonía neumocócica'],        S['Saturación O2 baja'], 0.82),
    (E['Neumonía neumocócica'],        S['Taquipnea'],     0.88),
    (E['Neumonía neumocócica'],        S['Crepitaciones'], 0.85),
    (E['Neumonía neumocócica'],        S['Matidez pulmonar'], 0.78),
    (E['Neumonía neumocócica'],        S['Diaforesis'],    0.75),
    # Neumonía viral
    (E['Neumonía viral'],              S['Fiebre'],        0.80),
    (E['Neumonía viral'],              S['Saturación O2 baja'], 0.75),
    (E['Neumonía viral'],              S['Taquipnea'],     0.75),
    (E['Neumonía viral'],              S['Crepitaciones'], 0.65),
    # Neumonía atípica
    (E['Neumonía atípica'],            S['Fiebre'],        0.70),
    (E['Neumonía atípica'],            S['Taquipnea'],     0.60),
    # Neumonía por aspiración
    (E['Neumonía por aspiración'],     S['Fiebre'],        0.75),
    (E['Neumonía por aspiración'],     S['Saturación O2 baja'], 0.70),
    (E['Neumonía por aspiración'],     S['Taquipnea'],     0.75),
    (E['Neumonía por aspiración'],     S['Crepitaciones'], 0.70),
    # Absceso pulmonar
    (E['Absceso pulmonar'],            S['Fiebre'],        0.85),
    (E['Absceso pulmonar'],            S['Fiebre alta'],   0.70),
    (E['Absceso pulmonar'],            S['Diaforesis'],    0.80),
    # Pleuritis
    (E['Pleuritis'],                   S['Fiebre'],        0.60),
    (E['Pleuritis'],                   S['Taquipnea'],     0.50),
    # Empiema pleural
    (E['Empiema pleural'],             S['Fiebre'],        0.90),
    (E['Empiema pleural'],             S['Fiebre alta'],   0.75),
    (E['Empiema pleural'],             S['Matidez pulmonar'], 0.80),
    (E['Empiema pleural'],             S['Saturación O2 baja'], 0.60),
    # Croup
    (E['Croup (Laringotraqueobronquitis)'], S['Fiebre'],   0.70),
    (E['Croup (Laringotraqueobronquitis)'], S['Estridor'], 0.95),
    (E['Croup (Laringotraqueobronquitis)'], S['Ronquera'], 0.80),
    # Epiglotitis aguda
    (E['Epiglotitis aguda'],           S['Fiebre'],        0.90),
    (E['Epiglotitis aguda'],           S['Fiebre alta'],   0.85),
    (E['Epiglotitis aguda'],           S['Estridor'],      0.90),
    (E['Epiglotitis aguda'],           S['Taquicardia'],   0.70),
    # Tos ferina
    (E['Tos ferina (Pertussis)'],      S['Fiebre'],        0.50),
    # Tuberculosis pulmonar
    (E['Tuberculosis pulmonar'],       S['Fiebre'],        0.75),
    (E['Tuberculosis pulmonar'],       S['Diaforesis'],    0.80),
    (E['Tuberculosis pulmonar'],       S['Palidez'],       0.65),
    # Asma bronquial
    (E['Asma bronquial'],              S['Saturación O2 baja'], 0.70),
    (E['Asma bronquial'],              S['Taquipnea'],     0.75),
    (E['Asma bronquial'],              S['Sibilancias'],   0.92),
    (E['Asma bronquial'],              S['Taquicardia'],   0.55),
    (E['Asma bronquial'],              S['Pulso paradójico'], 0.65),
    # Asma alérgica
    (E['Asma alérgica'],               S['Saturación O2 baja'], 0.65),
    (E['Asma alérgica'],               S['Taquipnea'],     0.70),
    (E['Asma alérgica'],               S['Sibilancias'],   0.90),
    # EPOC
    (E['EPOC'],                        S['Saturación O2 baja'], 0.80),
    (E['EPOC'],                        S['Taquipnea'],     0.75),
    (E['EPOC'],                        S['Sibilancias'],   0.65),
    (E['EPOC'],                        S['Hipercapnia'],   0.75),
    (E['EPOC'],                        S['Acropaquias'],   0.60),
    # Bronquitis crónica
    (E['Bronquitis crónica'],          S['Taquipnea'],     0.50),
    (E['Bronquitis crónica'],          S['Sibilancias'],   0.55),
    # Enfisema pulmonar
    (E['Enfisema pulmonar'],           S['Saturación O2 baja'], 0.80),
    (E['Enfisema pulmonar'],           S['Taquipnea'],     0.75),
    (E['Enfisema pulmonar'],           S['Acropaquias'],   0.65),
    (E['Enfisema pulmonar'],           S['Hipercapnia'],   0.70),
    # Bronquiectasias
    (E['Bronquiectasias'],             S['Fiebre'],        0.55),
    (E['Bronquiectasias'],             S['Saturación O2 baja'], 0.60),
    # Fibrosis pulmonar idiopática
    (E['Fibrosis pulmonar idiopática'],S['Saturación O2 baja'], 0.82),
    (E['Fibrosis pulmonar idiopática'],S['Taquipnea'],     0.75),
    (E['Fibrosis pulmonar idiopática'],S['Crepitaciones'], 0.88),
    (E['Fibrosis pulmonar idiopática'],S['Acropaquias'],   0.65),
    # Rinitis alérgica (sin signos vitales)
    # Silicosis
    (E['Silicosis'],                   S['Saturación O2 baja'], 0.70),
    (E['Silicosis'],                   S['Taquipnea'],     0.60),
    # Asbestosis
    (E['Asbestosis'],                  S['Saturación O2 baja'], 0.75),
    (E['Asbestosis'],                  S['Taquipnea'],     0.65),
    (E['Asbestosis'],                  S['Crepitaciones'], 0.78),
    # Tromboembolismo pulmonar
    (E['Tromboembolismo pulmonar'],    S['Taquicardia'],   0.78),
    (E['Tromboembolismo pulmonar'],    S['Saturación O2 baja'], 0.88),
    (E['Tromboembolismo pulmonar'],    S['Taquipnea'],     0.82),
    (E['Tromboembolismo pulmonar'],    S['Hipotensión'],   0.55),
    (E['Tromboembolismo pulmonar'],    S['Distensión yugular'], 0.55),
    # Edema pulmonar agudo
    (E['Edema pulmonar agudo'],        S['Saturación O2 baja'], 0.90),
    (E['Edema pulmonar agudo'],        S['Taquipnea'],     0.88),
    (E['Edema pulmonar agudo'],        S['Taquicardia'],   0.75),
    (E['Edema pulmonar agudo'],        S['Crepitaciones'], 0.82),
    (E['Edema pulmonar agudo'],        S['Edema periférico'], 0.70),
    (E['Edema pulmonar agudo'],        S['Cianosis'],      0.65),
    # SDRA
    (E['SDRA'],                        S['Saturación O2 baja'], 0.95),
    (E['SDRA'],                        S['Hipoxemia'],     0.92),
    (E['SDRA'],                        S['Taquipnea'],     0.90),
    (E['SDRA'],                        S['Cianosis'],      0.80),
    (E['SDRA'],                        S['Taquicardia'],   0.70),
    # Neumotórax espontáneo
    (E['Neumotórax espontáneo'],       S['Saturación O2 baja'], 0.75),
    (E['Neumotórax espontáneo'],       S['Taquipnea'],     0.80),
    (E['Neumotórax espontáneo'],       S['Taquicardia'],   0.65),
    # Hemotórax
    (E['Hemotórax'],                   S['Hipotensión'],   0.72),
    (E['Hemotórax'],                   S['Taquicardia'],   0.70),
    (E['Hemotórax'],                   S['Saturación O2 baja'], 0.70),
    (E['Hemotórax'],                   S['Palidez'],       0.65),
    # Anafilaxia
    (E['Anafilaxia'],                  S['Hipotensión'],   0.88),
    (E['Anafilaxia'],                  S['Taquicardia'],   0.88),
    (E['Anafilaxia'],                  S['Saturación O2 baja'], 0.80),
    (E['Anafilaxia'],                  S['Exantema'],      0.82),
    (E['Anafilaxia'],                  S['Sibilancias'],   0.75),
    # Cáncer pulmón células pequeñas
    (E['Cáncer pulmón células pequeñas'],    S['Saturación O2 baja'], 0.68),
    (E['Cáncer pulmón células pequeñas'],    S['Palidez'],   0.60),
    # Cáncer pulmón no células pequeñas
    (E['Cáncer pulmón no células pequeñas'], S['Saturación O2 baja'], 0.62),
    (E['Cáncer pulmón no células pequeñas'], S['Palidez'],   0.55),
    # Mesotelioma pleural
    (E['Mesotelioma pleural'],         S['Saturación O2 baja'], 0.65),
    (E['Mesotelioma pleural'],         S['Matidez pulmonar'], 0.72),
    # Linfoma mediastinal
    (E['Linfoma mediastinal'],         S['Fiebre'],        0.70),
    (E['Linfoma mediastinal'],         S['Linfadenopatía'],0.88),
    (E['Linfoma mediastinal'],         S['Diaforesis'],    0.75),
    # Mononucleosis infecciosa
    (E['Mononucleosis infecciosa'],    S['Fiebre'],        0.85),
    (E['Mononucleosis infecciosa'],    S['Linfadenopatía'],0.92),
    (E['Mononucleosis infecciosa'],    S['Esplenomegalia'],0.70),
    # Dengue clásico
    (E['Dengue clásico'],              S['Fiebre'],        0.92),
    (E['Dengue clásico'],              S['Fiebre alta'],   0.82),
    (E['Dengue clásico'],              S['Exantema'],      0.75),
    (E['Dengue clásico'],              S['Petequias'],     0.72),
    (E['Dengue clásico'],              S['Taquicardia'],   0.50),
    # Gastroenteritis viral
    (E['Gastroenteritis viral'],       S['Fiebre'],        0.65),
    (E['Gastroenteritis viral'],       S['Taquicardia'],   0.40),
    # Reflujo gastroesofágico (sin signos vitales)
    # Sarcoidosis pulmonar
    (E['Sarcoidosis pulmonar'],        S['Fiebre'],        0.55),
    (E['Sarcoidosis pulmonar'],        S['Saturación O2 baja'], 0.62),
    (E['Sarcoidosis pulmonar'],        S['Linfadenopatía'],0.75),
]

conn.executemany(
    "INSERT OR IGNORE INTO signo_enfermedad(id_enfermedad,id_signo,peso_inferencia) VALUES(?,?,?)",
    signo_rel
)
conn.commit()
print(f"  ✓ {len(signo_rel)} relaciones signo-enfermedad insertadas")

# ─────────────────────────────────────────────
# RELACIONES SÍNTOMA-ENFERMEDAD
# ─────────────────────────────────────────────
T = TM  # síntomas map

sintoma_rel = [
    # Resfriado común
    (E['Resfriado común'], T['Tos seca'],           0.60),
    (E['Resfriado común'], T['Estornudos'],          0.92),
    (E['Resfriado común'], T['Rinorrea clara'],      0.90),
    (E['Resfriado común'], T['Congestión nasal'],    0.88),
    (E['Resfriado común'], T['Fatiga'],              0.50),
    (E['Resfriado común'], T['Fiebre subjetiva'],    0.65),
    (E['Resfriado común'], T['Prurito nasal'],       0.80),
    # Influenza A
    (E['Influenza A'], T['Tos seca'],                0.72),
    (E['Influenza A'], T['Fatiga'],                  0.88),
    (E['Influenza A'], T['Mialgia'],                 0.92),
    (E['Influenza A'], T['Escalofríos'],             0.88),
    (E['Influenza A'], T['Dolor de cabeza'],         0.72),
    (E['Influenza A'], T['Artralgias'],              0.78),
    (E['Influenza A'], T['Fiebre subjetiva'],        0.82),
    # Influenza B
    (E['Influenza B'], T['Tos seca'],                0.65),
    (E['Influenza B'], T['Fatiga'],                  0.80),
    (E['Influenza B'], T['Mialgia'],                 0.82),
    (E['Influenza B'], T['Escalofríos'],             0.75),
    (E['Influenza B'], T['Dolor de cabeza'],         0.65),
    (E['Influenza B'], T['Artralgias'],              0.65),
    # COVID-19
    (E['COVID-19'], T['Tos seca'],                   0.82),
    (E['COVID-19'], T['Disnea'],                     0.88),
    (E['COVID-19'], T['Fatiga'],                     0.85),
    (E['COVID-19'], T['Mialgia'],                    0.70),
    (E['COVID-19'], T['Anosmia'],                    0.88),
    (E['COVID-19'], T['Ageusia'],                    0.85),
    (E['COVID-19'], T['Dolor de cabeza'],            0.55),
    (E['COVID-19'], T['Escalofríos'],                0.60),
    (E['COVID-19'], T['Confusión mental'],           0.60),
    # Faringitis viral
    (E['Faringitis aguda viral'], T['Odinofagia'],   0.85),
    (E['Faringitis aguda viral'], T['Fatiga'],       0.50),
    (E['Faringitis aguda viral'], T['Dolor de cabeza'], 0.48),
    (E['Faringitis aguda viral'], T['Rinorrea clara'],  0.60),
    (E['Faringitis aguda viral'], T['Congestión nasal'],0.55),
    # Faringitis estreptocócica
    (E['Faringitis estreptocócica'], T['Odinofagia'],   0.95),
    (E['Faringitis estreptocócica'], T['Escalofríos'],  0.80),
    (E['Faringitis estreptocócica'], T['Fatiga'],       0.60),
    (E['Faringitis estreptocócica'], T['Dolor de cabeza'], 0.55),
    (E['Faringitis estreptocócica'], T['Náuseas'],      0.50),
    # Amigdalitis aguda
    (E['Amigdalitis aguda'], T['Odinofagia'],            0.95),
    (E['Amigdalitis aguda'], T['Disfagia'],              0.80),
    (E['Amigdalitis aguda'], T['Escalofríos'],           0.75),
    (E['Amigdalitis aguda'], T['Fatiga'],                0.65),
    (E['Amigdalitis aguda'], T['Náuseas'],               0.52),
    # Laringitis aguda
    (E['Laringitis aguda'], T['Disfonía'],               0.95),
    (E['Laringitis aguda'], T['Odinofagia'],             0.68),
    (E['Laringitis aguda'], T['Tos seca'],               0.65),
    (E['Laringitis aguda'], T['Estridor referido'],      0.55),
    # Sinusitis aguda
    (E['Sinusitis aguda'], T['Dolor de cabeza'],         0.88),
    (E['Sinusitis aguda'], T['Rinorrea purulenta'],      0.90),
    (E['Sinusitis aguda'], T['Congestión nasal'],        0.82),
    (E['Sinusitis aguda'], T['Fatiga'],                  0.52),
    (E['Sinusitis aguda'], T['Fiebre subjetiva'],        0.58),
    # Sinusitis crónica
    (E['Sinusitis crónica'], T['Dolor de cabeza'],       0.72),
    (E['Sinusitis crónica'], T['Congestión nasal'],      0.88),
    (E['Sinusitis crónica'], T['Rinorrea purulenta'],    0.75),
    (E['Sinusitis crónica'], T['Fatiga'],                0.58),
    # Traqueítis aguda
    (E['Traqueítis aguda'], T['Tos seca'],               0.78),
    (E['Traqueítis aguda'], T['Tos perruna'],            0.82),
    (E['Traqueítis aguda'], T['Disfonía'],               0.70),
    (E['Traqueítis aguda'], T['Dolor torácico'],         0.62),
    # Bronquitis aguda
    (E['Bronquitis aguda'], T['Tos seca'],               0.68),
    (E['Bronquitis aguda'], T['Tos productiva'],         0.82),
    (E['Bronquitis aguda'], T['Dolor torácico'],         0.52),
    (E['Bronquitis aguda'], T['Fatiga'],                 0.58),
    (E['Bronquitis aguda'], T['Fiebre subjetiva'],       0.62),
    # Bronquiolitis aguda
    (E['Bronquiolitis aguda'], T['Tos seca'],            0.75),
    (E['Bronquiolitis aguda'], T['Disnea'],              0.88),
    (E['Bronquiolitis aguda'], T['Sibilancias referidas'],0.82),
    (E['Bronquiolitis aguda'], T['Sensación de ahogo'],  0.80),
    # Neumonía bacteriana
    (E['Neumonía bacteriana'], T['Disnea'],              0.88),
    (E['Neumonía bacteriana'], T['Tos productiva'],      0.78),
    (E['Neumonía bacteriana'], T['Expectoración purulenta'], 0.72),
    (E['Neumonía bacteriana'], T['Expectoración herrumbrosa'], 0.65),
    (E['Neumonía bacteriana'], T['Dolor torácico'],      0.78),
    (E['Neumonía bacteriana'], T['Dolor pleurítico'],    0.72),
    (E['Neumonía bacteriana'], T['Fatiga'],              0.65),
    (E['Neumonía bacteriana'], T['Escalofríos'],         0.82),
    # Neumonía neumocócica
    (E['Neumonía neumocócica'], T['Disnea'],             0.90),
    (E['Neumonía neumocócica'], T['Tos productiva'],     0.82),
    (E['Neumonía neumocócica'], T['Expectoración herrumbrosa'], 0.88),
    (E['Neumonía neumocócica'], T['Dolor torácico'],     0.85),
    (E['Neumonía neumocócica'], T['Dolor pleurítico'],   0.80),
    (E['Neumonía neumocócica'], T['Escalofríos'],        0.88),
    (E['Neumonía neumocócica'], T['Fatiga'],             0.70),
    # Neumonía viral
    (E['Neumonía viral'], T['Tos seca'],                 0.78),
    (E['Neumonía viral'], T['Disnea'],                   0.80),
    (E['Neumonía viral'], T['Fatiga'],                   0.72),
    (E['Neumonía viral'], T['Mialgia'],                  0.65),
    (E['Neumonía viral'], T['Dolor torácico'],           0.62),
    # Neumonía atípica
    (E['Neumonía atípica'], T['Tos seca'],               0.85),
    (E['Neumonía atípica'], T['Disnea'],                 0.62),
    (E['Neumonía atípica'], T['Fatiga'],                 0.78),
    (E['Neumonía atípica'], T['Dolor de cabeza'],        0.60),
    (E['Neumonía atípica'], T['Mialgia'],                0.62),
    # Neumonía por aspiración
    (E['Neumonía por aspiración'], T['Disnea'],          0.82),
    (E['Neumonía por aspiración'], T['Tos productiva'],  0.75),
    (E['Neumonía por aspiración'], T['Expectoración purulenta'], 0.70),
    (E['Neumonía por aspiración'], T['Dolor torácico'],  0.68),
    # Absceso pulmonar
    (E['Absceso pulmonar'], T['Tos productiva'],         0.82),
    (E['Absceso pulmonar'], T['Expectoración purulenta'],0.88),
    (E['Absceso pulmonar'], T['Hemoptisis'],             0.70),
    (E['Absceso pulmonar'], T['Pérdida de peso'],        0.75),
    (E['Absceso pulmonar'], T['Sudoración nocturna'],    0.72),
    (E['Absceso pulmonar'], T['Fatiga'],                 0.70),
    # Pleuritis
    (E['Pleuritis'], T['Dolor pleurítico'],              0.95),
    (E['Pleuritis'], T['Disnea'],                        0.62),
    (E['Pleuritis'], T['Fatiga'],                        0.48),
    # Empiema pleural
    (E['Empiema pleural'], T['Disnea'],                  0.82),
    (E['Empiema pleural'], T['Dolor pleurítico'],        0.80),
    (E['Empiema pleural'], T['Escalofríos'],             0.75),
    (E['Empiema pleural'], T['Tos productiva'],          0.65),
    # Croup
    (E['Croup (Laringotraqueobronquitis)'], T['Tos perruna'],    0.95),
    (E['Croup (Laringotraqueobronquitis)'], T['Estridor referido'], 0.90),
    (E['Croup (Laringotraqueobronquitis)'], T['Disfonía'],       0.82),
    (E['Croup (Laringotraqueobronquitis)'], T['Disnea'],         0.65),
    # Epiglotitis aguda
    (E['Epiglotitis aguda'], T['Disfagia'],              0.92),
    (E['Epiglotitis aguda'], T['Odinofagia'],            0.90),
    (E['Epiglotitis aguda'], T['Estridor referido'],     0.88),
    (E['Epiglotitis aguda'], T['Disnea'],                0.82),
    (E['Epiglotitis aguda'], T['Sensación de ahogo'],    0.88),
    # Tos ferina
    (E['Tos ferina (Pertussis)'], T['Tos seca'],         0.60),
    (E['Tos ferina (Pertussis)'], T['Tos productiva'],   0.90),
    (E['Tos ferina (Pertussis)'], T['Náuseas'],          0.55),
    # Tuberculosis pulmonar
    (E['Tuberculosis pulmonar'], T['Tos productiva'],    0.82),
    (E['Tuberculosis pulmonar'], T['Hemoptisis'],        0.78),
    (E['Tuberculosis pulmonar'], T['Sudoración nocturna'], 0.90),
    (E['Tuberculosis pulmonar'], T['Pérdida de peso'],   0.88),
    (E['Tuberculosis pulmonar'], T['Fatiga'],            0.78),
    (E['Tuberculosis pulmonar'], T['Fiebre subjetiva'],  0.72),
    # Asma bronquial
    (E['Asma bronquial'], T['Disnea'],                   0.88),
    (E['Asma bronquial'], T['Sibilancias referidas'],    0.92),
    (E['Asma bronquial'], T['Tos seca'],                 0.78),
    (E['Asma bronquial'], T['Tos nocturna'],             0.82),
    (E['Asma bronquial'], T['Opresión torácica'],        0.88),
    (E['Asma bronquial'], T['Sensación de ahogo'],       0.82),
    # Asma alérgica
    (E['Asma alérgica'], T['Disnea'],                    0.82),
    (E['Asma alérgica'], T['Sibilancias referidas'],     0.90),
    (E['Asma alérgica'], T['Tos seca'],                  0.72),
    (E['Asma alérgica'], T['Tos nocturna'],              0.78),
    (E['Asma alérgica'], T['Opresión torácica'],         0.82),
    (E['Asma alérgica'], T['Prurito nasal'],             0.65),
    (E['Asma alérgica'], T['Prurito ocular'],            0.60),
    # EPOC
    (E['EPOC'], T['Disnea'],                             0.92),
    (E['EPOC'], T['Tos productiva'],                     0.88),
    (E['EPOC'], T['Sibilancias referidas'],              0.72),
    (E['EPOC'], T['Fatiga'],                             0.78),
    (E['EPOC'], T['Sensación de ahogo'],                 0.82),
    (E['EPOC'], T['Pérdida de peso'],                    0.58),
    # Bronquitis crónica
    (E['Bronquitis crónica'], T['Tos productiva'],       0.92),
    (E['Bronquitis crónica'], T['Expectoración purulenta'], 0.68),
    (E['Bronquitis crónica'], T['Disnea'],               0.58),
    (E['Bronquitis crónica'], T['Fatiga'],               0.58),
    # Enfisema pulmonar
    (E['Enfisema pulmonar'], T['Disnea'],                0.92),
    (E['Enfisema pulmonar'], T['Fatiga'],                0.72),
    (E['Enfisema pulmonar'], T['Sensación de ahogo'],    0.88),
    (E['Enfisema pulmonar'], T['Pérdida de peso'],       0.55),
    # Bronquiectasias
    (E['Bronquiectasias'], T['Tos productiva'],          0.92),
    (E['Bronquiectasias'], T['Expectoración purulenta'], 0.88),
    (E['Bronquiectasias'], T['Hemoptisis'],              0.65),
    (E['Bronquiectasias'], T['Disnea'],                  0.72),
    (E['Bronquiectasias'], T['Fatiga'],                  0.65),
    # Fibrosis pulmonar idiopática
    (E['Fibrosis pulmonar idiopática'], T['Disnea'],     0.92),
    (E['Fibrosis pulmonar idiopática'], T['Tos seca'],   0.65),
    (E['Fibrosis pulmonar idiopática'], T['Fatiga'],     0.78),
    (E['Fibrosis pulmonar idiopática'], T['Pérdida de peso'], 0.58),
    # Rinitis alérgica
    (E['Rinitis alérgica'], T['Estornudos'],             0.92),
    (E['Rinitis alérgica'], T['Rinorrea clara'],         0.90),
    (E['Rinitis alérgica'], T['Congestión nasal'],       0.88),
    (E['Rinitis alérgica'], T['Prurito nasal'],          0.90),
    (E['Rinitis alérgica'], T['Prurito ocular'],         0.78),
    (E['Rinitis alérgica'], T['Fatiga'],                 0.42),
    # Silicosis
    (E['Silicosis'], T['Disnea'],                        0.88),
    (E['Silicosis'], T['Tos productiva'],                0.72),
    (E['Silicosis'], T['Fatiga'],                        0.72),
    (E['Silicosis'], T['Pérdida de peso'],               0.52),
    # Asbestosis
    (E['Asbestosis'], T['Disnea'],                       0.88),
    (E['Asbestosis'], T['Tos productiva'],               0.65),
    (E['Asbestosis'], T['Fatiga'],                       0.70),
    (E['Asbestosis'], T['Dolor pleurítico'],             0.55),
    # Tromboembolismo pulmonar
    (E['Tromboembolismo pulmonar'], T['Disnea'],         0.90),
    (E['Tromboembolismo pulmonar'], T['Dolor torácico'], 0.82),
    (E['Tromboembolismo pulmonar'], T['Dolor pleurítico'],0.75),
    (E['Tromboembolismo pulmonar'], T['Síncope'],        0.62),
    (E['Tromboembolismo pulmonar'], T['Hemoptisis'],     0.55),
    (E['Tromboembolismo pulmonar'], T['Sensación de ahogo'],0.88),
    # Edema pulmonar agudo
    (E['Edema pulmonar agudo'], T['Disnea'],             0.95),
    (E['Edema pulmonar agudo'], T['Sensación de ahogo'], 0.92),
    (E['Edema pulmonar agudo'], T['Cianosis labial'],    0.80),
    (E['Edema pulmonar agudo'], T['Tos productiva'],     0.68),
    (E['Edema pulmonar agudo'], T['Dolor retroesternal'],0.72),
    (E['Edema pulmonar agudo'], T['Palpitaciones'],      0.60),
    # SDRA
    (E['SDRA'], T['Disnea'],                             0.95),
    (E['SDRA'], T['Sensación de ahogo'],                 0.92),
    (E['SDRA'], T['Fatiga'],                             0.75),
    (E['SDRA'], T['Confusión mental'],                   0.72),
    # Neumotórax espontáneo
    (E['Neumotórax espontáneo'], T['Disnea'],            0.88),
    (E['Neumotórax espontáneo'], T['Dolor torácico'],    0.92),
    (E['Neumotórax espontáneo'], T['Dolor pleurítico'],  0.72),
    (E['Neumotórax espontáneo'], T['Sensación de ahogo'],0.82),
    # Hemotórax
    (E['Hemotórax'], T['Disnea'],                        0.82),
    (E['Hemotórax'], T['Dolor torácico'],                0.80),
    (E['Hemotórax'], T['Síncope'],                       0.58),
    # Anafilaxia
    (E['Anafilaxia'], T['Disnea'],                       0.92),
    (E['Anafilaxia'], T['Sibilancias referidas'],        0.88),
    (E['Anafilaxia'], T['Prurito cutáneo'],              0.82),
    (E['Anafilaxia'], T['Urticaria'],                    0.88),
    (E['Anafilaxia'], T['Ansiedad'],                     0.78),
    (E['Anafilaxia'], T['Sensación de ahogo'],           0.92),
    (E['Anafilaxia'], T['Náuseas'],                      0.65),
    # Cáncer pulmón células pequeñas
    (E['Cáncer pulmón células pequeñas'], T['Disnea'],   0.82),
    (E['Cáncer pulmón células pequeñas'], T['Tos productiva'], 0.75),
    (E['Cáncer pulmón células pequeñas'], T['Hemoptisis'],    0.72),
    (E['Cáncer pulmón células pequeñas'], T['Pérdida de peso'],0.88),
    (E['Cáncer pulmón células pequeñas'], T['Fatiga'],        0.82),
    (E['Cáncer pulmón células pequeñas'], T['Sudoración nocturna'], 0.65),
    (E['Cáncer pulmón células pequeñas'], T['Dolor torácico'],0.65),
    # Cáncer pulmón no células pequeñas
    (E['Cáncer pulmón no células pequeñas'], T['Disnea'],    0.78),
    (E['Cáncer pulmón no células pequeñas'], T['Tos productiva'],0.72),
    (E['Cáncer pulmón no células pequeñas'], T['Hemoptisis'],0.68),
    (E['Cáncer pulmón no células pequeñas'], T['Pérdida de peso'],0.82),
    (E['Cáncer pulmón no células pequeñas'], T['Fatiga'],    0.78),
    (E['Cáncer pulmón no células pequeñas'], T['Dolor torácico'],0.65),
    # Mesotelioma pleural
    (E['Mesotelioma pleural'], T['Disnea'],              0.82),
    (E['Mesotelioma pleural'], T['Dolor pleurítico'],    0.88),
    (E['Mesotelioma pleural'], T['Pérdida de peso'],     0.78),
    (E['Mesotelioma pleural'], T['Fatiga'],              0.72),
    # Linfoma mediastinal
    (E['Linfoma mediastinal'], T['Disnea'],              0.70),
    (E['Linfoma mediastinal'], T['Pérdida de peso'],     0.82),
    (E['Linfoma mediastinal'], T['Sudoración nocturna'], 0.88),
    (E['Linfoma mediastinal'], T['Fatiga'],              0.78),
    (E['Linfoma mediastinal'], T['Opresión torácica'],   0.60),
    # Mononucleosis infecciosa
    (E['Mononucleosis infecciosa'], T['Odinofagia'],     0.88),
    (E['Mononucleosis infecciosa'], T['Fatiga'],         0.88),
    (E['Mononucleosis infecciosa'], T['Dolor de cabeza'],0.65),
    (E['Mononucleosis infecciosa'], T['Mialgia'],        0.60),
    (E['Mononucleosis infecciosa'], T['Ictericia'],      0.52),
    # Dengue clásico
    (E['Dengue clásico'], T['Dolor de cabeza'],          0.88),
    (E['Dengue clásico'], T['Mialgia'],                  0.92),
    (E['Dengue clásico'], T['Artralgias'],               0.92),
    (E['Dengue clásico'], T['Fatiga'],                   0.82),
    (E['Dengue clásico'], T['Náuseas'],                  0.65),
    (E['Dengue clásico'], T['Vómito'],                   0.58),
    (E['Dengue clásico'], T['Fotofobia'],                0.70),
    # Gastroenteritis viral
    (E['Gastroenteritis viral'], T['Vómito'],            0.92),
    (E['Gastroenteritis viral'], T['Diarrea'],           0.88),
    (E['Gastroenteritis viral'], T['Dolor abdominal'],   0.88),
    (E['Gastroenteritis viral'], T['Náuseas'],           0.82),
    (E['Gastroenteritis viral'], T['Fatiga'],            0.60),
    (E['Gastroenteritis viral'], T['Mialgia'],           0.45),
    # Reflujo gastroesofágico
    (E['Reflujo gastroesofágico'], T['Regurgitación'],   0.88),
    (E['Reflujo gastroesofágico'], T['Dolor retroesternal'],0.82),
    (E['Reflujo gastroesofágico'], T['Tos seca'],        0.72),
    (E['Reflujo gastroesofágico'], T['Tos nocturna'],    0.68),
    (E['Reflujo gastroesofágico'], T['Odinofagia'],      0.52),
    (E['Reflujo gastroesofágico'], T['Náuseas'],         0.60),
    # Sarcoidosis pulmonar
    (E['Sarcoidosis pulmonar'], T['Disnea'],             0.78),
    (E['Sarcoidosis pulmonar'], T['Fatiga'],             0.82),
    (E['Sarcoidosis pulmonar'], T['Tos seca'],           0.62),
    (E['Sarcoidosis pulmonar'], T['Pérdida de peso'],    0.65),
    (E['Sarcoidosis pulmonar'], T['Dolor de cabeza'],    0.48),
]

conn.executemany(
    "INSERT OR IGNORE INTO sintoma_enfermedad(id_enfermedad,id_sintoma,peso_inferencia) VALUES(?,?,?)",
    sintoma_rel
)
conn.commit()
print(f"  ✓ {len(sintoma_rel)} relaciones síntoma-enfermedad insertadas")

# ─────────────────────────────────────────────
# PRUEBAS POR ENFERMEDAD (selección representativa)
# ─────────────────────────────────────────────
prueba_rel = [
    (E['Resfriado común'],            PM['Biometría hemática'],          'Leucopenia o normal'),
    (E['Influenza A'],                PM['Biometría hemática'],          'Leucopenia, linfocitosis'),
    (E['Influenza A'],                PM['PCR Influenza'],               'Positivo Influenza A'),
    (E['Influenza B'],                PM['Biometría hemática'],          'Leucopenia'),
    (E['Influenza B'],                PM['PCR Influenza'],               'Positivo Influenza B'),
    (E['COVID-19'],                   PM['Biometría hemática'],          'Linfopenia, PCR elevada'),
    (E['COVID-19'],                   PM['PCR COVID-19'],                'Positivo SARS-CoV-2'),
    (E['COVID-19'],                   PM['TAC de tórax'],                'Vidrio deslustrado bilateral'),
    (E['Faringitis aguda viral'],     PM['Biometría hemática'],          'Normal o leucocitosis leve'),
    (E['Faringitis estreptocócica'], PM['Cultivo exudado faríngeo'],    'Streptococcus grupo A'),
    (E['Faringitis estreptocócica'], PM['Antiestreptolisinas (ASTO)'],  'ASTO > 200 UI'),
    (E['Amigdalitis aguda'],          PM['Cultivo exudado faríngeo'],    'Streptococcus grupo A posible'),
    (E['Sinusitis aguda'],            PM['Rx senos paranasales'],        'Opacificación sinusal'),
    (E['Sinusitis aguda'],            PM['TAC senos paranasales'],       'Nivel hidroaéreo'),
    (E['Sinusitis crónica'],          PM['TAC senos paranasales'],       'Opacificación crónica'),
    (E['Bronquitis aguda'],           PM['Biometría hemática'],          'Leucocitosis leve o normal'),
    (E['Neumonía bacteriana'],        PM['Biometría hemática'],          'Leucocitosis > 12,000 neutrofilia'),
    (E['Neumonía bacteriana'],        PM['Rx tórax'],                    'Consolidación lobar'),
    (E['Neumonía bacteriana'],        PM['Hemocultivo'],                 'Cultivo positivo en graves'),
    (E['Neumonía neumocócica'],       PM['Antígeno neumocócico'],        'Positivo en orina'),
    (E['Neumonía neumocócica'],       PM['Rx tórax'],                    'Consolidación lobar, broncograma aéreo'),
    (E['Neumonía viral'],             PM['Biometría hemática'],          'Leucopenia, linfocitosis'),
    (E['Neumonía atípica'],           PM['PCR Mycoplasma'],              'PCR Mycoplasma positivo'),
    (E['Neumonía atípica'],           PM['Rx tórax'],                    'Infiltrado intersticial difuso'),
    (E['Absceso pulmonar'],           PM['TAC de tórax'],                'Cavidad necrótica con nivel hidroaéreo'),
    (E['Pleuritis'],                  PM['Ecografía pleural'],           'Derrame paraneumónico'),
    (E['Empiema pleural'],            PM['Toracocentesis'],              'Exudado pH < 7.2, glucosa baja'),
    (E['Empiema pleural'],            PM['Ecografía pleural'],           'Derrame ecogénico loculado'),
    (E['Tuberculosis pulmonar'],      PM['BAAR (baciloscopia)'],         'BAAR positivo en 2+ muestras'),
    (E['Tuberculosis pulmonar'],      PM['Prueba tuberculina (PPD)'],    'PPD > 10 mm en inmunocompetentes'),
    (E['Tuberculosis pulmonar'],      PM['TAC de tórax'],                'Infiltrado apical, cavitación'),
    (E['Asma bronquial'],             PM['Peak flow'],                   'Peak flow < 80%, reversible'),
    (E['Asma bronquial'],             PM['Prueba de broncoprovocación'], 'PC20 < 8 mg/mL'),
    (E['Asma alérgica'],              PM['IgE total y específica'],      'IgE total elevada, específica positiva'),
    (E['Asma alérgica'],              PM['Prueba alérgenos Prick'],      'Prick test positivo a alérgenos'),
    (E['EPOC'],                       PM['Espirometría'],                'FEV1/FVC < 0.70 post-broncodilatador'),
    (E['EPOC'],                       PM['Gasometría arterial'],         'Hipoxemia, hipercapnia en avanzado'),
    (E['Bronquitis crónica'],         PM['Espirometría'],                'Obstrucción leve-moderada'),
    (E['Enfisema pulmonar'],          PM['Espirometría'],                'VR aumentado, CPT aumentada'),
    (E['Enfisema pulmonar'],          PM['TAC de tórax'],                'Hiperinsuflación, bulas, diafragmas aplanados'),
    (E['Fibrosis pulmonar idiopática'],PM['TAC de tórax'],              'Patrón vidrio deslustrado, panal de abeja'),
    (E['Rinitis alérgica'],           PM['IgE total y específica'],      'IgE total elevada'),
    (E['Rinitis alérgica'],           PM['Prueba alérgenos Prick'],      'Prick test positivo'),
    (E['Tromboembolismo pulmonar'],   PM['Dímero D'],                    'Dímero D > 500 ng/mL'),
    (E['Tromboembolismo pulmonar'],   PM['Angiotomografía pulmonar'],    'Defecto de llenado arterias pulmonares'),
    (E['Tromboembolismo pulmonar'],   PM['Gasometría arterial'],         'Hipoxemia con alcalosis respiratoria'),
    (E['Edema pulmonar agudo'],       PM['Gasometría arterial'],         'Hipoxemia severa'),
    (E['SDRA'],                       PM['Gasometría arterial'],         'PaO2/FiO2 < 200 mmHg'),
    (E['SDRA'],                       PM['TAC de tórax'],                'Infiltrados bilaterales difusos'),
    (E['Cáncer pulmón células pequeñas'],  PM['Citología de esputo'],   'Células en avena en citología'),
    (E['Cáncer pulmón células pequeñas'],  PM['Broncoscopía'],          'Masa endobronquial'),
    (E['Cáncer pulmón no células pequeñas'],PM['Citología de esputo'],  'Adenocarcinoma o escamoso'),
    (E['Cáncer pulmón no células pequeñas'],PM['Broncoscopía'],         'Lesión endobronquial'),
    (E['Mesotelioma pleural'],        PM['Biopsia pleural'],             'Células mesoteliales malignas'),
    (E['Mononucleosis infecciosa'],   PM['Monospot (Paul-Bunnell)'],     'Monospot positivo'),
    (E['Mononucleosis infecciosa'],   PM['Biometría hemática'],          'Linfocitos atípicos > 10%'),
    (E['Dengue clásico'],             PM['Biometría hemática'],          'Leucopenia, trombocitopenia < 100,000'),
    (E['Gastroenteritis viral'],      PM['Biometría hemática'],          'Normal o leucopenia leve'),
    (E['Sarcoidosis pulmonar'],       PM['TAC de tórax'],                'Adenopatías hiliares bilaterales'),
]

conn.executemany(
    "INSERT OR IGNORE INTO prueba_enfermedad(id_enfermedad,id_prueba,resultado_esperado) VALUES(?,?,?)",
    prueba_rel
)
conn.commit()
print(f"  ✓ {len(prueba_rel)} relaciones prueba-enfermedad insertadas")

# ─────────────────────────────────────────────
# RESUMEN FINAL
# ─────────────────────────────────────────────
print()
print("=" * 55)
print("CARGA COMPLETADA — RESUMEN")
print("=" * 55)
print(f"  Enfermedades:               {db.fetchone('SELECT COUNT(*) AS n FROM enfermedad')['n']:>4}")
print(f"  Signos vitales:             {db.fetchone('SELECT COUNT(*) AS n FROM signo')['n']:>4}")
print(f"  Síntomas:                   {db.fetchone('SELECT COUNT(*) AS n FROM sintoma')['n']:>4}")
print(f"  Pruebas de laboratorio:     {db.fetchone('SELECT COUNT(*) AS n FROM prueba_laboratorio')['n']:>4}")
print(f"  Relaciones signo-enf:       {db.fetchone('SELECT COUNT(*) AS n FROM signo_enfermedad')['n']:>4}")
print(f"  Relaciones síntoma-enf:     {db.fetchone('SELECT COUNT(*) AS n FROM sintoma_enfermedad')['n']:>4}")
print(f"  Relaciones prueba-enf:      {db.fetchone('SELECT COUNT(*) AS n FROM prueba_enfermedad')['n']:>4}")
print()
print("  Lista de enfermedades:")
for e in db.fetchall("SELECT id_enfermedad, nombre, codigo_cie10 FROM enfermedad ORDER BY id_enfermedad"):
    print(f"    {e['id_enfermedad']:2d}. {e['nombre']:<45} [{e['codigo_cie10']}]")
