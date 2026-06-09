"""
rutas.py — Modelo del dominio de RutaFlex
==========================================
Define las entidades principales del sistema:
  - Unidad   : un camión con su estado actual
  - Ruta     : una línea de transporte con su ocupación
  - Terminal : punto de salida que administra unidades disponibles
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Unidad:
    """Representa un camión del sistema de transporte."""
    id: str                          # Identificador único, ej. "U-07"
    ruta_original: str               # Ruta a la que pertenece por defecto
    ruta_actual: Optional[str] = None  # Ruta en la que opera actualmente
    disponible: bool = True          # True si está en terminal lista para salir
    redistribuida: bool = False      # True si fue reasignada temporalmente

    def __post_init__(self):
        # Al crearse, la ruta actual es la original
        if self.ruta_actual is None:
            self.ruta_actual = self.ruta_original

    def reasignar(self, nueva_ruta: str):
        """Reasigna la unidad a una nueva ruta temporalmente."""
        self.ruta_actual = nueva_ruta
        self.disponible = False
        self.redistribuida = True

    def retornar(self):
        """Regresa la unidad a su ruta original."""
        self.ruta_actual = self.ruta_original
        self.disponible = True
        self.redistribuida = False

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "ruta_original": self.ruta_original,
            "ruta_actual": self.ruta_actual,
            "disponible": self.disponible,
            "redistribuida": self.redistribuida,
        }


@dataclass
class Ruta:
    """Representa una línea de transporte público."""
    id: str                  # Identificador, ej. "A"
    nombre: str              # Nombre descriptivo, ej. "Ruta Norte"
    ocupacion: float = 0.0  # Porcentaje de ocupación 0-100
    critica: bool = False   # True cuando supera el umbral de saturación

    # Unidades actualmente operando en esta ruta
    unidades_activas: list = field(default_factory=list)

    def actualizar_ocupacion(self, valor: float):
        """Actualiza el nivel de ocupación de la ruta."""
        self.ocupacion = max(0.0, min(100.0, valor))

    def nivel(self) -> str:
        """Devuelve el nivel de saturación como texto."""
        if self.ocupacion >= 75:
            return "CRITICO"
        elif self.ocupacion >= 50:
            return "MODERADO"
        return "NORMAL"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "nombre": self.nombre,
            "ocupacion": round(self.ocupacion, 1),
            "critica": self.critica,
            "nivel": self.nivel(),
            "unidades_activas": len(self.unidades_activas),
        }


class Terminal:
    """
    Punto central de salida de unidades.
    Administra qué unidades están disponibles para ser redistribuidas.
    """

    def __init__(self):
        self.unidades: dict[str, Unidad] = {}
        self._inicializar_flota()

    def _inicializar_flota(self):
        """Crea la flota inicial de unidades en la terminal."""
        flota = [
            Unidad("U-01", "A"), Unidad("U-02", "A"), Unidad("U-03", "A"),
            Unidad("U-04", "B"), Unidad("U-05", "B"), Unidad("U-06", "B"),
            Unidad("U-07", "A"), Unidad("U-08", "A"),  # extra disponibles
            Unidad("U-09", "A"), Unidad("U-10", "A"),
            Unidad("U-11", "B"), Unidad("U-12", "A"),
        ]
        for u in flota:
            self.unidades[u.id] = u

    def unidades_disponibles(self) -> list[Unidad]:
        """Devuelve unidades que están en terminal y listas para salir."""
        return [u for u in self.unidades.values() if u.disponible]

    def tomar_unidad_disponible(self) -> Optional[Unidad]:
        """Toma la primera unidad disponible de la terminal."""
        disponibles = self.unidades_disponibles()
        return disponibles[0] if disponibles else None

    def retornar_unidades_de_ruta(self, ruta_id: str):
        """Regresa a la terminal todas las unidades redistribuidas de una ruta."""
        for u in self.unidades.values():
            if u.redistribuida and u.ruta_actual == ruta_id:
                u.retornar()

    def to_dict(self) -> dict:
        return {
            "total_unidades": len(self.unidades),
            "disponibles": len(self.unidades_disponibles()),
            "redistribuidas": sum(1 for u in self.unidades.values() if u.redistribuida),
            "unidades": [u.to_dict() for u in self.unidades.values()],
        }
