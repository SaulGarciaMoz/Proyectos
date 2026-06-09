"""
main.py
============================================================
SISTEMA DE DIAGNÓSTICO MÉDICO — Interfaz Gráfica (Tkinter)
============================================================
Punto de entrada principal.  Ejecutar:  python main.py
============================================================
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sys, os

# Asegura que los módulos locales sean encontrados
sys.path.insert(0, os.path.dirname(__file__))

from db.database import get_db
from utils.sesion import Sesion
from utils.crud import (
    CRUDUsuario, CRUDMedico, CRUDPaciente,
    CRUDEnfermedad, CRUDSigno, CRUDSintoma,
    CRUDDiagnostico, CRUDHistorial
)
from motor.inferencia import (
    inferir_diagnostico,
    obtener_catalogo_signos,
    obtener_catalogo_sintomas
)

# ── Paleta de colores ─────────────────────────────────────
C = {
    "bg":       "#F0F4F8",
    "panel":    "#FFFFFF",
    "sidebar":  "#1E293B",
    "sb_text":  "#94A3B8",
    "sb_sel":   "#3B82F6",
    "sb_sel_bg":"#1D4ED8",
    "accent":   "#3B82F6",
    "accent2":  "#10B981",
    "danger":   "#EF4444",
    "warn":     "#F59E0B",
    "text":     "#1E293B",
    "muted":    "#64748B",
    "border":   "#E2E8F0",
    "header":   "#1E293B",
    "row_alt":  "#F8FAFC",
}

FONT_TITLE  = ("Segoe UI", 15, "bold")
FONT_HEAD   = ("Segoe UI", 11, "bold")
FONT_BODY   = ("Segoe UI", 10)
FONT_SMALL  = ("Segoe UI", 9)
FONT_BTN    = ("Segoe UI", 10, "bold")


# ╔══════════════════════════════════════════════════════════╗
# ║                    VENTANA DE LOGIN                      ║
# ╚══════════════════════════════════════════════════════════╝

class VentanaLogin(tk.Toplevel):
    def __init__(self, master, callback_exito):
        super().__init__(master)
        self.callback_exito = callback_exito
        self.title("MedDiag — Iniciar sesión")
        self.geometry("420x520")
        self.resizable(False, False)
        self.configure(bg=C["bg"])
        self.grab_set()
        self._build()
        self.protocol("WM_DELETE_WINDOW", master.destroy)

    def _build(self):
        # Encabezado
        hdr = tk.Frame(self, bg=C["header"], height=90)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text="⚕  MedDiag", font=("Segoe UI", 18, "bold"),
                 bg=C["header"], fg="white").pack(pady=20)

        frm = tk.Frame(self, bg=C["panel"], padx=36, pady=30)
        frm.pack(fill="both", expand=True, padx=24, pady=20)

        tk.Label(frm, text="Iniciar sesión", font=FONT_TITLE,
                 bg=C["panel"], fg=C["text"]).pack(anchor="w", pady=(0, 18))

        # Email
        tk.Label(frm, text="Correo electrónico", font=FONT_SMALL,
                 bg=C["panel"], fg=C["muted"]).pack(anchor="w")
        self.email = tk.Entry(frm, font=FONT_BODY, relief="flat",
                              bg=C["bg"], bd=0, highlightthickness=1,
                              highlightbackground=C["border"])
        self.email.pack(fill="x", ipady=6, pady=(2, 12))
        self.email.insert(0, "admin@meddiag.mx")

        # Contraseña
        tk.Label(frm, text="Contraseña", font=FONT_SMALL,
                 bg=C["panel"], fg=C["muted"]).pack(anchor="w")
        self.pwd = tk.Entry(frm, font=FONT_BODY, show="•", relief="flat",
                            bg=C["bg"], bd=0, highlightthickness=1,
                            highlightbackground=C["border"])
        self.pwd.pack(fill="x", ipady=6, pady=(2, 12))
        self.pwd.insert(0, "admin123")

        # Rol
        tk.Label(frm, text="Rol", font=FONT_SMALL,
                 bg=C["panel"], fg=C["muted"]).pack(anchor="w")
        self.rol = ttk.Combobox(frm, values=["admin", "medico"],
                                font=FONT_BODY, state="readonly")
        self.rol.set("admin")
        self.rol.pack(fill="x", pady=(2, 20))

        # Botón
        btn = tk.Button(frm, text="Entrar al sistema", font=FONT_BTN,
                        bg=C["accent"], fg="white", relief="flat",
                        activebackground=C["sb_sel_bg"], activeforeground="white",
                        cursor="hand2", command=self._login)
        btn.pack(fill="x", ipady=9)

        tk.Label(frm, text="Demo — admin@meddiag.mx / admin123",
                 font=FONT_SMALL, bg=C["panel"], fg=C["muted"]).pack(pady=(12, 0))

    def _login(self):
        user = CRUDUsuario.autenticar(
            self.email.get().strip(),
            self.pwd.get().strip(),
            self.rol.get()
        )
        if user:
            Sesion.iniciar(dict(user))
            self.destroy()
            self.callback_exito()
        else:
            messagebox.showerror("Error", "Credenciales incorrectas o usuario inactivo.",
                                 parent=self)


# ╔══════════════════════════════════════════════════════════╗
# ║               VENTANA PRINCIPAL                          ║
# ╚══════════════════════════════════════════════════════════╝

class VentanaPrincipal(tk.Tk):
    def __init__(self):
        super().__init__()
        self.withdraw()          # ocultar hasta login
        self.title("MedDiag — Sistema de Diagnóstico Médico")
        self.geometry("1100x680")
        self.minsize(900, 580)
        self.configure(bg=C["bg"])
        self._frame_actual = None
        self._mostrar_login()

    def _mostrar_login(self):
        VentanaLogin(self, self._post_login)

    def _post_login(self):
        self.deiconify()
        self._build_layout()
        self._cargar_menu()

    # ── Layout principal ─────────────────────────────────
    def _build_layout(self):
        # Sidebar
        self.sidebar = tk.Frame(self, bg=C["sidebar"], width=200)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Logo
        tk.Label(self.sidebar, text="⚕ MedDiag",
                 font=("Segoe UI", 13, "bold"),
                 bg=C["sidebar"], fg="white").pack(pady=(20, 4))
        tk.Label(self.sidebar, text=f"● {Sesion.nombre_completo()}",
                 font=FONT_SMALL, bg=C["sidebar"], fg=C["sb_text"]).pack(pady=(0, 20))

        sep = tk.Frame(self.sidebar, bg="#334155", height=1)
        sep.pack(fill="x", padx=14, pady=(0, 10))

        # Contenido
        self.contenido = tk.Frame(self, bg=C["bg"])
        self.contenido.pack(side="right", fill="both", expand=True)

    def _cargar_menu(self):
        rol = Sesion.rol()
        menus_admin = [
            ("👤  Usuarios",      self._vista_usuarios),
            ("🩺  Médicos",       self._vista_medicos),
            ("🦠  Enfermedades",  self._vista_enfermedades),
            ("🔬  Signos",        self._vista_signos),
            ("💊  Síntomas",      self._vista_sintomas),
        ]
        menus_medico = [
            ("🏠  Inicio",        self._vista_inicio_medico),
            ("👥  Pacientes",     self._vista_pacientes),
            ("🔍  Diagnóstico",   self._vista_diagnostico),
            ("📋  Historial",     self._vista_historial),
            ("📈  Seguimiento",   self._vista_seguimiento),
        ]

        items = menus_admin if rol == "admin" else menus_medico
        self._btns_sidebar = []
        for texto, cmd in items:
            b = tk.Button(self.sidebar, text=texto, font=FONT_BODY,
                          bg=C["sidebar"], fg=C["sb_text"],
                          relief="flat", anchor="w", padx=18,
                          activebackground=C["sb_sel_bg"],
                          activeforeground="white",
                          cursor="hand2", command=cmd)
            b.pack(fill="x", pady=1)
            self._btns_sidebar.append(b)

        # Cerrar sesión
        tk.Frame(self.sidebar, bg="#334155", height=1).pack(fill="x", padx=14, pady=10)
        tk.Button(self.sidebar, text="↩  Cerrar sesión", font=FONT_SMALL,
                  bg=C["sidebar"], fg="#EF4444", relief="flat", anchor="w",
                  padx=18, cursor="hand2",
                  command=self._cerrar_sesion).pack(fill="x", pady=1)

        # Cargar primera vista
        if rol == "admin":
            self._vista_usuarios()
        else:
            self._vista_inicio_medico()

    def _cambiar_frame(self, FrameClass, **kwargs):
        if self._frame_actual:
            self._frame_actual.destroy()
        self._frame_actual = FrameClass(self.contenido, **kwargs)
        self._frame_actual.pack(fill="both", expand=True)

    def _cerrar_sesion(self):
        if messagebox.askyesno("Cerrar sesión", "¿Desea cerrar sesión?"):
            Sesion.cerrar()
            self.destroy()
            nuevo = VentanaPrincipal()
            nuevo.mainloop()

    # ── Vistas administrador ──────────────────────────────
    def _vista_usuarios(self):    self._cambiar_frame(FrameUsuarios)
    def _vista_medicos(self):     self._cambiar_frame(FrameMedicos)
    def _vista_enfermedades(self):self._cambiar_frame(FrameEnfermedades)
    def _vista_signos(self):      self._cambiar_frame(FrameSignos)
    def _vista_sintomas(self):    self._cambiar_frame(FrameSintomas)

    # ── Vistas médico ─────────────────────────────────────
    def _vista_inicio_medico(self): self._cambiar_frame(FrameInicioMedico)
    def _vista_pacientes(self):     self._cambiar_frame(FramePacientes)
    def _vista_diagnostico(self):   self._cambiar_frame(FrameDiagnostico)
    def _vista_historial(self):     self._cambiar_frame(FrameHistorial)
    def _vista_seguimiento(self):   self._cambiar_frame(FrameSeguimiento)


# ╔══════════════════════════════════════════════════════════╗
# ║             COMPONENTES REUTILIZABLES                    ║
# ╚══════════════════════════════════════════════════════════╝

def make_header(parent, titulo, subtitulo=""):
    frm = tk.Frame(parent, bg=C["header"], height=70)
    frm.pack(fill="x")
    frm.pack_propagate(False)
    tk.Label(frm, text=titulo, font=FONT_TITLE,
             bg=C["header"], fg="white").pack(side="left", padx=24, pady=10)
    if subtitulo:
        tk.Label(frm, text=subtitulo, font=FONT_SMALL,
                 bg=C["header"], fg=C["sb_text"]).pack(side="left", pady=10)


def make_tabla(parent, columnas, alto=14):
    """Crea un Treeview estilizado con scroll."""
    frm = tk.Frame(parent, bg=C["panel"])
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Med.Treeview",
                    background=C["panel"], foreground=C["text"],
                    rowheight=28, fieldbackground=C["panel"],
                    borderwidth=0, font=FONT_BODY)
    style.configure("Med.Treeview.Heading",
                    background=C["header"], foreground="white",
                    font=("Segoe UI", 10, "bold"), relief="flat")
    style.map("Med.Treeview", background=[("selected", C["accent"])])

    tv = ttk.Treeview(frm, columns=columnas, show="headings",
                      style="Med.Treeview", height=alto)
    for col in columnas:
        tv.heading(col, text=col)
        tv.column(col, width=120, anchor="w")
    sb = ttk.Scrollbar(frm, orient="vertical", command=tv.yview)
    tv.configure(yscrollcommand=sb.set)
    tv.pack(side="left", fill="both", expand=True)
    sb.pack(side="right", fill="y")

    # Filas alternas
    tv.tag_configure("alt", background=C["row_alt"])
    return frm, tv


def make_btn(parent, texto, cmd, color=None, fg="white"):
    color = color or C["accent"]
    b = tk.Button(parent, text=texto, font=FONT_BTN, bg=color, fg=fg,
                  relief="flat", padx=14, pady=5,
                  activebackground=C["sb_sel_bg"], activeforeground="white",
                  cursor="hand2", command=cmd)
    return b


def make_campo(parent, label, row, col=0, colspan=1, valor=""):
    tk.Label(parent, text=label, font=FONT_SMALL,
             bg=C["panel"], fg=C["muted"]).grid(row=row, column=col*2,
                                                 sticky="w", padx=8, pady=(6, 1))
    e = tk.Entry(parent, font=FONT_BODY, relief="flat", bg=C["bg"],
                 bd=0, highlightthickness=1, highlightbackground=C["border"])
    e.grid(row=row, column=col*2+1, sticky="ew", padx=8, pady=(2, 4), columnspan=colspan)
    e.insert(0, valor)
    return e


# ╔══════════════════════════════════════════════════════════╗
# ║                   FRAMES / VISTAS                        ║
# ╚══════════════════════════════════════════════════════════╝

# ── INICIO MÉDICO ──────────────────────────────────────────
class FrameInicioMedico(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=C["bg"])
        make_header(self, "Panel médico",
                    f"  Bienvenido, {Sesion.nombre_completo()}")
        self._build()

    def _build(self):
        # Stats
        sf = tk.Frame(self, bg=C["bg"])
        sf.pack(fill="x", padx=24, pady=18)
        stats = [
            ("Mis pacientes", self._count_pacientes(), C["accent"]),
            ("Diagnósticos totales", self._count_diags(), C["accent2"]),
            ("Enfermedades en BD", self._count_enfs(), C["warn"]),
        ]
        for titulo, val, color in stats:
            card = tk.Frame(sf, bg=C["panel"], relief="flat", bd=0,
                            highlightthickness=1, highlightbackground=C["border"])
            card.pack(side="left", padx=8, ipadx=20, ipady=14, expand=True)
            tk.Label(card, text=str(val), font=("Segoe UI", 28, "bold"),
                     bg=C["panel"], fg=color).pack()
            tk.Label(card, text=titulo, font=FONT_SMALL,
                     bg=C["panel"], fg=C["muted"]).pack()

        tk.Label(self, text="Últimos diagnósticos", font=FONT_HEAD,
                 bg=C["bg"], fg=C["text"]).pack(anchor="w", padx=24, pady=(8, 4))

        cols = ["Paciente", "Enfermedad", "CIE-10", "Estado", "Fecha"]
        frm_t, tv = make_tabla(self, cols, alto=10)
        frm_t.pack(fill="both", expand=True, padx=24, pady=(0, 16))

        db = get_db()
        medico = db.fetchone("SELECT id_medico FROM medico WHERE id_usuario=?",
                             (Sesion.id_usuario(),))
        if medico:
            diags = CRUDDiagnostico.listar(id_medico=medico["id_medico"])
            for i, d in enumerate(diags[:20]):
                tag = "alt" if i % 2 else ""
                tv.insert("", "end", tag=tag, values=(
                    d["paciente"], d["enfermedad"],
                    d["codigo_cie10"], d["estado"], d["fecha"]
                ))

    def _count_pacientes(self):
        db = get_db()
        m = db.fetchone("SELECT id_medico FROM medico WHERE id_usuario=?",
                        (Sesion.id_usuario(),))
        if not m:
            return 0
        r = db.fetchone("SELECT COUNT(*) AS n FROM paciente WHERE id_medico_creador=?",
                        (m["id_medico"],))
        return r["n"] if r else 0

    def _count_diags(self):
        db = get_db()
        m = db.fetchone("SELECT id_medico FROM medico WHERE id_usuario=?",
                        (Sesion.id_usuario(),))
        if not m:
            return 0
        r = db.fetchone("SELECT COUNT(*) AS n FROM diagnostico WHERE id_medico=?",
                        (m["id_medico"],))
        return r["n"] if r else 0

    def _count_enfs(self):
        r = get_db().fetchone("SELECT COUNT(*) AS n FROM enfermedad")
        return r["n"] if r else 0


# ── CRUD GENÉRICO (base para tablas simples) ───────────────
class FrameCRUDBase(tk.Frame):
    """Clase base con tabla + formulario. Subclases sobreescriben métodos."""

    titulo = "Entidad"
    subtitulo = ""
    columnas = []

    def __init__(self, parent):
        super().__init__(parent, bg=C["bg"])
        make_header(self, self.titulo, self.subtitulo)
        self._build_toolbar()
        self._build_table()
        self._build_form()
        self.recargar()

    def _build_toolbar(self):
        tb = tk.Frame(self, bg=C["bg"])
        tb.pack(fill="x", padx=24, pady=10)
        make_btn(tb, "+ Nuevo", self._nuevo).pack(side="left")
        make_btn(tb, "✏ Editar", self._editar, C["warn"], "white").pack(side="left", padx=6)
        make_btn(tb, "🗑 Eliminar", self._eliminar, C["danger"]).pack(side="left")
        make_btn(tb, "↻ Actualizar", self.recargar, C["muted"]).pack(side="right")

    def _build_table(self):
        frm, self.tv = make_tabla(self, self.columnas, alto=12)
        frm.pack(fill="both", expand=True, padx=24)
        self.tv.bind("<<TreeviewSelect>>", self._on_select)

    def _build_form(self):
        """Subclases sobreescriben para agregar campos."""
        pass

    def recargar(self):
        for item in self.tv.get_children():
            self.tv.delete(item)
        for i, row in enumerate(self.listar()):
            tag = "alt" if i % 2 else ""
            self.tv.insert("", "end", iid=str(row[self.pk_field]),
                           tag=tag, values=self._row_values(row))

    def _on_select(self, _=None):
        pass

    def _nuevo(self):
        self._abrir_dialogo()

    def _editar(self):
        sel = self.tv.selection()
        if not sel:
            messagebox.showinfo("Aviso", "Seleccione un registro.")
            return
        self._abrir_dialogo(id_=int(sel[0]))

    def _eliminar(self):
        sel = self.tv.selection()
        if not sel:
            messagebox.showinfo("Aviso", "Seleccione un registro.")
            return
        if messagebox.askyesno("Confirmar", "¿Desea eliminar el registro?"):
            self.eliminar(int(sel[0]))
            self.recargar()

    # Métodos a sobreescribir
    def listar(self): return []
    def _row_values(self, row): return tuple(row.values())
    def _abrir_dialogo(self, id_=None): pass
    def eliminar(self, id_): pass
    pk_field = "id"


# ── USUARIOS ───────────────────────────────────────────────
class FrameUsuarios(FrameCRUDBase):
    titulo = "Gestión de usuarios"
    subtitulo = "  CRUD · Roles: admin / médico"
    columnas = ["ID", "Nombre", "Apellido", "Email", "Rol", "Estado", "Registro"]
    pk_field = "id_usuario"

    def listar(self): return CRUDUsuario.listar()
    def eliminar(self, id_): CRUDUsuario.eliminar(id_)

    def _row_values(self, row):
        return (row["id_usuario"], row["nombre"], row["apellido"],
                row["email"], row["rol"],
                "Activo" if row["activo"] else "Inactivo",
                row["fecha_registro"])

    def _abrir_dialogo(self, id_=None):
        d = tk.Toplevel(self)
        d.title("Nuevo usuario" if not id_ else "Editar usuario")
        d.geometry("400x440")
        d.configure(bg=C["panel"])
        d.grab_set()

        frm = tk.Frame(d, bg=C["panel"], padx=24, pady=20)
        frm.pack(fill="both", expand=True)
        frm.columnconfigure(1, weight=1)

        e_nom  = make_campo(frm, "Nombre",    0, valor="")
        e_ape  = make_campo(frm, "Apellido",  1, valor="")
        e_mail = make_campo(frm, "Email",     2, valor="")
        e_pwd  = make_campo(frm, "Contraseña",3, valor="")
        e_pwd.config(show="•")

        tk.Label(frm, text="Rol", font=FONT_SMALL, bg=C["panel"],
                 fg=C["muted"]).grid(row=4, column=0, sticky="w", padx=8, pady=(6,1))
        cb_rol = ttk.Combobox(frm, values=["admin","medico"], state="readonly")
        cb_rol.set("medico")
        cb_rol.grid(row=4, column=1, sticky="ew", padx=8, pady=(2,4))

        tk.Label(frm, text="Activo", font=FONT_SMALL, bg=C["panel"],
                 fg=C["muted"]).grid(row=5, column=0, sticky="w", padx=8, pady=(6,1))
        var_act = tk.BooleanVar(value=True)
        tk.Checkbutton(frm, variable=var_act, bg=C["panel"]).grid(row=5, column=1, sticky="w", padx=8)

        if id_:
            u = CRUDUsuario.obtener(id_)
            if u:
                e_nom.delete(0,"end"); e_nom.insert(0, u["nombre"])
                e_ape.delete(0,"end"); e_ape.insert(0, u["apellido"])
                e_mail.delete(0,"end"); e_mail.insert(0, u["email"])
                cb_rol.set(u["rol"])
                var_act.set(bool(u["activo"]))

        def guardar():
            if id_:
                r = CRUDUsuario.actualizar(id_, e_nom.get(), e_ape.get(),
                                           e_mail.get(), cb_rol.get(),
                                           int(var_act.get()))
            else:
                if not e_pwd.get():
                    messagebox.showerror("Error", "La contraseña es requerida.", parent=d)
                    return
                r = CRUDUsuario.crear(e_nom.get(), e_ape.get(),
                                      e_mail.get(), e_pwd.get(), cb_rol.get())
            if r["ok"]:
                self.recargar(); d.destroy()
            else:
                messagebox.showerror("Error", r["msg"], parent=d)

        make_btn(frm, "Guardar", guardar).grid(row=6, column=0, columnspan=2,
                                               pady=20, sticky="ew", padx=8)


# ── MÉDICOS ────────────────────────────────────────────────
class FrameMedicos(FrameCRUDBase):
    titulo = "Gestión de médicos"
    subtitulo = "  CRUD"
    columnas = ["ID", "Nombre", "Apellido", "Cédula", "Especialidad", "Teléfono"]
    pk_field = "id_medico"

    def listar(self): return CRUDMedico.listar()
    def eliminar(self, id_): CRUDMedico.eliminar(id_)

    def _row_values(self, row):
        return (row["id_medico"], row["nombre"], row["apellido"],
                row["cedula_profesional"], row["especialidad"], row.get("telefono",""))

    def _abrir_dialogo(self, id_=None):
        d = tk.Toplevel(self); d.title("Médico"); d.geometry("420x360")
        d.configure(bg=C["panel"]); d.grab_set()
        frm = tk.Frame(d, bg=C["panel"], padx=24, pady=20)
        frm.pack(fill="both", expand=True)
        frm.columnconfigure(1, weight=1)

        # Selección usuario
        usuarios = CRUDUsuario.listar()
        usr_map = {f"{u['nombre']} {u['apellido']} ({u['email']})": u["id_usuario"]
                   for u in usuarios if u["rol"] == "medico"}
        tk.Label(frm, text="Usuario médico", font=FONT_SMALL, bg=C["panel"],
                 fg=C["muted"]).grid(row=0, column=0, sticky="w", padx=8, pady=4)
        cb_usr = ttk.Combobox(frm, values=list(usr_map.keys()), state="readonly")
        cb_usr.grid(row=0, column=1, sticky="ew", padx=8, pady=4)

        e_ced = make_campo(frm, "Cédula prof.", 1)
        e_tel = make_campo(frm, "Teléfono", 2)

        esps = get_db().fetchall("SELECT id_especialidad, nombre FROM especialidad")
        esp_map = {e["nombre"]: e["id_especialidad"] for e in esps}
        tk.Label(frm, text="Especialidad", font=FONT_SMALL, bg=C["panel"],
                 fg=C["muted"]).grid(row=3, column=0, sticky="w", padx=8, pady=4)
        cb_esp = ttk.Combobox(frm, values=list(esp_map.keys()), state="readonly")
        cb_esp.grid(row=3, column=1, sticky="ew", padx=8, pady=4)
        if esps: cb_esp.set(esps[0]["nombre"])

        def guardar():
            uid = usr_map.get(cb_usr.get())
            eid = esp_map.get(cb_esp.get())
            if not uid or not eid:
                messagebox.showerror("Error", "Seleccione usuario y especialidad.", parent=d)
                return
            if id_:
                r = CRUDMedico.actualizar(id_, e_ced.get(), eid, e_tel.get())
            else:
                r = CRUDMedico.crear(uid, e_ced.get(), eid, e_tel.get())
            if r["ok"]: self.recargar(); d.destroy()
            else: messagebox.showerror("Error", r["msg"], parent=d)

        make_btn(frm, "Guardar", guardar).grid(row=4, column=0, columnspan=2,
                                               pady=16, sticky="ew", padx=8)


# ── ENFERMEDADES ───────────────────────────────────────────
class FrameEnfermedades(FrameCRUDBase):
    titulo = "Catálogo de enfermedades"
    subtitulo = "  CRUD · Con pesos de inferencia"
    columnas = ["ID", "Nombre", "CIE-10", "Categoría", "Registrada"]
    pk_field = "id_enfermedad"

    def listar(self): return CRUDEnfermedad.listar()
    def eliminar(self, id_): CRUDEnfermedad.eliminar(id_)

    def _row_values(self, row):
        return (row["id_enfermedad"], row["nombre"], row.get("codigo_cie10",""),
                row.get("categoria",""), row.get("fecha_registro",""))

    def _abrir_dialogo(self, id_=None):
        d = tk.Toplevel(self); d.title("Enfermedad"); d.geometry("500x500")
        d.configure(bg=C["panel"]); d.grab_set()
        frm = tk.Frame(d, bg=C["panel"], padx=24, pady=20)
        frm.pack(fill="both", expand=True)
        frm.columnconfigure(1, weight=1)

        e_nom = make_campo(frm, "Nombre",    0)
        e_cie = make_campo(frm, "CIE-10",   1)

        cats = get_db().fetchall("SELECT id_categoria, nombre FROM categoria_enfermedad")
        cat_map = {c["nombre"]: c["id_categoria"] for c in cats}
        tk.Label(frm, text="Categoría", font=FONT_SMALL, bg=C["panel"],
                 fg=C["muted"]).grid(row=2, column=0, sticky="w", padx=8, pady=4)
        cb_cat = ttk.Combobox(frm, values=list(cat_map.keys()), state="readonly")
        cb_cat.grid(row=2, column=1, sticky="ew", padx=8, pady=4)
        if cats: cb_cat.set(cats[0]["nombre"])

        tk.Label(frm, text="Descripción", font=FONT_SMALL, bg=C["panel"],
                 fg=C["muted"]).grid(row=3, column=0, sticky="nw", padx=8, pady=4)
        txt = tk.Text(frm, height=5, font=FONT_BODY, relief="flat",
                      bg=C["bg"], bd=0, highlightthickness=1,
                      highlightbackground=C["border"])
        txt.grid(row=3, column=1, sticky="ew", padx=8, pady=4)

        if id_:
            e = CRUDEnfermedad.obtener(id_)
            if e:
                e_nom.delete(0,"end"); e_nom.insert(0, e["nombre"])
                e_cie.delete(0,"end"); e_cie.insert(0, e.get("codigo_cie10",""))
                txt.insert("1.0", e.get("descripcion",""))

        def guardar():
            cid = cat_map.get(cb_cat.get())
            uid = Sesion.id_usuario()
            if id_:
                r = CRUDEnfermedad.actualizar(id_, e_nom.get(), txt.get("1.0","end").strip(),
                                              e_cie.get(), cid)
            else:
                r = CRUDEnfermedad.crear(e_nom.get(), txt.get("1.0","end").strip(),
                                         e_cie.get(), cid, uid)
            if r["ok"]: self.recargar(); d.destroy()
            else: messagebox.showerror("Error", r["msg"], parent=d)

        make_btn(frm, "Guardar", guardar).grid(row=4, column=0, columnspan=2,
                                               pady=16, sticky="ew", padx=8)


# ── SIGNOS ─────────────────────────────────────────────────
class FrameSignos(FrameCRUDBase):
    titulo = "Catálogo de signos vitales"
    columnas = ["ID", "Nombre", "Descripción", "Unidad"]
    pk_field = "id_signo"

    def listar(self): return CRUDSigno.listar()
    def eliminar(self, id_): CRUDSigno.eliminar(id_)

    def _row_values(self, row):
        return (row["id_signo"], row["nombre"],
                row.get("descripcion",""), row.get("unidad_medida",""))

    def _abrir_dialogo(self, id_=None):
        d = tk.Toplevel(self); d.title("Signo"); d.geometry("400x280")
        d.configure(bg=C["panel"]); d.grab_set()
        frm = tk.Frame(d, bg=C["panel"], padx=24, pady=20)
        frm.pack(fill="both", expand=True)
        frm.columnconfigure(1, weight=1)
        e_nom = make_campo(frm, "Nombre",   0)
        e_des = make_campo(frm, "Descripción",1)
        e_uni = make_campo(frm, "Unidad",   2)
        if id_:
            s = CRUDSigno.obtener(id_)
            if s:
                e_nom.delete(0,"end"); e_nom.insert(0, s["nombre"])
                e_des.delete(0,"end"); e_des.insert(0, s.get("descripcion",""))
                e_uni.delete(0,"end"); e_uni.insert(0, s.get("unidad_medida",""))
        def guardar():
            if id_: r = CRUDSigno.actualizar(id_, e_nom.get(), e_des.get(), e_uni.get())
            else: r = CRUDSigno.crear(e_nom.get(), e_des.get(), e_uni.get())
            if r["ok"]: self.recargar(); d.destroy()
            else: messagebox.showerror("Error", r["msg"], parent=d)
        make_btn(frm, "Guardar", guardar).grid(row=3, column=0, columnspan=2,
                                               pady=16, sticky="ew", padx=8)


# ── SÍNTOMAS ───────────────────────────────────────────────
class FrameSintomas(FrameCRUDBase):
    titulo = "Catálogo de síntomas"
    columnas = ["ID", "Nombre", "Descripción"]
    pk_field = "id_sintoma"

    def listar(self): return CRUDSintoma.listar()
    def eliminar(self, id_): CRUDSintoma.eliminar(id_)

    def _row_values(self, row):
        return (row["id_sintoma"], row["nombre"], row.get("descripcion",""))

    def _abrir_dialogo(self, id_=None):
        d = tk.Toplevel(self); d.title("Síntoma"); d.geometry("400x240")
        d.configure(bg=C["panel"]); d.grab_set()
        frm = tk.Frame(d, bg=C["panel"], padx=24, pady=20)
        frm.pack(fill="both", expand=True)
        frm.columnconfigure(1, weight=1)
        e_nom = make_campo(frm, "Nombre",    0)
        e_des = make_campo(frm, "Descripción",1)
        if id_:
            s = CRUDSintoma.obtener(id_)
            if s:
                e_nom.delete(0,"end"); e_nom.insert(0, s["nombre"])
                e_des.delete(0,"end"); e_des.insert(0, s.get("descripcion",""))
        def guardar():
            if id_: r = CRUDSintoma.actualizar(id_, e_nom.get(), e_des.get())
            else: r = CRUDSintoma.crear(e_nom.get(), e_des.get())
            if r["ok"]: self.recargar(); d.destroy()
            else: messagebox.showerror("Error", r["msg"], parent=d)
        make_btn(frm, "Guardar", guardar).grid(row=2, column=0, columnspan=2,
                                               pady=16, sticky="ew", padx=8)


# ── PACIENTES ──────────────────────────────────────────────
class FramePacientes(FrameCRUDBase):
    titulo = "Registro de pacientes"
    columnas = ["ID", "Nombre", "Apellido", "Nacimiento", "Sexo", "CURP", "Teléfono"]
    pk_field = "id_paciente"

    def _get_medico_id(self):
        m = get_db().fetchone("SELECT id_medico FROM medico WHERE id_usuario=?",
                              (Sesion.id_usuario(),))
        return m["id_medico"] if m else None

    def listar(self):
        mid = self._get_medico_id()
        return CRUDPaciente.listar(mid)

    def eliminar(self, id_): CRUDPaciente.eliminar(id_)

    def _row_values(self, row):
        return (row["id_paciente"], row["nombre"], row["apellido"],
                row["fecha_nacimiento"], row.get("sexo",""),
                row.get("curp",""), row.get("telefono",""))

    def _abrir_dialogo(self, id_=None):
        d = tk.Toplevel(self); d.title("Paciente"); d.geometry("480x400")
        d.configure(bg=C["panel"]); d.grab_set()
        frm = tk.Frame(d, bg=C["panel"], padx=24, pady=20)
        frm.pack(fill="both", expand=True)
        frm.columnconfigure(1, weight=1)
        e_nom  = make_campo(frm, "Nombre",       0)
        e_ape  = make_campo(frm, "Apellido",     1)
        e_nac  = make_campo(frm, "Nacimiento (YYYY-MM-DD)", 2)
        tk.Label(frm, text="Sexo", font=FONT_SMALL, bg=C["panel"],
                 fg=C["muted"]).grid(row=3, column=0, sticky="w", padx=8)
        cb_sex = ttk.Combobox(frm, values=["M","F","Otro"], state="readonly")
        cb_sex.set("M"); cb_sex.grid(row=3, column=1, sticky="ew", padx=8, pady=2)
        e_curp = make_campo(frm, "CURP",  4)
        e_tel  = make_campo(frm, "Teléfono", 5)
        e_mail = make_campo(frm, "Email", 6)
        if id_:
            p = CRUDPaciente.obtener(id_)
            if p:
                for e, k in [(e_nom,"nombre"),(e_ape,"apellido"),(e_nac,"fecha_nacimiento"),
                              (e_curp,"curp"),(e_tel,"telefono"),(e_mail,"email")]:
                    e.delete(0,"end"); e.insert(0, p.get(k,"") or "")
                cb_sex.set(p.get("sexo","M"))
        def guardar():
            mid = self._get_medico_id()
            if not mid:
                messagebox.showerror("Error", "Su usuario no tiene perfil de médico.", parent=d)
                return
            if id_:
                r = CRUDPaciente.actualizar(id_, e_nom.get(), e_ape.get(), e_nac.get(),
                                            cb_sex.get(), e_tel.get(), e_mail.get())
            else:
                r = CRUDPaciente.crear(mid, e_nom.get(), e_ape.get(), e_nac.get(),
                                       cb_sex.get(), e_curp.get(), e_tel.get(), e_mail.get())
            if r["ok"]: self.recargar(); d.destroy()
            else: messagebox.showerror("Error", r["msg"], parent=d)
        make_btn(frm, "Guardar", guardar).grid(row=7, column=0, columnspan=2,
                                               pady=14, sticky="ew", padx=8)


# ── MOTOR DE INFERENCIA ────────────────────────────────────
class FrameDiagnostico(tk.Frame):
    """
    Motor de inferencia diagnóstica:
    1. Seleccionar paciente
    2. Marcar signos y síntomas presentes
    3. Ejecutar inferencia → resultados con % de probabilidad
    4. Confirmar diagnóstico → guarda en BD y genera historial
    """
    def __init__(self, parent):
        super().__init__(parent, bg=C["bg"])
        make_header(self, "Motor de inferencia diagnóstica",
                    "  Seleccione signos/síntomas → Execute → Confirme")
        self._build()

    def _build(self):
        pane = tk.PanedWindow(self, orient="horizontal", bg=C["bg"],
                              sashwidth=6, sashpad=2)
        pane.pack(fill="both", expand=True, padx=16, pady=12)

        # ── Panel izquierdo: selección ──────────────────
        left = tk.Frame(pane, bg=C["panel"], relief="flat",
                        highlightthickness=1, highlightbackground=C["border"])
        pane.add(left, minsize=320)

        tk.Label(left, text="1. Paciente", font=FONT_HEAD,
                 bg=C["panel"], fg=C["text"]).pack(anchor="w", padx=14, pady=(14,4))
        pacientes = CRUDPaciente.listar(self._get_medico_id())
        self.pac_map = {f"{p['nombre']} {p['apellido']}": p["id_paciente"]
                        for p in pacientes}
        self.cb_pac = ttk.Combobox(left, values=list(self.pac_map.keys()),
                                   state="readonly", font=FONT_BODY)
        self.cb_pac.pack(fill="x", padx=14, pady=(0, 10))
        if pacientes: self.cb_pac.set(list(self.pac_map.keys())[0])

        tk.Label(left, text="2. Signos presentes", font=FONT_HEAD,
                 bg=C["panel"], fg=C["text"]).pack(anchor="w", padx=14)
        sf = tk.Frame(left, bg=C["panel"]); sf.pack(fill="x", padx=14)
        self.signos_vars = {}
        for s in obtener_catalogo_signos():
            var = tk.BooleanVar()
            tk.Checkbutton(sf, text=s["nombre"], variable=var,
                           font=FONT_SMALL, bg=C["panel"], fg=C["text"],
                           activebackground=C["panel"]).pack(anchor="w")
            self.signos_vars[s["id_signo"]] = var

        tk.Label(left, text="3. Síntomas presentes", font=FONT_HEAD,
                 bg=C["panel"], fg=C["text"]).pack(anchor="w", padx=14, pady=(10,0))
        sf2 = tk.Frame(left, bg=C["panel"]); sf2.pack(fill="x", padx=14)
        self.sint_vars = {}
        for s in obtener_catalogo_sintomas():
            var = tk.BooleanVar()
            tk.Checkbutton(sf2, text=s["nombre"], variable=var,
                           font=FONT_SMALL, bg=C["panel"], fg=C["text"],
                           activebackground=C["panel"]).pack(anchor="w")
            self.sint_vars[s["id_sintoma"]] = var

        make_btn(left, "🔍  Ejecutar inferencia", self._inferir,
                 C["accent"]).pack(fill="x", padx=14, pady=14)

        # ── Panel derecho: resultados ───────────────────
        right = tk.Frame(pane, bg=C["panel"], relief="flat",
                         highlightthickness=1, highlightbackground=C["border"])
        pane.add(right, minsize=380)

        tk.Label(right, text="Resultados", font=FONT_HEAD,
                 bg=C["panel"], fg=C["text"]).pack(anchor="w", padx=14, pady=(14,6))
        self.resultado_frame = tk.Frame(right, bg=C["panel"])
        self.resultado_frame.pack(fill="both", expand=True, padx=10)

        self.btn_confirmar = make_btn(right, "✔  Confirmar diagnóstico",
                                      self._confirmar, C["accent2"])
        self.btn_confirmar.pack(fill="x", padx=14, pady=14)
        self.btn_confirmar.config(state="disabled")
        self._resultados = []

    def _get_medico_id(self):
        m = get_db().fetchone("SELECT id_medico FROM medico WHERE id_usuario=?",
                              (Sesion.id_usuario(),))
        return m["id_medico"] if m else None

    def _inferir(self):
        signos  = [sid for sid, v in self.signos_vars.items() if v.get()]
        sintomas = [sid for sid, v in self.sint_vars.items() if v.get()]

        if not signos and not sintomas:
            messagebox.showinfo("Aviso", "Seleccione al menos un signo o síntoma.")
            return

        self._resultados = inferir_diagnostico(signos, sintomas)

        # Limpiar frame resultados
        for w in self.resultado_frame.winfo_children():
            w.destroy()

        if not self._resultados:
            tk.Label(self.resultado_frame,
                     text="Sin coincidencias (umbral < 20%)",
                     font=FONT_BODY, bg=C["panel"], fg=C["muted"]).pack(pady=20)
            self.btn_confirmar.config(state="disabled")
            return

        # Mostrar tarjetas de resultado
        self._sel_enf = tk.IntVar(value=self._resultados[0]["id_enfermedad"])
        for r in self._resultados[:6]:
            pct = r["score_pct"]
            color = C["accent2"] if pct >= 70 else (C["warn"] if pct >= 40 else C["muted"])
            card = tk.Frame(self.resultado_frame, bg=C["bg"], relief="flat",
                            highlightthickness=1, highlightbackground=C["border"])
            card.pack(fill="x", pady=4)
            top = tk.Frame(card, bg=C["bg"]); top.pack(fill="x", padx=10, pady=(8,2))
            tk.Radiobutton(top, variable=self._sel_enf,
                           value=r["id_enfermedad"], bg=C["bg"]).pack(side="left")
            tk.Label(top, text=r["nombre"], font=FONT_HEAD,
                     bg=C["bg"], fg=C["text"]).pack(side="left")
            tk.Label(top, text=f"{pct}%", font=FONT_HEAD,
                     bg=C["bg"], fg=color).pack(side="right", padx=6)
            # Barra de progreso
            bar_bg = tk.Frame(card, bg=C["border"], height=6)
            bar_bg.pack(fill="x", padx=10, pady=(0,4))
            bar_fill = tk.Frame(bar_bg, bg=color, height=6)
            bar_fill.place(relwidth=pct/100, relheight=1)
            # Coincidencias
            match_txt = []
            if r["signos_match"]:
                match_txt.append("Signos: " + ", ".join(r["signos_match"]))
            if r["sintomas_match"]:
                match_txt.append("Síntomas: " + ", ".join(r["sintomas_match"]))
            if match_txt:
                tk.Label(card, text=" · ".join(match_txt), font=FONT_SMALL,
                         bg=C["bg"], fg=C["muted"], wraplength=320,
                         justify="left").pack(anchor="w", padx=14, pady=(0,4))
            if r["pruebas_sugeridas"]:
                pr = ", ".join(p["nombre"] for p in r["pruebas_sugeridas"])
                tk.Label(card, text=f"Pruebas: {pr}", font=FONT_SMALL,
                         bg=C["bg"], fg=C["accent"]).pack(anchor="w", padx=14, pady=(0,6))

        self.btn_confirmar.config(state="normal")

    def _confirmar(self):
        pac_nom = self.cb_pac.get()
        if not pac_nom:
            messagebox.showinfo("Aviso", "Seleccione un paciente."); return
        id_pac = self.pac_map[pac_nom]
        id_enf = self._sel_enf.get()
        mid = self._get_medico_id()
        if not mid:
            messagebox.showerror("Error", "Sin perfil de médico."); return

        obs = simpledialog.askstring("Observaciones",
                                     "Ingrese observaciones del diagnóstico (opcional):",
                                     parent=self) or ""
        r = CRUDDiagnostico.crear(id_pac, mid, id_enf, obs)
        if r["ok"]:
            messagebox.showinfo("Éxito",
                                f"Diagnóstico registrado (ID #{r['id_diagnostico']}).")
            self.btn_confirmar.config(state="disabled")
        else:
            messagebox.showerror("Error", r["msg"])


# ── HISTORIAL ──────────────────────────────────────────────
class FrameHistorial(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=C["bg"])
        make_header(self, "Historial médico del paciente")
        self._build()

    def _build(self):
        top = tk.Frame(self, bg=C["bg"]); top.pack(fill="x", padx=24, pady=10)
        tk.Label(top, text="Paciente:", font=FONT_BODY,
                 bg=C["bg"], fg=C["text"]).pack(side="left")
        mid = get_db().fetchone("SELECT id_medico FROM medico WHERE id_usuario=?",
                                (Sesion.id_usuario(),))
        pacientes = CRUDPaciente.listar(mid["id_medico"] if mid else None)
        self.pac_map = {f"{p['nombre']} {p['apellido']}": p["id_paciente"]
                        for p in pacientes}
        self.cb_pac = ttk.Combobox(top, values=list(self.pac_map.keys()),
                                   state="readonly", font=FONT_BODY, width=30)
        self.cb_pac.pack(side="left", padx=8)
        make_btn(top, "Ver historial", self._cargar).pack(side="left")

        cols = ["Fecha", "Tipo", "Enfermedad", "CIE-10", "Descripción"]
        frm_t, self.tv = make_tabla(self, cols, alto=14)
        frm_t.pack(fill="both", expand=True, padx=24, pady=10)

    def _cargar(self):
        for item in self.tv.get_children(): self.tv.delete(item)
        pac = self.cb_pac.get()
        if not pac: return
        pid = self.pac_map[pac]
        hist = CRUDHistorial.obtener_paciente(pid)
        for i, h in enumerate(hist):
            tag = "alt" if i % 2 else ""
            self.tv.insert("", "end", tag=tag, values=(
                h["fecha_evento"], h.get("tipo_evento",""),
                h.get("enfermedad","—"), h.get("codigo_cie10","—"),
                h["descripcion"][:60]
            ))


# ── GRÁFICA DE SEGUIMIENTO ─────────────────────────────────
class FrameSeguimiento(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=C["bg"])
        make_header(self, "Seguimiento del paciente",
                    "  Evolución de diagnósticos")
        self._build()

    def _build(self):
        try:
            import tkinter.ttk as ttk
            import datetime
        except ImportError:
            pass

        top = tk.Frame(self, bg=C["bg"]); top.pack(fill="x", padx=24, pady=10)
        tk.Label(top, text="Paciente:", font=FONT_BODY,
                 bg=C["bg"], fg=C["text"]).pack(side="left")
        mid = get_db().fetchone("SELECT id_medico FROM medico WHERE id_usuario=?",
                                (Sesion.id_usuario(),))
        pacientes = CRUDPaciente.listar(mid["id_medico"] if mid else None)
        self.pac_map = {f"{p['nombre']} {p['apellido']}": p["id_paciente"]
                        for p in pacientes}
        self.cb_pac = ttk.Combobox(top, values=list(self.pac_map.keys()),
                                   state="readonly", font=FONT_BODY, width=30)
        self.cb_pac.pack(side="left", padx=8)
        make_btn(top, "Ver seguimiento", self._cargar).pack(side="left")

        self.canvas_frame = tk.Frame(self, bg=C["panel"], relief="flat",
                                     highlightthickness=1,
                                     highlightbackground=C["border"])
        self.canvas_frame.pack(fill="both", expand=True, padx=24, pady=10)
        self.lbl_info = tk.Label(self.canvas_frame,
                                 text="Seleccione un paciente para ver su seguimiento.",
                                 font=FONT_BODY, bg=C["panel"], fg=C["muted"])
        self.lbl_info.pack(pady=40)

    def _cargar(self):
        for w in self.canvas_frame.winfo_children(): w.destroy()
        pac = self.cb_pac.get()
        if not pac:
            return
        pid = self.pac_map[pac]
        diags = CRUDDiagnostico.listar(id_paciente=pid)

        if not diags:
            tk.Label(self.canvas_frame, text="Sin diagnósticos registrados.",
                     font=FONT_BODY, bg=C["panel"], fg=C["muted"]).pack(pady=40)
            return

        # Canvas gráfica de línea de tiempo
        c = tk.Canvas(self.canvas_frame, bg=C["panel"], height=340,
                      highlightthickness=0)
        c.pack(fill="both", expand=True, padx=20, pady=20)

        w = 900; h = 300; pad = 60; step = max((w - pad*2) // max(len(diags),1), 60)
        estados_color = {
            "activo": C["accent"], "resuelto": C["accent2"],
            "seguimiento": C["warn"], "cancelado": C["danger"]
        }

        c.create_line(pad, h//2, pad + step*(len(diags)-1) + 60, h//2,
                      fill=C["border"], width=2)

        for i, d in enumerate(diags):
            x = pad + step*i
            y = h//2
            color = estados_color.get(d["estado"], C["muted"])
            c.create_oval(x-12, y-12, x+12, y+12, fill=color, outline=color)
            c.create_text(x, y-30, text=d["enfermedad"][:18],
                          font=("Segoe UI", 8, "bold"), fill=C["text"], anchor="s")
            c.create_text(x, y+26, text=d["fecha"],
                          font=("Segoe UI", 8), fill=C["muted"], anchor="n")
            c.create_text(x, y, text=d["estado"][0].upper(),
                          font=("Segoe UI", 8, "bold"), fill="white")

        # Leyenda
        leyenda_y = h + 20
        for estado, color in estados_color.items():
            c.create_oval(pad, leyenda_y, pad+12, leyenda_y+12, fill=color, outline=color)
            c.create_text(pad+18, leyenda_y+6, text=estado.capitalize(),
                          font=FONT_SMALL, fill=C["text"], anchor="w")
            pad += 110


# ╔══════════════════════════════════════════════════════════╗
# ║                       MAIN                               ║
# ╚══════════════════════════════════════════════════════════╝

if __name__ == "__main__":
    # Inicializar BD
    get_db()
    app = VentanaPrincipal()
    app.mainloop()
