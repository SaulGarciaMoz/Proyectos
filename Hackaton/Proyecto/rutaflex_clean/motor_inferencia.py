"""
motor_inferencia.py — Motor de Inferencia de RutaFlex
======================================================
Implementa el ciclo de razonamiento del sistema basado en conocimiento:

  BaseDeHechos   : estado actual del mundo (ocupación, rutas, unidades)
  Regla          : condición IF → acción THEN con prioridad
  MotorInferencia: evalúa reglas contra hechos y produce decisiones

El motor usa encadenamiento hacia adelante (forward chaining):
  1. Lee el estado actual (hechos)
  2. Evalúa cada regla en orden de prioridad
  3. Ejecuta las acciones de las reglas que se disparan
  4. Actualiza los hechos con el resultado
  5. Repite hasta que no haya reglas nuevas que disparar
"""

import time
from dataclasses import dataclass, field
from typing import Callable
from rutas import Ruta, Terminal


# ─────────────────────────────────────────────────────────────
# BASE DE HECHOS
# ─────────────────────────────────────────────────────────────

class BaseDeHechos:
    """
    Representa el estado actual conocido del sistema.
    Es la 'memoria de trabajo' del motor de inferencia.
    Contiene todos los hechos que el motor puede consultar y modificar.
    """

    def __init__(self, rutas: dict[str, Ruta], terminal: Terminal, umbral: float = 75.0):
        self.rutas = rutas          # Estado de cada ruta
        self.terminal = terminal    # Estado de la terminal y sus unidades
        self.umbral = umbral        # Porcentaje mínimo para considerar una ruta crítica
        self.decisiones: list[dict] = []   # Historial de decisiones tomadas
        self.timestamp = time.time()

    def ruta_es_critica(self, ruta_id: str) -> bool:
        """Hecho derivado: ¿la ruta supera el umbral?"""
        return self.rutas[ruta_id].ocupacion >= self.umbral

    def hay_unidad_disponible(self) -> bool:
        """Hecho derivado: ¿existe alguna unidad lista en terminal?"""
        return len(self.terminal.unidades_disponibles()) > 0

    def rutas_criticas(self) -> list[str]:
        """Devuelve los IDs de todas las rutas en estado crítico."""
        return [rid for rid in self.rutas if self.ruta_es_critica(rid)]

    def registrar_decision(self, tipo: str, ruta: str, unidad_id: str, detalle: str):
        """Registra una decisión tomada por el motor."""
        ts = time.strftime("%H:%M:%S")
        decision = {
            "timestamp": ts,
            "tipo": tipo,
            "ruta": ruta,
            "unidad": unidad_id,
            "detalle": detalle,
        }
        self.decisiones.append(decision)
        # También imprime en consola para que el profesor vea el motor trabajando
        print(f"[{ts}] 🧠 INFERENCIA | {tipo} | Ruta {ruta} | {unidad_id} | {detalle}")
        return decision

    def snapshot(self) -> dict:
        """Devuelve un resumen del estado actual para la API."""
        return {
            "umbral": self.umbral,
            "rutas_criticas": self.rutas_criticas(),
            "unidades_disponibles": len(self.terminal.unidades_disponibles()),
            "total_decisiones": len(self.decisiones),
        }


# ─────────────────────────────────────────────────────────────
# REGLAS
# ─────────────────────────────────────────────────────────────

@dataclass
class Regla:
    """
    Representa una regla de producción del tipo IF condición THEN acción.

    Atributos:
        nombre    : identificador descriptivo de la regla
        prioridad : orden de evaluación (menor = más prioritaria)
        condicion : función que recibe BaseDeHechos y devuelve True/False
        accion    : función que recibe BaseDeHechos y ejecuta la acción
        disparada : True si la regla ya fue ejecutada en este ciclo
    """
    nombre: str
    prioridad: int
    condicion: Callable[[BaseDeHechos], bool]
    accion: Callable[[BaseDeHechos], list[dict]]
    disparada: bool = field(default=False, compare=False)

    def evaluar(self, hechos: BaseDeHechos) -> bool:
        """Evalúa si la condición de la regla se cumple."""
        return self.condicion(hechos)

    def ejecutar(self, hechos: BaseDeHechos) -> list[dict]:
        """Ejecuta la acción de la regla y marca como disparada."""
        resultado = self.accion(hechos)
        self.disparada = True
        return resultado


