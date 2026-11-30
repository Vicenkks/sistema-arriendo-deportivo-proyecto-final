import tkinter as tk
from datetime import date, timedelta
from tkinter import messagebox, ttk

from app import servicios
from app.models import ACTIVO, DEVUELTO
from app.servicios import ErrorNegocio
from app.ui.tabla import crear_tabla, id_seleccionado, llenar_tabla

FILTROS = {"Arriendos activos": ACTIVO, "Devueltos": DEVUELTO, "Historial completo": None}


class PestanaArriendos(ttk.Frame):
    def __init__(self, padre, ventana):
        super().__init__(padre, padding=10)
        self.ventana = ventana

        # formulario del arriendo
        formulario = ttk.LabelFrame(self, text="Nuevo arriendo", padding=10)
        formulario.pack(side="left", fill="y", padx=(0, 10))
        self.cantidad = tk.StringVar(value="1")
        self.fecha_inicio = tk.StringVar(value=date.today().isoformat())
        self.fecha_fin = tk.StringVar(value=(date.today() + timedelta(days=1)).isoformat())

        ttk.Label(formulario, text="Cliente:").pack(anchor="w")
        self.combo_cliente = ttk.Combobox(formulario, state="readonly", width=32)
        self.combo_cliente.pack(pady=(0, 8))
        ttk.Label(formulario, text="Equipo:").pack(anchor="w")
        self.combo_equipo = ttk.Combobox(formulario, state="readonly", width=32)
        self.combo_equipo.pack(pady=(0, 8))
        ttk.Label(formulario, text="Cantidad:").pack(anchor="w")
        ttk.Entry(formulario, textvariable=self.cantidad, width=34).pack(pady=(0, 8))
        ttk.Label(formulario, text="Fecha inicio (AAAA-MM-DD):").pack(anchor="w")
        ttk.Entry(formulario, textvariable=self.fecha_inicio, width=34).pack(pady=(0, 8))
        ttk.Label(formulario, text="Fecha término prevista (AAAA-MM-DD):").pack(anchor="w")
        ttk.Entry(formulario, textvariable=self.fecha_fin, width=34).pack(pady=(0, 8))
        ttk.Button(formulario, text="Registrar arriendo", command=self.registrar).pack(
            fill="x", pady=(5, 0)
        )

        # filtro, tabla y boton para devolver
        barra = ttk.Frame(self)
        barra.pack(fill="x", pady=(0, 5))
        ttk.Label(barra, text="Mostrar:").pack(side="left")
        self.combo_filtro = ttk.Combobox(barra, values=list(FILTROS), state="readonly")
        self.combo_filtro.current(0)
        self.combo_filtro.pack(side="left", padx=5)
        self.combo_filtro.bind("<<ComboboxSelected>>", lambda _e: self.actualizar())
        ttk.Button(barra, text="Registrar devolución", command=self.devolver).pack(side="right")

        self.tabla = crear_tabla(
            self,
            [("N°", 35), ("Cliente", 125), ("Equipo", 135), ("Cant.", 45), ("Inicio", 85),
             ("Término", 85), ("Garantía", 75), ("Estado", 95), ("Devuelto", 85)],
        )

    def actualizar(self):
        self.combo_cliente["values"] = [
            f"{c.id} - {c.nombre}" for c in servicios.listar_clientes()
        ]
        self.combo_equipo["values"] = [
            f"{e.id} - {e.nombre} (disponibles: {e.stock_disponible})"
            for e in servicios.listar_equipos()
        ]
        estado = FILTROS[self.combo_filtro.get()]
        filas = [
            (a.id, a.cliente.nombre, a.equipo.nombre, a.cantidad, a.fecha_inicio,
             a.fecha_fin_prevista, f"${a.garantia:,.0f}", a.estado, a.fecha_devolucion or "-")
            for a in servicios.listar_arriendos(estado)
        ]
        llenar_tabla(self.tabla, filas)

    def registrar(self):
        try:
            if not self.combo_cliente.get() or not self.combo_equipo.get():
                raise ErrorNegocio("Debe seleccionar un cliente y un equipo.")
            cliente_id = int(self.combo_cliente.get().split(" - ")[0])
            equipo_id = int(self.combo_equipo.get().split(" - ")[0])
            try:
                cantidad = int(self.cantidad.get())
                inicio = date.fromisoformat(self.fecha_inicio.get())
                fin = date.fromisoformat(self.fecha_fin.get())
            except ValueError:
                raise ErrorNegocio(
                    "La cantidad debe ser un número entero y las fechas deben tener "
                    "el formato AAAA-MM-DD."
                )
            arriendo = servicios.registrar_arriendo(equipo_id, cliente_id, cantidad, inicio, fin)
        except ErrorNegocio as error:
            messagebox.showerror("Arriendo rechazado", str(error))
            return
        messagebox.showinfo(
            "Arriendo registrado",
            f"Arriendo N° {arriendo.id} registrado como ACTIVO.\n"
            f"Garantía a cobrar: ${arriendo.garantia:,.0f}",
        )
        self.combo_equipo.set("")
        self.ventana.actualizar_todo()

    def devolver(self):
        arriendo_id = id_seleccionado(self.tabla)
        if arriendo_id is None:
            messagebox.showwarning("Atención", "Seleccione un arriendo de la tabla.")
            return
        try:
            arriendo = servicios.devolver_arriendo(arriendo_id)
        except ErrorNegocio as error:
            messagebox.showerror("Devolución rechazada", str(error))
            return
        messagebox.showinfo(
            "Devolución registrada",
            f"Arriendo N° {arriendo.id} DEVUELTO. Se restituyeron {arriendo.cantidad} unidad(es).",
        )
        self.ventana.actualizar_todo()
