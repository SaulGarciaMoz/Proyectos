"""
motor/inferencia.py
============================================================
MOTOR DE INFERENCIA DIAGNÓSTICA — Sistema Basado en Reglas
============================================================

Algoritmo:
    1. Recibe lista de id_signo y/o id_sintoma presentes en el paciente.
    2. Para cada enfermedad en el catálogo calcula un SCORE ponderado:
         score = Σ peso_inferencia de signos/síntomas coincidentes
                 ─────────────────────────────────────────────────
                 Σ peso máximo posible para esa enfermedad
    3. Devuelve enfermedades ordenadas de mayor a menor score (%).
    4. Solo retorna enfermedades con score >= umbral mínimo (20%).

Pesos de inferencia (almacenados en BD):
    0.9 - 1.0  → Altamente específico (muy fuerte evidencia)
    0.7 - 0.8  → Moderadamente específico
    0.4 - 0.6  → Inespecífico (común en varias enfermedades)
    < 0.4      → Débil (no discriminante)
"""

from db.database import get_db

UMBRAL_MINIMO = 0.20   # 20% de coincidencia mínima para mostrar resultado


def inferir_diagnostico(
    signos_presentes: list[int],
    sintomas_presentes: list[int],
    umbral: float = UMBRAL_MINIMO
) -> list[dict]:
    """
    Parámetros
    ----------
    signos_presentes   : lista de id_signo seleccionados por el médico
    sintomas_presentes : lista de id_sintoma seleccionados por el médico
    umbral             : porcentaje mínimo (0.0 – 1.0) para incluir resultado

    Retorna
    -------
    Lista de dicts ordenada por score desc:
        {
          id_enfermedad, nombre, codigo_cie10, categoria,
          score_pct,           # 0 – 100
          signos_match,        # lista de nombres coincidentes
          sintomas_match,      # lista de nombres coincidentes
          pruebas_sugeridas    # lista de pruebas recomendadas
        }
    """
    db = get_db()

    # ── 1. Cargar todas las enfermedades ──────────────────────────────
    enfermedades = db.fetchall("""
        SELECT e.id_enfermedad, e.nombre, e.codigo_cie10,
               c.nombre AS categoria
        FROM enfermedad e
        LEFT JOIN categoria_enfermedad c USING(id_categoria)
    """)

    resultados = []

    for enf in enfermedades:
        eid = enf["id_enfermedad"]

        # ── 2. Pesos totales posibles (máximo del denominador) ────────
        pesos_signo = db.fetchall(
            "SELECT id_signo, peso_inferencia FROM signo_enfermedad WHERE id_enfermedad=?",
            (eid,)
        )
        pesos_sintoma = db.fetchall(
            "SELECT id_sintoma, peso_inferencia FROM sintoma_enfermedad WHERE id_enfermedad=?",
            (eid,)
        )

        max_score = (sum(r["peso_inferencia"] for r in pesos_signo) +
                     sum(r["peso_inferencia"] for r in pesos_sintoma))

        if max_score == 0:
            continue

        # ── 3. Pesos obtenidos (numerador) ───────────────────────────
        score_obtenido = 0.0
        signos_match = []
        sintomas_match = []

        for ps in pesos_signo:
            if ps["id_signo"] in signos_presentes:
                score_obtenido += ps["peso_inferencia"]
                nombre = db.fetchone(
                    "SELECT nombre FROM signo WHERE id_signo=?",
                    (ps["id_signo"],)
                )
                if nombre:
                    signos_match.append(nombre["nombre"])

        for ps in pesos_sintoma:
            if ps["id_sintoma"] in sintomas_presentes:
                score_obtenido += ps["peso_inferencia"]
                nombre = db.fetchone(
                    "SELECT nombre FROM sintoma WHERE id_sintoma=?",
                    (ps["id_sintoma"],)
                )
                if nombre:
                    sintomas_match.append(nombre["nombre"])

        score_pct = (score_obtenido / max_score) * 100

        if score_pct < (umbral * 100):
            continue

        # ── 4. Pruebas de laboratorio sugeridas ──────────────────────
        pruebas = db.fetchall("""
            SELECT pl.nombre, pe.resultado_esperado
            FROM prueba_enfermedad pe
            JOIN prueba_laboratorio pl USING(id_prueba)
            WHERE pe.id_enfermedad = ?
        """, (eid,))

        resultados.append({
            "id_enfermedad":   eid,
            "nombre":          enf["nombre"],
            "codigo_cie10":    enf["codigo_cie10"],
            "categoria":       enf["categoria"],
            "score_pct":       round(score_pct, 1),
            "signos_match":    signos_match,
            "sintomas_match":  sintomas_match,
            "pruebas_sugeridas": [
                {"nombre": p["nombre"], "esperado": p["resultado_esperado"]}
                for p in pruebas
            ]
        })

    # ── 5. Ordenar de mayor a menor score ────────────────────────────
    resultados.sort(key=lambda x: x["score_pct"], reverse=True)
    return resultados


def obtener_catalogo_signos() -> list[dict]:
    """Devuelve todos los signos disponibles para el formulario."""
    return get_db().fetchall(
        "SELECT id_signo, nombre, descripcion, unidad_medida FROM signo ORDER BY nombre"
    )


def obtener_catalogo_sintomas() -> list[dict]:
    """Devuelve todos los síntomas disponibles para el formulario."""
    return get_db().fetchall(
        "SELECT id_sintoma, nombre, descripcion FROM sintoma ORDER BY nombre"
    )