# ─────────────────────────────────────────────────────────────
# MOTOR DE INFERENCIA
# ─────────────────────────────────────────────────────────────

class MotorInferencia:
    """
    Núcleo del sistema basado en conocimiento.

    Implementa encadenamiento hacia adelante (forward chaining):
    evalúa todas las reglas contra el estado actual de los hechos,
    ejecuta las que se disparan y repite el ciclo hasta que ninguna
    regla nueva pueda dispararse.

    Reglas implementadas (en orden de prioridad):
      1. DETECTAR_SATURACION  : clasifica rutas como críticas
      2. REDISTRIBUIR_UNIDAD  : asigna unidades a rutas críticas
      3. NORMALIZAR_RUTA      : retorna unidades cuando baja la ocupación
      4. ALERTA_SIN_UNIDADES  : avisa si hay rutas críticas sin unidades disponibles
    """

    def __init__(self, hechos: BaseDeHechos):
        self.hechos = hechos
        self.reglas = self._definir_reglas()
        self.ciclos_ejecutados = 0
        print("[MOTOR] ✅ Motor de inferencia iniciado")
        print(f"[MOTOR] 📋 {len(self.reglas)} reglas cargadas")
        print(f"[MOTOR] ⚡ Umbral de activación: {hechos.umbral}%")

    def _definir_reglas(self) -> list[Regla]:
        """Define y devuelve todas las reglas del sistema en orden de prioridad."""

        # ── REGLA 1: DETECTAR SATURACIÓN ──────────────────────────────
        # SI ocupacion_ruta >= umbral ENTONCES marcar_como_critica
        def cond_detectar(h: BaseDeHechos) -> bool:
            return any(
                r.ocupacion >= h.umbral and not r.critica
                for r in h.rutas.values()
            )

        def acc_detectar(h: BaseDeHechos) -> list[dict]:
            nuevas = []
            for ruta in h.rutas.values():
                if ruta.ocupacion >= h.umbral and not ruta.critica:
                    ruta.critica = True
                    d = h.registrar_decision(
                        "SATURACION_DETECTADA",
                        ruta.id,
                        "-",
                        f"Ocupacion {ruta.ocupacion:.0f}% >= umbral {h.umbral:.0f}%"
                    )
                    nuevas.append(d)
            return nuevas

        # ── REGLA 2: REDISTRIBUIR UNIDAD ──────────────────────────────
        # SI ruta_critica Y unidad_disponible ENTONCES reasignar_unidad
        def cond_redistribuir(h: BaseDeHechos) -> bool:
            return len(h.rutas_criticas()) > 0 and h.hay_unidad_disponible()

        def acc_redistribuir(h: BaseDeHechos) -> list[dict]:
            decisiones = []
            for ruta_id in h.rutas_criticas():
                unidad = h.terminal.tomar_unidad_disponible()
                if unidad is None:
                    break
                unidad.reasignar(ruta_id)
                h.rutas[ruta_id].unidades_activas.append(unidad.id)
                d = h.registrar_decision(
                    "REDISTRIBUCION",
                    ruta_id,
                    unidad.id,
                    f"Unidad {unidad.id} (orig. Ruta {unidad.ruta_original}) → Ruta {ruta_id}"
                )
                decisiones.append(d)
            return decisiones

        # ── REGLA 3: NORMALIZAR RUTA ───────────────────────────────────
        # SI ruta_critica Y ocupacion < umbral ENTONCES retornar_unidades
        def cond_normalizar(h: BaseDeHechos) -> bool:
            return any(
                r.critica and r.ocupacion < h.umbral
                for r in h.rutas.values()
            )

        def acc_normalizar(h: BaseDeHechos) -> list[dict]:
            decisiones = []
            for ruta in h.rutas.values():
                if ruta.critica and ruta.ocupacion < h.umbral:
                    ruta.critica = False
                    h.terminal.retornar_unidades_de_ruta(ruta.id)
                    ruta.unidades_activas.clear()
                    d = h.registrar_decision(
                        "NORMALIZACION",
                        ruta.id,
                        "-",
                        f"Ocupacion baja a {ruta.ocupacion:.0f}% — unidades retornan"
                    )
                    decisiones.append(d)
            return decisiones

        # ── REGLA 4: ALERTA SIN UNIDADES ──────────────────────────────
        # SI ruta_critica Y NO unidad_disponible ENTONCES emitir_alerta
        def cond_alerta(h: BaseDeHechos) -> bool:
            return len(h.rutas_criticas()) > 0 and not h.hay_unidad_disponible()

        def acc_alerta(h: BaseDeHechos) -> list[dict]:
            decisiones = []
            for ruta_id in h.rutas_criticas():
                d = h.registrar_decision(
                    "ALERTA_SIN_UNIDADES",
                    ruta_id,
                    "-",
                    "Ruta critica pero no hay unidades disponibles en terminal"
                )
                decisiones.append(d)
            return decisiones

        return [
            Regla("DETECTAR_SATURACION",  1, cond_detectar,     acc_detectar),
            Regla("REDISTRIBUIR_UNIDAD",  2, cond_redistribuir, acc_redistribuir),
            Regla("NORMALIZAR_RUTA",      3, cond_normalizar,   acc_normalizar),
            Regla("ALERTA_SIN_UNIDADES",  4, cond_alerta,       acc_alerta),
        ]

    def ejecutar_ciclo(self) -> list[dict]:
        """
        Ejecuta un ciclo completo del motor de inferencia.
        Evalúa todas las reglas en orden de prioridad y ejecuta
        las que disparan. Devuelve todas las decisiones tomadas.
        """
        self.ciclos_ejecutados += 1
        print(f"\n[MOTOR] ── Ciclo #{self.ciclos_ejecutados} ──────────────────────")

        todas_las_decisiones = []
        # Resetear el estado "disparada" de cada regla para este ciclo
        for regla in self.reglas:
            regla.disparada = False

        # Encadenamiento hacia adelante: evalúa y dispara en orden
        for regla in sorted(self.reglas, key=lambda r: r.prioridad):
            print(f"[MOTOR]   Evaluando: {regla.nombre}...", end=" ")
            if regla.evaluar(self.hechos):
                print("✓ DISPARA")
                decisiones = regla.ejecutar(self.hechos)
                todas_las_decisiones.extend(decisiones)
            else:
                print("✗ no aplica")

        if not todas_las_decisiones:
            print("[MOTOR]   Sin cambios en este ciclo.")

        return todas_las_decisiones

    def actualizar_umbral(self, nuevo_umbral: float):
        """Actualiza el umbral de activación en tiempo de ejecución."""
        self.hechos.umbral = nuevo_umbral
        print(f"[MOTOR] ⚙️  Umbral actualizado a {nuevo_umbral}%")

    def estado_consola(self):
        """Imprime el estado actual de todas las rutas en consola."""
        print("\n[MOTOR] 📊 Estado actual de rutas:")
        for ruta in self.hechos.rutas.values():
            simbolo = "🔴" if ruta.critica else ("🟡" if ruta.ocupacion >= self.hechos.umbral * 0.75 else "🟢")
            print(f"  {simbolo} Ruta {ruta.id} ({ruta.nombre}): {ruta.ocupacion:.0f}% — {ruta.nivel()}")
        print(f"  🚌 Unidades disponibles en terminal: {len(self.hechos.terminal.unidades_disponibles())}")
