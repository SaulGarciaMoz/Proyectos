"""
db/database.py
Módulo de conexión y gestión de la base de datos SQLite.
Patrón Singleton para una sola conexión durante la sesión.
"""

import sqlite3
import os
import hashlib

DB_PATH = os.path.join(os.path.dirname(__file__), "meddiag.db")
SCHEMA_PATH = os.path.join(os.path.dirname(__file__), "schema.sql")


class Database:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._conn = None
        return cls._instance

    def connect(self):
        if self._conn is None:
            self._conn = sqlite3.connect(DB_PATH)
            self._conn.row_factory = sqlite3.Row
            self._conn.execute("PRAGMA foreign_keys = ON")
            self._init_schema()
        return self._conn

    def _init_schema(self):
        """Crea tablas e inserta datos demo si la BD no existe."""
        with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
            sql = f.read()
        self._conn.executescript(sql)
        self._conn.commit()

    def execute(self, query, params=()):
        conn = self.connect()
        cur = conn.execute(query, params)
        conn.commit()
        return cur

    def fetchall(self, query, params=()):
        cur = self.execute(query, params)
        return [dict(row) for row in cur.fetchall()]

    def fetchone(self, query, params=()):
        cur = self.execute(query, params)
        row = cur.fetchone()
        return dict(row) if row else None

    def close(self):
        if self._conn:
            self._conn.close()
            self._conn = None
            Database._instance = None


def hash_password(password: str) -> str:
    """SHA-256 simple. En producción usar bcrypt."""
    return hashlib.sha256(password.encode()).hexdigest()


def get_db() -> Database:
    db = Database()
    db.connect()
    return db
