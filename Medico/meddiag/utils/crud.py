"""
utils/crud.py
============================================================
OPERACIONES CRUD — Todas las entidades del sistema
============================================================
Cada clase expone: crear(), obtener(), listar(), actualizar(), eliminar()
"""

from db.database import get_db, hash_password
import sqlite3


# ══════════════════════════════════════════════════════════
#  USUARIOS
# ══════════════════════════════════════════════════════════

class CRUDUsuario:

    @staticmethod
    def crear(nombre, apellido, email, password, rol):
        db = get_db()
        try:
            db.execute(
                "INSERT INTO usuario(nombre,apellido,email,password_hash,rol) VALUES(?,?,?,?,?)",
                (nombre, apellido, email, hash_password(password), rol)
            )
            return {"ok": True, "msg": "Usuario creado correctamente."}
        except sqlite3.IntegrityError:
            return {"ok": False, "msg": "El email ya está registrado."}

    @staticmethod
    def listar():
        return get_db().fetchall("""
            SELECT u.id_usuario, u.nombre, u.apellido, u.email,
                   u.rol, u.fecha_registro, u.activo,
                   m.cedula_profesional,
                   e.nombre AS especialidad
            FROM usuario u
            LEFT JOIN medico m ON m.id_usuario = u.id_usuario
            LEFT JOIN especialidad e ON e.id_especialidad = m.id_especialidad
            ORDER BY u.id_usuario
        """)

    @staticmethod
    def obtener(id_usuario):
        return get_db().fetchone(
            "SELECT * FROM usuario WHERE id_usuario=?", (id_usuario,)
        )

    @staticmethod
    def actualizar(id_usuario, nombre, apellido, email, rol, activo):
        get_db().execute(
            "UPDATE usuario SET nombre=?,apellido=?,email=?,rol=?,activo=? WHERE id_usuario=?",
            (nombre, apellido, email, rol, activo, id_usuario)
        )
        return {"ok": True, "msg": "Usuario actualizado."}

    @staticmethod
    def eliminar(id_usuario):
        get_db().execute("UPDATE usuario SET activo=0 WHERE id_usuario=?", (id_usuario,))
        return {"ok": True, "msg": "Usuario desactivado."}

    @staticmethod
    def autenticar(email, password, rol):
        user = get_db().fetchone(
            "SELECT * FROM usuario WHERE email=? AND password_hash=? AND rol=? AND activo=1",
            (email, hash_password(password), rol)
        )
        return user


# ══════════════════════════════════════════════════════════
#  MÉDICOS
# ══════════════════════════════════════════════════════════

class CRUDMedico:

    @staticmethod
    def crear(id_usuario, cedula, id_especialidad, telefono):
        db = get_db()
        try:
            db.execute(
                "INSERT INTO medico(id_usuario,cedula_profesional,id_especialidad,telefono) VALUES(?,?,?,?)",
                (id_usuario, cedula, id_especialidad, telefono)
            )
            return {"ok": True, "msg": "Médico registrado."}
        except sqlite3.IntegrityError:
            return {"ok": False, "msg": "Cédula ya registrada o usuario ya tiene perfil médico."}

    @staticmethod
    def listar():
        return get_db().fetchall("""
            SELECT m.id_medico, u.nombre, u.apellido, u.email,
                   m.cedula_profesional, e.nombre AS especialidad, m.telefono
            FROM medico m
            JOIN usuario u ON u.id_usuario = m.id_usuario
            JOIN especialidad e ON e.id_especialidad = m.id_especialidad
            ORDER BY u.apellido
        """)

    @staticmethod
    def obtener(id_medico):
        return get_db().fetchone("""
            SELECT m.*, u.nombre, u.apellido, u.email, e.nombre AS especialidad
            FROM medico m JOIN usuario u USING(id_usuario)
            JOIN especialidad e USING(id_especialidad)
            WHERE m.id_medico=?
        """, (id_medico,))

    @staticmethod
    def actualizar(id_medico, cedula, id_especialidad, telefono):
        get_db().execute(
            "UPDATE medico SET cedula_profesional=?,id_especialidad=?,telefono=? WHERE id_medico=?",
            (cedula, id_especialidad, telefono, id_medico)
        )
        return {"ok": True, "msg": "Médico actualizado."}

    @staticmethod
    def eliminar(id_medico):
        row = get_db().fetchone("SELECT id_usuario FROM medico WHERE id_medico=?", (id_medico,))
        if row:
            get_db().execute("UPDATE usuario SET activo=0 WHERE id_usuario=?", (row["id_usuario"],))
        return {"ok": True, "msg": "Médico desactivado."}


