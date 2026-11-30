import tkinter as tk
from tkinter import messagebox, ttk

from app import servicios
from app.factory import CREADORES
from app.servicios import ErrorNegocio
from app.ui.tabla import crear_tabla, id_seleccionado, llenar_tabla


class PestanaEquipos(ttk.Frame):
    def __init__(self, padre, ventana):
        super().__init__(padre, padding=10)
        self.ventana = ventana

        # formulario
        formulario = ttk.LabelFrame(self, text="Equipo", padding=10)
        formulario.pack(side="left", fill="y", padx=(0, 10))
        self.nombre = tk.StringVar()
        self.precio = tk.StringVar()
        self.stock = tk.StringVar()

        ttk.Label(formulario, text="Tipo (Factory Method):").pack(anchor="w")
        self.combo_tipo = ttk.Combobox(
            formulario, values=list(CREADORES), state="readonly", width=28
        )
        self.combo_tipo.pack(pady=(0, 8))
        ttk.Label(formulario, text="Nombre:").pack(anchor="w")
        ttk.Entry(formulario, textvariable=self.nombre, width=30).pack(pady=(0, 8))
        ttk.Label(formulario, text="Categoría:").pack(anchor="w")
        self.combo_categoria = ttk.Combobox(formulario, state="readonly", width=28)
        self.combo_categoria.pack(pady=(0, 8))
        ttk.Label(formulario, text="Precio diario:").pack(anchor="w")
        ttk.Entry(formulario, textvariable=self.precio, width=30).pack(pady=(0, 8))
        ttk.Label(formulario, text="Stock total:").pack(anchor="w")
        ttk.Entry(formulario, textvariable=self.stock, width=30).pack(pady=(0, 8))

        ttk.Button(formulario, text="Agregar", command=self.agregar).pack(fill="x", pady=2)
        ttk.Button(formulario, text="Modificar", command=self.modificar).pack(fill="x", pady=2)
        ttk.Button(formulario, text="Eliminar", command=self.eliminar).pack(fill="x", pady=2)
        ttk.Button(formulario, text="Limpiar", command=self.limpiar).pack(fill="x", pady=2)
        ttk.Label(formulario, text="El tipo solo se elige al agregar.", foreground="gray").pack(
            pady=(8, 0)
        )

        # filtro y tabla
        self.solo_disponibles = tk.BooleanVar()
        ttk.Checkbutton(
            self,
            text="Mostrar solo equipos disponibles",
            variable=self.solo_disponibles,
            command=self.actualizar,
        ).pack(anchor="w", pady=(0, 5))
        self.tabla = crear_tabla(
            self,
            [("ID", 40), ("Nombre", 180), ("Tipo", 90), ("Categoría", 140),
             ("Precio/día", 90), ("Stock total", 80), ("Disponible", 80)],
        )
        self.tabla.bind("<<TreeviewSelect>>", self.al_seleccionar)

    def actualizar(self):
        # el combobox muestra "id - nombre"
        self.combo_categoria["values"] = [
            f"{c.id} - {c.nombre}" for c in servicios.listar_categorias()
        ]
        filas = [
            (e.id, e.nombre, e.tipo, e.categoria.nombre, f"{e.precio_diario:g}",
             e.stock_total, e.stock_disponible)
            for e in servicios.listar_equipos(self.solo_disponibles.get())
        ]
        llenar_tabla(self.tabla, filas)

    def al_seleccionar(self, _evento):
        if id_seleccionado(self.tabla) is None:
            return
        valores = self.tabla.item(self.tabla.selection()[0], "values")
        _, nombre, tipo, categoria, precio, stock_total, _ = valores
        self.nombre.set(nombre)
        self.combo_tipo.set(tipo)
        for opcion in self.combo_categoria["values"]:
            if opcion.split(" - ", 1)[1] == categoria:
                self.combo_categoria.set(opcion)
        self.precio.set(precio)
        self.stock.set(stock_total)

    def limpiar(self):
        self.nombre.set("")
        self.precio.set("")
        self.stock.set("")
        self.combo_tipo.set("")
        self.combo_categoria.set("")
        self.tabla.selection_remove(self.tabla.selection())

    def leer_formulario(self):
        # lee el formulario y pasa los datos a numero
        if not self.combo_categoria.get():
            raise ErrorNegocio("Debe seleccionar una categoría.")
        categoria_id = int(self.combo_categoria.get().split(" - ")[0])
        try:
            precio = float(self.precio.get())
            stock = int(self.stock.get())
        except ValueError:
            raise ErrorNegocio("El precio debe ser un número y el stock un número entero.")
        return self.nombre.get(), categoria_id, precio, stock

    def agregar(self):
        try:
            nombre, categoria_id, precio, stock = self.leer_formulario()
            servicios.crear_equipo(self.combo_tipo.get(), nombre, categoria_id, precio, stock)
        except ErrorNegocio as error:
            messagebox.showerror("Error", str(error))
            return
        self.limpiar()
        self.ventana.actualizar_todo()

    def modificar(self):
        equipo_id = id_seleccionado(self.tabla)
        if equipo_id is None:
            messagebox.showwarning("Atención", "Seleccione un equipo de la tabla.")
            return
        try:
            nombre, categoria_id, precio, stock = self.leer_formulario()
            servicios.modificar_equipo(equipo_id, nombre, categoria_id, precio, stock)
        except ErrorNegocio as error:
            messagebox.showerror("Error", str(error))
            return
        self.ventana.actualizar_todo()

    def eliminar(self):
        equipo_id = id_seleccionado(self.tabla)
        if equipo_id is None:
            messagebox.showwarning("Atención", "Seleccione un equipo de la tabla.")
            return
        if not messagebox.askyesno("Confirmar", "¿Eliminar el equipo seleccionado?"):
            return
        try:
            servicios.eliminar_equipo(equipo_id)
        except ErrorNegocio as error:
            messagebox.showerror("No se puede eliminar", str(error))
            return
        self.limpiar()
        self.ventana.actualizar_todo()
