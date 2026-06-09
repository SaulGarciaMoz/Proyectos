"""
utils/sesion.py
Gestión de la sesión activa del usuario (estado global de la app).
"""


class Sesion:
    """Almacena al usuario autenticado durante la ejecución."""
    _usuario = None

    @classmethod
    def iniciar(cls, usuario: dict):
        cls._usuario = usuario

    @classmethod
    def cerrar(cls):
        cls._usuario = None

    @classmethod
    def activo(cls) -> bool:
        return cls._usuario is not None

    @classmethod
    def usuario(cls) -> dict | None:
        return cls._usuario

    @classmethod
    def rol(cls) -> str | None:
        return cls._usuario.get("rol") if cls._usuario else None

    @classmethod
    def id_usuario(cls) -> int | None:
        return cls._usuario.get("id_usuario") if cls._usuario else None

    @classmethod
    def nombre_completo(cls) -> str:
        if not cls._usuario:
            return "Sin sesión"
        return f"{cls._usuario.get('nombre','')} {cls._usuario.get('apellido','')}".strip()