# ══════════════════════════════════════════════════════════
#  PACIENTES
# ══════════════════════════════════════════════════════════

class CRUDPaciente:

    @staticmethod
    def crear(id_medico, nombre, apellido, fecha_nac, sexo, curp, telefono, email):
        db = get_db()
        try:
            db.execute("""
                INSERT INTO paciente(id_medico_creador,nombre,apellido,fecha_nacimiento,sexo,curp,telefono,email)
                VALUES(?,?,?,?,?,?,?,?)
            """, (id_medico, nombre, apellido, fecha_nac, sexo, curp, telefono, email))
            return {"ok": True, "msg": "Paciente registrado."}
        except sqlite3.IntegrityError:
            return {"ok": False, "msg": "CURP ya registrado."}

    @staticmethod
    def listar(id_medico=None):
        if id_medico:
            return get_db().fetchall(
                "SELECT * FROM paciente WHERE id_medico_creador=? ORDER BY apellido",
                (id_medico,)
            )
        return get_db().fetchall("SELECT * FROM paciente ORDER BY apellido")

    @staticmethod
    def obtener(id_paciente):
        return get_db().fetchone("SELECT * FROM paciente WHERE id_paciente=?", (id_paciente,))

    @staticmethod
    def actualizar(id_paciente, nombre, apellido, fecha_nac, sexo, telefono, email):
        get_db().execute(
            "UPDATE paciente SET nombre=?,apellido=?,fecha_nacimiento=?,sexo=?,telefono=?,email=? WHERE id_paciente=?",
            (nombre, apellido, fecha_nac, sexo, telefono, email, id_paciente)
        )
        return {"ok": True, "msg": "Paciente actualizado."}

    @staticmethod
    def eliminar(id_paciente):
        get_db().execute("DELETE FROM paciente WHERE id_paciente=?", (id_paciente,))
        return {"ok": True, "msg": "Paciente eliminado."}


# ══════════════════════════════════════════════════════════
#  ENFERMEDADES
# ══════════════════════════════════════════════════════════

