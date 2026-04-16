import os
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime


DB_NAME = "snackbox.db"
LOGO_PATH = "snackbox_logo.png"


class DatabaseManager:
    def __init__(self, db_name):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.crear_tablas()
        self.crear_usuarios_iniciales()

    def crear_tablas(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL,
                rol TEXT NOT NULL
            )
        """)

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS productos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL UNIQUE
            )
        """)

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS ventas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                producto_id INTEGER NOT NULL,
                cantidad INTEGER NOT NULL,
                precio_unitario REAL NOT NULL,
                fecha_hora TEXT NOT NULL,
                FOREIGN KEY (producto_id) REFERENCES productos(id)
            )
        """)

        self.conn.commit()

    def crear_usuarios_iniciales(self):
        usuarios = [
            ("admin", "1234", "admin"),
            ("cajera", "1234", "cajera")
        ]

        for username, password, rol in usuarios:
            self.cursor.execute("SELECT * FROM usuarios WHERE username = ?", (username,))
            existe = self.cursor.fetchone()

            if not existe:
                self.cursor.execute("""
                    INSERT INTO usuarios (username, password, rol)
                    VALUES (?, ?, ?)
                """, (username, password, rol))

        self.conn.commit()

    def validar_login(self, username, password):
        self.cursor.execute("""
            SELECT id, username, rol
            FROM usuarios
            WHERE username = ? AND password = ?
        """, (username, password))
        return self.cursor.fetchone()

    def cerrar(self):
        self.conn.close()


class LoginWindow:
    def __init__(self, root, db):
        self.root = root
        self.db = db
        self.logo_img = None
        self.login_logo = None

        self.root.title("SnackBox - Inicio de sesión")
        self.root.geometry("520x560")
        self.root.configure(bg="#ffffff")
        self.root.resizable(False, False)

        self.configurar_icono()
        self.crear_interfaz()

    def configurar_icono(self):
        if os.path.exists(LOGO_PATH):
            try:
                self.logo_img = tk.PhotoImage(file=LOGO_PATH)
                self.root.iconphoto(True, self.logo_img)
            except Exception:
                pass

    def crear_interfaz(self):
        main = tk.Frame(self.root, bg="#ffffff")
        main.pack(fill="both", expand=True)

        card = tk.Frame(
            main,
            bg="#ffffff",
            highlightbackground="#000000",
            highlightthickness=1
        )
        card.place(relx=0.5, rely=0.5, anchor="center", width=400, height=460)

        if os.path.exists(LOGO_PATH):
            try:
                img = tk.PhotoImage(file=LOGO_PATH)

                ancho = img.width()
                alto = img.height()

                factor_x = max(1, ancho // 220)
                factor_y = max(1, alto // 120)
                factor = max(factor_x, factor_y)

                self.login_logo = img.subsample(factor, factor)

                tk.Label(
                    card,
                    image=self.login_logo,
                    bg="#ffffff"
                ).pack(pady=(20, 10))
            except Exception:
                tk.Label(
                    card,
                    text="SnackBox",
                    font=("Segoe UI", 24, "bold"),
                    bg="#ffffff",
                    fg="#c1121f"
                ).pack(pady=(28, 10))
        else:
            tk.Label(
                card,
                text="SnackBox",
                font=("Segoe UI", 24, "bold"),
                bg="#ffffff",
                fg="#c1121f"
            ).pack(pady=(28, 10))

        tk.Label(
            card,
            text="Iniciar sesión",
            font=("Segoe UI", 15, "bold"),
            bg="#ffffff",
            fg="#000000"
        ).pack(pady=(0, 20))

        tk.Label(
            card,
            text="Usuario",
            font=("Segoe UI", 10, "bold"),
            bg="#ffffff",
            fg="#000000"
        ).pack(anchor="w", padx=35)

        self.entry_user = tk.Entry(
            card,
            font=("Segoe UI", 11),
            bd=1,
            relief="solid"
        )
        self.entry_user.pack(fill="x", padx=35, pady=(5, 12))
        self.entry_user.focus()

        tk.Label(
            card,
            text="Contraseña",
            font=("Segoe UI", 10, "bold"),
            bg="#ffffff",
            fg="#000000"
        ).pack(anchor="w", padx=35)

        self.entry_pass = tk.Entry(
            card,
            show="*",
            font=("Segoe UI", 11),
            bd=1,
            relief="solid"
        )
        self.entry_pass.pack(fill="x", padx=35, pady=(5, 18))

        tk.Button(
            card,
            text="Entrar",
            command=self.login,
            bg="#c1121f",
            fg="white",
            activebackground="#9b0d17",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 11, "bold"),
            cursor="hand2",
            padx=10,
            pady=10
        ).pack(fill="x", padx=35)

        tk.Label(
            card,
            text="Admin: admin / 1234   |   Cajera: cajera / 1234",
            font=("Segoe UI", 8),
            bg="#ffffff",
            fg="#444444"
        ).pack(pady=(18, 0))

        self.root.bind("<Return>", lambda event: self.login())

    def login(self):
        username = self.entry_user.get().strip()
        password = self.entry_pass.get().strip()

        if not username or not password:
            messagebox.showwarning("Aviso", "Completa usuario y contraseña.")
            return

        usuario = self.db.validar_login(username, password)
        if usuario:
            user_id, user_name, rol = usuario
            self.root.destroy()
            abrir_app_principal(self.db, user_name, rol)
        else:
            messagebox.showerror("Error", "Usuario o contraseña incorrectos.")


class CafeteriaApp:
    def __init__(self, root, db, username, rol):
        self.root = root
        self.db = db
        self.cursor = db.cursor
        self.username = username
        self.rol = rol

        self.logo_img = None
        self.sidebar_logo = None

        self.root.title("SnackBox - Sistema de Ventas")
        self.root.geometry("1280x760")
        self.root.configure(bg="#ffffff")
        self.root.minsize(1180, 700)

        self.configurar_icono()
        self.configurar_estilos()
        self.crear_interfaz()
        self.cargar_productos_combo()
        self.actualizar_lista_productos()
        self.actualizar_ventas_recientes()
        self.actualizar_resumen_inicio()

    def configurar_icono(self):
        if os.path.exists(LOGO_PATH):
            try:
                self.logo_img = tk.PhotoImage(file=LOGO_PATH)
                self.root.iconphoto(True, self.logo_img)
            except Exception:
                pass

    def configurar_estilos(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background="white",
            foreground="black",
            rowheight=28,
            fieldbackground="white",
            font=("Segoe UI", 10)
        )
        style.configure(
            "Treeview.Heading",
            background="#000000",
            foreground="white",
            font=("Segoe UI", 10, "bold")
        )
        style.map("Treeview", background=[("selected", "#c1121f")])

    def crear_interfaz(self):
        self.main_container = tk.Frame(self.root, bg="#ffffff")
        self.main_container.pack(fill="both", expand=True)

        self.sidebar = tk.Frame(self.main_container, bg="#000000", width=240)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.content = tk.Frame(self.main_container, bg="#ffffff")
        self.content.pack(side="right", fill="both", expand=True)

        self.crear_sidebar()
        self.crear_header_superior()
        self.crear_paginas()
        self.mostrar_pagina("inicio")

    def crear_sidebar(self):
        top = tk.Frame(self.sidebar, bg="#000000")
        top.pack(fill="x", pady=(18, 10))

        if os.path.exists(LOGO_PATH):
            try:
                img = tk.PhotoImage(file=LOGO_PATH)
                ancho = img.width()
                alto = img.height()

                factor_x = max(1, ancho // 160)
                factor_y = max(1, alto // 80)
                factor = max(factor_x, factor_y)

                self.sidebar_logo = img.subsample(factor, factor)
                tk.Label(top, image=self.sidebar_logo, bg="#000000").pack(pady=(0, 8))
            except Exception:
                pass

        tk.Label(
            top,
            text="SnackBox",
            font=("Segoe UI", 20, "bold"),
            bg="#000000",
            fg="white"
        ).pack()

        tk.Label(
            top,
            text="Sistema de ventas",
            font=("Segoe UI", 10),
            bg="#000000",
            fg="#dddddd"
        ).pack(pady=(2, 10))

        self.crear_boton_sidebar("Inicio", lambda: self.mostrar_pagina("inicio"))
        self.crear_boton_sidebar("Productos", lambda: self.mostrar_pagina("productos"))
        self.crear_boton_sidebar("Registrar venta", lambda: self.mostrar_pagina("ventas"))

        if self.rol == "admin":
            self.crear_boton_sidebar("Reportes", lambda: self.mostrar_pagina("reportes"))
            self.crear_boton_sidebar("Recomendaciones", lambda: self.mostrar_pagina("recomendaciones"))

        tk.Button(
            self.sidebar,
            text="Cerrar sesión",
            command=self.cerrar_sesion,
            bg="#c1121f",
            fg="white",
            activebackground="#9b0d17",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
            padx=10,
            pady=10
        ).pack(side="bottom", fill="x", padx=20, pady=25)

    def crear_boton_sidebar(self, texto, comando):
        btn = tk.Button(
            self.sidebar,
            text=texto,
            command=comando,
            bg="#111111",
            fg="white",
            activebackground="#c1121f",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 11, "bold"),
            cursor="hand2",
            padx=10,
            pady=10
        )
        btn.pack(fill="x", padx=20, pady=7)
        return btn

    def crear_header_superior(self):
        self.header = tk.Frame(
            self.content,
            bg="#ffffff",
            height=55,
            highlightbackground="#000000",
            highlightthickness=1
        )
        self.header.pack(fill="x", padx=18, pady=(18, 0))
        self.header.pack_propagate(False)

        izquierda = tk.Frame(self.header, bg="#ffffff")
        izquierda.pack(side="left", fill="y")

        tk.Label(
            izquierda,
            text="Portal SnackBox",
            font=("Segoe UI", 16, "bold"),
            bg="#ffffff",
            fg="#c1121f"
        ).pack(side="left", padx=18)

        derecha = tk.Frame(self.header, bg="#ffffff")
        derecha.pack(side="right", fill="y")

        tk.Label(
            derecha,
            text=f"Usuario: {self.username} ({self.rol})",
            font=("Segoe UI", 10, "bold"),
            bg="#ffffff",
            fg="#000000"
        ).pack(side="right", padx=18)

    def crear_paginas(self):
        self.workspace = tk.Frame(self.content, bg="#ffffff")
        self.workspace.pack(fill="both", expand=True, padx=18, pady=18)

        self.paginas = {}
        nombres = ["inicio", "productos", "ventas"]

        if self.rol == "admin":
            nombres.extend(["reportes", "recomendaciones"])

        for nombre in nombres:
            frame = tk.Frame(self.workspace, bg="#ffffff")
            self.paginas[nombre] = frame

        self.crear_pagina_inicio()
        self.crear_pagina_productos()
        self.crear_pagina_ventas()

        if self.rol == "admin":
            self.crear_pagina_reportes()
            self.crear_pagina_recomendaciones()

    def mostrar_pagina(self, nombre):
        for pagina in self.paginas.values():
            pagina.pack_forget()

        self.paginas[nombre].pack(fill="both", expand=True)

        if nombre == "inicio":
            self.actualizar_resumen_inicio()
            self.actualizar_ventas_recientes()
        elif nombre == "productos":
            self.actualizar_lista_productos()
        elif nombre == "ventas":
            self.cargar_productos_combo()

    def crear_tarjeta_resumen(self, parent, titulo, variable_texto):
        card = tk.Frame(parent, bg="#ffffff", highlightbackground="#000000", highlightthickness=1)
        card.pack(side="left", fill="both", expand=True, padx=8)

        tk.Label(
            card,
            text=titulo,
            font=("Segoe UI", 11, "bold"),
            bg="#ffffff",
            fg="#000000"
        ).pack(anchor="w", padx=18, pady=(18, 6))

        tk.Label(
            card,
            textvariable=variable_texto,
            font=("Segoe UI", 20, "bold"),
            bg="#ffffff",
            fg="#c1121f"
        ).pack(anchor="w", padx=18, pady=(0, 18))

    def crear_pagina_inicio(self):
        page = self.paginas["inicio"]

        tk.Label(
            page,
            text="Inicio",
            font=("Segoe UI", 22, "bold"),
            bg="#ffffff",
            fg="#000000"
        ).pack(anchor="w", pady=(0, 15))

        resumen_frame = tk.Frame(page, bg="#ffffff")
        resumen_frame.pack(fill="x", pady=(0, 18))

        self.var_total_productos = tk.StringVar(value="0")
        self.var_total_ventas = tk.StringVar(value="0")
        self.var_ingresos = tk.StringVar(value="RD$0.00")

        self.crear_tarjeta_resumen(resumen_frame, "Productos registrados", self.var_total_productos)
        self.crear_tarjeta_resumen(resumen_frame, "Ventas registradas", self.var_total_ventas)
        self.crear_tarjeta_resumen(resumen_frame, "Ingresos acumulados", self.var_ingresos)

        acciones = tk.Frame(page, bg="#ffffff")
        acciones.pack(fill="x", pady=(0, 18))

        tk.Button(
            acciones,
            text="Agregar producto",
            command=lambda: self.mostrar_pagina("productos"),
            bg="#000000",
            fg="white",
            activebackground="#333333",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=16,
            pady=10,
            cursor="hand2"
        ).pack(side="left", padx=(0, 10))

        tk.Button(
            acciones,
            text="Registrar venta",
            command=lambda: self.mostrar_pagina("ventas"),
            bg="#c1121f",
            fg="white",
            activebackground="#9b0d17",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=16,
            pady=10,
            cursor="hand2"
        ).pack(side="left", padx=(0, 10))

        if self.rol == "admin":
            tk.Button(
                acciones,
                text="Ver reportes",
                command=lambda: self.mostrar_pagina("reportes"),
                bg="#000000",
                fg="white",
                activebackground="#333333",
                activeforeground="white",
                relief="flat",
                font=("Segoe UI", 10, "bold"),
                padx=16,
                pady=10,
                cursor="hand2"
            ).pack(side="left")

        ventas_frame = tk.Frame(page, bg="#ffffff", highlightbackground="#000000", highlightthickness=1)
        ventas_frame.pack(fill="both", expand=True)

        tk.Label(
            ventas_frame,
            text="Ventas recientes",
            font=("Segoe UI", 14, "bold"),
            bg="#ffffff",
            fg="#000000"
        ).pack(anchor="w", padx=18, pady=(15, 10))

        columnas = ("ID", "Producto", "Cantidad", "Precio", "Fecha")
        self.tree_ventas_recientes = ttk.Treeview(ventas_frame, columns=columnas, show="headings", height=15)

        for col in columnas:
            self.tree_ventas_recientes.heading(col, text=col)

        self.tree_ventas_recientes.column("ID", width=60, anchor="center")
        self.tree_ventas_recientes.column("Producto", width=260)
        self.tree_ventas_recientes.column("Cantidad", width=100, anchor="center")
        self.tree_ventas_recientes.column("Precio", width=120, anchor="center")
        self.tree_ventas_recientes.column("Fecha", width=220, anchor="center")

        self.tree_ventas_recientes.pack(fill="both", expand=True, padx=18, pady=(0, 18))

    def crear_pagina_productos(self):
        page = self.paginas["productos"]

        tk.Label(
            page,
            text="Productos",
            font=("Segoe UI", 22, "bold"),
            bg="#ffffff",
            fg="#000000"
        ).pack(anchor="w", pady=(0, 15))

        form = tk.Frame(page, bg="#ffffff", highlightbackground="#000000", highlightthickness=1)
        form.pack(fill="x", pady=(0, 15))

        tk.Label(form, text="Nuevo producto", font=("Segoe UI", 13, "bold"), bg="#ffffff", fg="#000000").pack(anchor="w", padx=18, pady=(15, 5))
        tk.Label(form, text="Nombre del producto", font=("Segoe UI", 10), bg="#ffffff", fg="#000000").pack(anchor="w", padx=18)

        self.entry_producto = tk.Entry(form, font=("Segoe UI", 11), bd=1, relief="solid")
        self.entry_producto.pack(fill="x", padx=18, pady=(5, 12))

        tk.Button(
            form,
            text="Agregar producto",
            command=self.agregar_producto,
            bg="#c1121f",
            fg="white",
            activebackground="#9b0d17",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
            padx=10,
            pady=10
        ).pack(anchor="w", padx=18, pady=(0, 18))

        buscar = tk.Frame(page, bg="#ffffff", highlightbackground="#000000", highlightthickness=1)
        buscar.pack(fill="x", pady=(0, 12))

        tk.Label(buscar, text="Buscar producto", font=("Segoe UI", 11, "bold"), bg="#ffffff", fg="#000000").pack(anchor="w", padx=18, pady=(12, 4))
        self.entry_buscar_producto = tk.Entry(buscar, font=("Segoe UI", 11), bd=1, relief="solid")
        self.entry_buscar_producto.pack(fill="x", padx=18, pady=(0, 12))
        self.entry_buscar_producto.bind("<KeyRelease>", self.filtrar_productos)

        tabla_frame = tk.Frame(page, bg="#ffffff", highlightbackground="#000000", highlightthickness=1)
        tabla_frame.pack(fill="both", expand=True)

        self.tree_productos = ttk.Treeview(tabla_frame, columns=("ID", "Nombre"), show="headings", height=16)
        self.tree_productos.heading("ID", text="ID")
        self.tree_productos.heading("Nombre", text="Nombre del producto")
        self.tree_productos.column("ID", width=80, anchor="center")
        self.tree_productos.column("Nombre", width=500)
        self.tree_productos.pack(fill="both", expand=True, padx=18, pady=18)

    def crear_pagina_ventas(self):
        page = self.paginas["ventas"]

        tk.Label(
            page,
            text="Registrar venta",
            font=("Segoe UI", 22, "bold"),
            bg="#ffffff",
            fg="#000000"
        ).pack(anchor="w", pady=(0, 15))

        form = tk.Frame(page, bg="#ffffff", highlightbackground="#000000", highlightthickness=1)
        form.pack(fill="x")

        cont = tk.Frame(form, bg="#ffffff")
        cont.pack(fill="x", padx=20, pady=20)

        tk.Label(cont, text="Producto", font=("Segoe UI", 10, "bold"), bg="#ffffff", fg="#000000").grid(row=0, column=0, sticky="w", padx=10, pady=8)
        self.combo_productos = ttk.Combobox(cont, width=35, state="readonly", font=("Segoe UI", 10))
        self.combo_productos.grid(row=0, column=1, sticky="w", padx=10, pady=8)

        tk.Label(cont, text="Cantidad", font=("Segoe UI", 10, "bold"), bg="#ffffff", fg="#000000").grid(row=1, column=0, sticky="w", padx=10, pady=8)
        self.entry_cantidad = tk.Entry(cont, width=20, font=("Segoe UI", 11), bd=1, relief="solid")
        self.entry_cantidad.grid(row=1, column=1, sticky="w", padx=10, pady=8)

        tk.Label(cont, text="Precio unitario", font=("Segoe UI", 10, "bold"), bg="#ffffff", fg="#000000").grid(row=2, column=0, sticky="w", padx=10, pady=8)
        self.entry_precio = tk.Entry(cont, width=20, font=("Segoe UI", 11), bd=1, relief="solid")
        self.entry_precio.grid(row=2, column=1, sticky="w", padx=10, pady=8)

        tk.Label(cont, text="Fecha y hora", font=("Segoe UI", 10, "bold"), bg="#ffffff", fg="#000000").grid(row=3, column=0, sticky="w", padx=10, pady=8)
        self.entry_fecha_hora = tk.Entry(cont, width=25, font=("Segoe UI", 11), bd=1, relief="solid")
        self.entry_fecha_hora.grid(row=3, column=1, sticky="w", padx=10, pady=8)

        tk.Label(
            cont,
            text="Formato: YYYY-MM-DD HH:MM | Déjalo vacío para usar la fecha actual",
            font=("Segoe UI", 9),
            bg="#ffffff",
            fg="#333333"
        ).grid(row=4, column=1, sticky="w", padx=10, pady=(0, 8))

        botones = tk.Frame(cont, bg="#ffffff")
        botones.grid(row=5, column=1, sticky="w", padx=10, pady=12)

        tk.Button(
            botones,
            text="Registrar venta",
            command=self.registrar_venta,
            bg="#c1121f",
            fg="white",
            activebackground="#9b0d17",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=16,
            pady=10,
            cursor="hand2"
        ).pack(side="left", padx=(0, 8))

        tk.Button(
            botones,
            text="Limpiar",
            command=self.limpiar_formulario_venta,
            bg="#000000",
            fg="white",
            activebackground="#333333",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=16,
            pady=10,
            cursor="hand2"
        ).pack(side="left")

    def crear_pagina_reportes(self):
        page = self.paginas["reportes"]

        tk.Label(
            page,
            text="Reportes",
            font=("Segoe UI", 22, "bold"),
            bg="#ffffff",
            fg="#000000"
        ).pack(anchor="w", pady=(0, 15))

        controles = tk.Frame(page, bg="#ffffff")
        controles.pack(fill="x", pady=(0, 10))

        tk.Button(
            controles,
            text="Ventas por producto",
            command=self.reporte_por_producto,
            bg="#c1121f",
            fg="white",
            activebackground="#9b0d17",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=12,
            pady=10,
            cursor="hand2"
        ).pack(side="left", padx=(0, 10))

        tk.Button(
            controles,
            text="Ventas por hora",
            command=self.reporte_por_hora,
            bg="#000000",
            fg="white",
            activebackground="#333333",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=12,
            pady=10,
            cursor="hand2"
        ).pack(side="left", padx=(0, 10))

        tk.Button(
            controles,
            text="Ventas por día",
            command=self.reporte_por_dia,
            bg="#c1121f",
            fg="white",
            activebackground="#9b0d17",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=12,
            pady=10,
            cursor="hand2"
        ).pack(side="left")

        box = tk.Frame(page, bg="#ffffff", highlightbackground="#000000", highlightthickness=1)
        box.pack(fill="both", expand=True)

        self.text_reportes = tk.Text(
            box,
            wrap="word",
            font=("Consolas", 11),
            bg="white",
            fg="black",
            insertbackground="black"
        )
        self.text_reportes.pack(fill="both", expand=True, padx=18, pady=18)

    def crear_pagina_recomendaciones(self):
        page = self.paginas["recomendaciones"]

        tk.Label(
            page,
            text="Recomendaciones",
            font=("Segoe UI", 22, "bold"),
            bg="#ffffff",
            fg="#000000"
        ).pack(anchor="w", pady=(0, 15))

        top = tk.Frame(page, bg="#ffffff")
        top.pack(fill="x", pady=(0, 10))

        tk.Button(
            top,
            text="Generar recomendaciones",
            command=self.generar_recomendaciones,
            bg="#c1121f",
            fg="white",
            activebackground="#9b0d17",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=14,
            pady=10,
            cursor="hand2"
        ).pack(side="left")

        box = tk.Frame(page, bg="#ffffff", highlightbackground="#000000", highlightthickness=1)
        box.pack(fill="both", expand=True)

        self.text_recomendaciones = tk.Text(
            box,
            wrap="word",
            font=("Segoe UI", 11),
            bg="white",
            fg="black",
            insertbackground="black"
        )
        self.text_recomendaciones.pack(fill="both", expand=True, padx=18, pady=18)

    def actualizar_resumen_inicio(self):
        self.cursor.execute("SELECT COUNT(*) FROM productos")
        total_productos = self.cursor.fetchone()[0]

        self.cursor.execute("SELECT COUNT(*) FROM ventas")
        total_ventas = self.cursor.fetchone()[0]

        self.cursor.execute("SELECT COALESCE(SUM(cantidad * precio_unitario), 0) FROM ventas")
        ingresos = self.cursor.fetchone()[0]

        self.var_total_productos.set(str(total_productos))
        self.var_total_ventas.set(str(total_ventas))
        self.var_ingresos.set(f"RD${ingresos:,.2f}")

    def actualizar_ventas_recientes(self):
        for item in self.tree_ventas_recientes.get_children():
            self.tree_ventas_recientes.delete(item)

        self.cursor.execute("""
            SELECT v.id, p.nombre, v.cantidad, v.precio_unitario, v.fecha_hora
            FROM ventas v
            JOIN productos p ON v.producto_id = p.id
            ORDER BY v.id DESC
            LIMIT 12
        """)
        ventas = self.cursor.fetchall()

        for venta in ventas:
            self.tree_ventas_recientes.insert("", tk.END, values=venta)

    def agregar_producto(self):
        nombre = self.entry_producto.get().strip()

        if not nombre:
            messagebox.showwarning("Aviso", "Debes escribir el nombre del producto.")
            return

        try:
            self.cursor.execute("INSERT INTO productos (nombre) VALUES (?)", (nombre,))
            self.db.conn.commit()
            self.entry_producto.delete(0, tk.END)
            self.cargar_productos_combo()
            self.actualizar_lista_productos()
            self.actualizar_resumen_inicio()
            messagebox.showinfo("Éxito", "Producto agregado correctamente.")
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Ese producto ya existe.")

    def actualizar_lista_productos(self, filtro=""):
        for item in self.tree_productos.get_children():
            self.tree_productos.delete(item)

        if filtro:
            self.cursor.execute(
                "SELECT id, nombre FROM productos WHERE nombre LIKE ? ORDER BY nombre",
                (f"%{filtro}%",)
            )
        else:
            self.cursor.execute("SELECT id, nombre FROM productos ORDER BY nombre")

        productos = self.cursor.fetchall()

        for producto in productos:
            self.tree_productos.insert("", tk.END, values=producto)

    def filtrar_productos(self, event=None):
        texto = self.entry_buscar_producto.get().strip()
        self.actualizar_lista_productos(texto)

    def cargar_productos_combo(self):
        self.cursor.execute("SELECT id, nombre FROM productos ORDER BY nombre")
        productos = self.cursor.fetchall()
        self.productos_dict = {nombre: producto_id for producto_id, nombre in productos}
        self.combo_productos["values"] = list(self.productos_dict.keys())

    def limpiar_formulario_venta(self):
        self.combo_productos.set("")
        self.entry_cantidad.delete(0, tk.END)
        self.entry_precio.delete(0, tk.END)
        self.entry_fecha_hora.delete(0, tk.END)

    def registrar_venta(self):
        producto_nombre = self.combo_productos.get()
        cantidad = self.entry_cantidad.get().strip()
        precio = self.entry_precio.get().strip()
        fecha_hora = self.entry_fecha_hora.get().strip()

        if not producto_nombre or not cantidad or not precio:
            messagebox.showwarning("Aviso", "Completa producto, cantidad y precio.")
            return

        try:
            cantidad = int(cantidad)
            precio = float(precio)

            if cantidad <= 0 or precio <= 0:
                messagebox.showwarning("Aviso", "Cantidad y precio deben ser mayores que cero.")
                return

            if not fecha_hora:
                fecha_hora = datetime.now().strftime("%Y-%m-%d %H:%M")
            else:
                datetime.strptime(fecha_hora, "%Y-%m-%d %H:%M")

            producto_id = self.productos_dict[producto_nombre]

            self.cursor.execute("""
                INSERT INTO ventas (producto_id, cantidad, precio_unitario, fecha_hora)
                VALUES (?, ?, ?, ?)
            """, (producto_id, cantidad, precio, fecha_hora))
            self.db.conn.commit()

            self.actualizar_resumen_inicio()
            self.actualizar_ventas_recientes()
            self.limpiar_formulario_venta()

            messagebox.showinfo("Éxito", "Venta registrada correctamente.")
            self.entry_cantidad.focus()

        except ValueError:
            messagebox.showerror("Error", "Revisa cantidad, precio o formato de fecha.")

    def reporte_por_producto(self):
        self.text_reportes.delete("1.0", tk.END)

        self.cursor.execute("""
            SELECT p.nombre,
                   SUM(v.cantidad) AS total_unidades,
                   SUM(v.cantidad * v.precio_unitario) AS total_ingresos
            FROM ventas v
            JOIN productos p ON v.producto_id = p.id
            GROUP BY p.nombre
            ORDER BY total_unidades DESC
        """)
        resultados = self.cursor.fetchall()

        if not resultados:
            self.text_reportes.insert(tk.END, "No hay ventas registradas.\n")
            return

        self.text_reportes.insert(tk.END, "REPORTE DE VENTAS POR PRODUCTO\n")
        self.text_reportes.insert(tk.END, "=" * 50 + "\n\n")

        for nombre, unidades, ingresos in resultados:
            self.text_reportes.insert(
                tk.END,
                f"Producto: {nombre}\n"
                f"Unidades vendidas: {unidades}\n"
                f"Ingresos: RD${ingresos:,.2f}\n\n"
            )

    def reporte_por_hora(self):
        self.text_reportes.delete("1.0", tk.END)

        self.cursor.execute("""
            SELECT strftime('%H', fecha_hora) AS hora,
                   SUM(cantidad) AS total_unidades,
                   SUM(cantidad * precio_unitario) AS total_ingresos
            FROM ventas
            GROUP BY hora
            ORDER BY hora
        """)
        resultados = self.cursor.fetchall()

        if not resultados:
            self.text_reportes.insert(tk.END, "No hay ventas registradas.\n")
            return

        self.text_reportes.insert(tk.END, "REPORTE DE VENTAS POR HORA\n")
        self.text_reportes.insert(tk.END, "=" * 50 + "\n\n")

        for hora, unidades, ingresos in resultados:
            self.text_reportes.insert(
                tk.END,
                f"Hora: {hora}:00\n"
                f"Unidades vendidas: {unidades}\n"
                f"Ingresos: RD${ingresos:,.2f}\n\n"
            )

    def reporte_por_dia(self):
        self.text_reportes.delete("1.0", tk.END)

        self.cursor.execute("""
            SELECT CASE strftime('%w', fecha_hora)
                WHEN '0' THEN 'Domingo'
                WHEN '1' THEN 'Lunes'
                WHEN '2' THEN 'Martes'
                WHEN '3' THEN 'Miércoles'
                WHEN '4' THEN 'Jueves'
                WHEN '5' THEN 'Viernes'
                WHEN '6' THEN 'Sábado'
            END AS dia_semana,
            SUM(cantidad) AS total_unidades,
            SUM(cantidad * precio_unitario) AS total_ingresos
            FROM ventas
            GROUP BY strftime('%w', fecha_hora)
            ORDER BY strftime('%w', fecha_hora)
        """)
        resultados = self.cursor.fetchall()

        if not resultados:
            self.text_reportes.insert(tk.END, "No hay ventas registradas.\n")
            return

        self.text_reportes.insert(tk.END, "REPORTE DE VENTAS POR DÍA\n")
        self.text_reportes.insert(tk.END, "=" * 50 + "\n\n")

        for dia, unidades, ingresos in resultados:
            self.text_reportes.insert(
                tk.END,
                f"Día: {dia}\n"
                f"Unidades vendidas: {unidades}\n"
                f"Ingresos: RD${ingresos:,.2f}\n\n"
            )

    def generar_recomendaciones(self):
        self.text_recomendaciones.delete("1.0", tk.END)

        self.cursor.execute("""
            SELECT p.nombre, strftime('%H', v.fecha_hora) AS hora, SUM(v.cantidad) AS total
            FROM ventas v
            JOIN productos p ON v.producto_id = p.id
            GROUP BY p.nombre, hora
            ORDER BY total DESC
            LIMIT 5
        """)
        top_producto_hora = self.cursor.fetchall()

        self.cursor.execute("""
            SELECT CASE strftime('%w', fecha_hora)
                WHEN '0' THEN 'Domingo'
                WHEN '1' THEN 'Lunes'
                WHEN '2' THEN 'Martes'
                WHEN '3' THEN 'Miércoles'
                WHEN '4' THEN 'Jueves'
                WHEN '5' THEN 'Viernes'
                WHEN '6' THEN 'Sábado'
            END AS dia_semana,
            SUM(cantidad) AS total
            FROM ventas
            GROUP BY strftime('%w', fecha_hora)
            ORDER BY total DESC
            LIMIT 1
        """)
        mejor_dia = self.cursor.fetchone()

        self.cursor.execute("""
            SELECT p.nombre, SUM(v.cantidad) AS total
            FROM ventas v
            JOIN productos p ON v.producto_id = p.id
            GROUP BY p.nombre
            ORDER BY total DESC
            LIMIT 3
        """)
        top_productos = self.cursor.fetchall()

        if not top_producto_hora and not mejor_dia and not top_productos:
            self.text_recomendaciones.insert(tk.END, "No hay suficientes ventas registradas para generar recomendaciones.\n")
            return

        self.text_recomendaciones.insert(tk.END, "RECOMENDACIONES AUTOMÁTICAS\n")
        self.text_recomendaciones.insert(tk.END, "=" * 55 + "\n\n")

        if top_productos:
            self.text_recomendaciones.insert(tk.END, "1. Productos más fuertes\n")
            for nombre, total in top_productos:
                self.text_recomendaciones.insert(
                    tk.END,
                    f"• {nombre}: priorizar inventario y visibilidad. Total vendido: {total}\n"
                )
            self.text_recomendaciones.insert(tk.END, "\n")

        if top_producto_hora:
            self.text_recomendaciones.insert(tk.END, "2. Horas recomendadas para impulsar productos\n")
            for nombre, hora, total in top_producto_hora:
                self.text_recomendaciones.insert(
                    tk.END,
                    f"• {nombre}: mejor salida a las {hora}:00. Conviene promocionarlo cerca de esa hora. Unidades: {total}\n"
                )
            self.text_recomendaciones.insert(tk.END, "\n")

        if mejor_dia:
            dia, total = mejor_dia
            self.text_recomendaciones.insert(
                tk.END,
                f"3. Día más fuerte\n• {dia} es el día con mayor movimiento. Total de unidades: {total}\n\n"
            )

        self.text_recomendaciones.insert(
            tk.END,
            "4. Acciones sugeridas\n"
            "• Crear combos en horas de mayor tráfico.\n"
            "• Aplicar descuentos en horas lentas.\n"
            "• Preparar más stock de los productos más vendidos.\n"
            "• Colocar productos clave en zonas visibles.\n"
        )

    def cerrar_sesion(self):
        self.root.destroy()
        abrir_login(self.db)

    def cerrar(self):
        self.db.cerrar()
        self.root.destroy()


def abrir_login(db):
    login_root = tk.Tk()
    LoginWindow(login_root, db)
    login_root.mainloop()


def abrir_app_principal(db, username, rol):
    app_root = tk.Tk()
    app = CafeteriaApp(app_root, db, username, rol)
    app_root.protocol("WM_DELETE_WINDOW", app.cerrar)
    app_root.mainloop()


if __name__ == "__main__":
    db = DatabaseManager(DB_NAME)
    abrir_login(db)