class CRUDEnfermedad:

    @staticmethod
    def crear(nombre, descripcion, cie10, id_categoria, id_usuario):
        db = get_db()
        try:
            db.execute(
                "INSERT INTO enfermedad(nombre,descripcion,codigo_cie10,id_categoria,id_usuario_registro) VALUES(?,?,?,?,?)",
                (nombre, descripcion, cie10, id_categoria, id_usuario)
            )
            return {"ok": True, "msg": "Enfermedad registrada."}
        except sqlite3.IntegrityError:
            return {"ok": False, "msg": "Nombre o código CIE-10 ya existe."}

    @staticmethod
    def listar():
        return get_db().fetchall("""
            SELECT e.*, c.nombre AS categoria
            FROM enfermedad e
            LEFT JOIN categoria_enfermedad c USING(id_categoria)
            ORDER BY e.nombre
        """)

    @staticmethod
    def obtener(id_enfermedad):
        return get_db().fetchone(
            "SELECT * FROM enfermedad WHERE id_enfermedad=?", (id_enfermedad,)
        )

    @staticmethod
    def actualizar(id_enfermedad, nombre, descripcion, cie10, id_categoria):
        get_db().execute(
            "UPDATE enfermedad SET nombre=?,descripcion=?,codigo_cie10=?,id_categoria=? WHERE id_enfermedad=?",
            (nombre, descripcion, cie10, id_categoria, id_enfermedad)
        )
        return {"ok": True, "msg": "Enfermedad actualizada."}

    @staticmethod
    def eliminar(id_enfermedad):
        get_db().execute("DELETE FROM enfermedad WHERE id_enfermedad=?", (id_enfermedad,))
        return {"ok": True, "msg": "Enfermedad eliminada."}

    @staticmethod
    def agregar_signo(id_enfermedad, id_signo, peso):
        try:
            get_db().execute(
                "INSERT OR REPLACE INTO signo_enfermedad(id_enfermedad,id_signo,peso_inferencia) VALUES(?,?,?)",
                (id_enfermedad, id_signo, peso)
            )
            return {"ok": True}
        except Exception as e:
            return {"ok": False, "msg": str(e)}

    @staticmethod
    def agregar_sintoma(id_enfermedad, id_sintoma, peso):
        try:
            get_db().execute(
                "INSERT OR REPLACE INTO sintoma_enfermedad(id_enfermedad,id_sintoma,peso_inferencia) VALUES(?,?,?)",
                (id_enfermedad, id_sintoma, peso)
            )
            return {"ok": True}
        except Exception as e:
            return {"ok": False, "msg": str(e)}


# ══════════════════════════════════════════════════════════
#  SIGNOS
# ══════════════════════════════════════════════════════════

class CRUDSigno:

    @staticmethod
    def crear(nombre, descripcion, unidad):
        try:
            get_db().execute(
                "INSERT INTO signo(nombre,descripcion,unidad_medida) VALUES(?,?,?)",
                (nombre, descripcion, unidad)
            )
            return {"ok": True, "msg": "Signo registrado."}
        except sqlite3.IntegrityError:
            return {"ok": False, "msg": "Signo ya existe."}

    @staticmethod
    def listar():
        return get_db().fetchall("SELECT * FROM signo ORDER BY nombre")

    @staticmethod
    def obtener(id_signo):
        return get_db().fetchone("SELECT * FROM signo WHERE id_signo=?", (id_signo,))

    @staticmethod
    def actualizar(id_signo, nombre, descripcion, unidad):
        get_db().execute(
            "UPDATE signo SET nombre=?,descripcion=?,unidad_medida=? WHERE id_signo=?",
            (nombre, descripcion, unidad, id_signo)
        )
        return {"ok": True, "msg": "Signo actualizado."}

    @staticmethod
    def eliminar(id_signo):
        get_db().execute("DELETE FROM signo WHERE id_signo=?", (id_signo,))
        return {"ok": True, "msg": "Signo eliminado."}


# ══════════════════════════════════════════════════════════
#  SÍNTOMAS
# ══════════════════════════════════════════════════════════

class CRUDSintoma:

    @staticmethod
    def crear(nombre, descripcion):
        try:
            get_db().execute(
                "INSERT INTO sintoma(nombre,descripcion) VALUES(?,?)",
                (nombre, descripcion)
            )
            return {"ok": True, "msg": "Síntoma registrado."}
        except sqlite3.IntegrityError:
            return {"ok": False, "msg": "Síntoma ya existe."}

    @staticmethod
    def listar():
        return get_db().fetchall("SELECT * FROM sintoma ORDER BY nombre")

    @staticmethod
    def obtener(id_sintoma):
        return get_db().fetchone("SELECT * FROM sintoma WHERE id_sintoma=?", (id_sintoma,))

    @staticmethod
    def actualizar(id_sintoma, nombre, descripcion):
        get_db().execute(
            "UPDATE sintoma SET nombre=?,descripcion=? WHERE id_sintoma=?",
            (nombre, descripcion, id_sintoma)
        )
        return {"ok": True, "msg": "Síntoma actualizado."}

    @staticmethod
    def eliminar(id_sintoma):
        get_db().execute("DELETE FROM sintoma WHERE id_sintoma=?", (id_sintoma,))
        return {"ok": True, "msg": "Síntoma eliminado."}


# ══════════════════════════════════════════════════════════
#  DIAGNÓSTICOS
# ══════════════════════════════════════════════════════════

class CRUDDiagnostico:

    @staticmethod
    def crear(id_paciente, id_medico, id_enfermedad, observaciones):
        db = get_db()
        db.execute(
            "INSERT INTO diagnostico(id_paciente,id_medico,id_enfermedad,observaciones) VALUES(?,?,?,?)",
            (id_paciente, id_medico, id_enfermedad, observaciones)
        )
        # Registrar en historial automáticamente
        diag_id = db.fetchone("SELECT last_insert_rowid() AS id")["id"]
        db.execute(
            "INSERT INTO historial_medico(id_paciente,id_diagnostico,descripcion,tipo_evento) VALUES(?,?,?,?)",
            (id_paciente, diag_id, f"Diagnóstico registrado (id={diag_id})", "diagnostico")
        )
        return {"ok": True, "msg": "Diagnóstico registrado.", "id_diagnostico": diag_id}

    @staticmethod
    def listar(id_paciente=None, id_medico=None):
        where, params = [], []
        if id_paciente:
            where.append("d.id_paciente=?"); params.append(id_paciente)
        if id_medico:
            where.append("d.id_medico=?"); params.append(id_medico)
        cond = ("WHERE " + " AND ".join(where)) if where else ""
        return get_db().fetchall(f"""
            SELECT d.*, e.nombre AS enfermedad, e.codigo_cie10,
                   p.nombre||' '||p.apellido AS paciente,
                   u.nombre||' '||u.apellido AS medico
            FROM diagnostico d
            JOIN enfermedad e USING(id_enfermedad)
            JOIN paciente p USING(id_paciente)
            JOIN medico m USING(id_medico)
            JOIN usuario u ON u.id_usuario=m.id_usuario
            {cond} ORDER BY d.fecha DESC
        """, params)

    @staticmethod
    def obtener(id_diagnostico):
        return get_db().fetchone(
            "SELECT * FROM diagnostico WHERE id_diagnostico=?", (id_diagnostico,)
        )

    @staticmethod
    def actualizar_estado(id_diagnostico, estado, observaciones):
        get_db().execute(
            "UPDATE diagnostico SET estado=?,observaciones=? WHERE id_diagnostico=?",
            (estado, observaciones, id_diagnostico)
        )
        return {"ok": True, "msg": "Diagnóstico actualizado."}

    @staticmethod
    def eliminar(id_diagnostico):
        get_db().execute("DELETE FROM diagnostico WHERE id_diagnostico=?", (id_diagnostico,))
        return {"ok": True, "msg": "Diagnóstico eliminado."}


# ══════════════════════════════════════════════════════════
#  HISTORIAL MÉDICO
# ══════════════════════════════════════════════════════════

class CRUDHistorial:

    @staticmethod
    def obtener_paciente(id_paciente):
        return get_db().fetchall("""
            SELECT h.*, e.nombre AS enfermedad, e.codigo_cie10
            FROM historial_medico h
            LEFT JOIN diagnostico d USING(id_diagnostico)
            LEFT JOIN enfermedad e USING(id_enfermedad)
            WHERE h.id_paciente=?
            ORDER BY h.fecha_evento DESC
        """, (id_paciente,))

    @staticmethod
    def agregar_evento(id_paciente, id_diagnostico, descripcion, tipo):
        get_db().execute(
            "INSERT INTO historial_medico(id_paciente,id_diagnostico,descripcion,tipo_evento) VALUES(?,?,?,?)",
            (id_paciente, id_diagnostico, descripcion, tipo)
        )
        return {"ok": True}
