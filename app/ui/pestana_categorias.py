import tkinter as tk
from tkinter import messagebox, ttk

from app import servicios
from app.servicios import ErrorNegocio
from app.ui.tabla import crear_tabla, id_seleccionado, llenar_tabla


class PestanaCategorias(ttk.Frame):
    def __init__(self, padre, ventana):
        super().__init__(padre, padding=10)
        self.ventana = ventana

        # formulario
        formulario = ttk.LabelFrame(self, text="Categoría", padding=10)
        formulario.pack(side="left", fill="y", padx=(0, 10))
        self.nombre = tk.StringVar()
        self.descripcion = tk.StringVar()
        ttk.Label(formulario, text="Nombre:").pack(anchor="w")
        ttk.Entry(formulario, textvariable=self.nombre, width=30).pack(pady=(0, 8))
        ttk.Label(formulario, text="Descripción:").pack(anchor="w")
        ttk.Entry(formulario, textvariable=self.descripcion, width=30).pack(pady=(0, 8))
        ttk.Button(formulario, text="Agregar", command=self.agregar).pack(fill="x", pady=2)
        ttk.Button(formulario, text="Modificar", command=self.modificar).pack(fill="x", pady=2)
        ttk.Button(formulario, text="Eliminar", command=self.eliminar).pack(fill="x", pady=2)
        ttk.Button(formulario, text="Limpiar", command=self.limpiar).pack(fill="x", pady=2)

        # tabla
        self.tabla = crear_tabla(self, [("ID", 50), ("Nombre", 200), ("Descripción", 350)])
        self.tabla.bind("<<TreeviewSelect>>", self.al_seleccionar)

    def actualizar(self):
        filas = [(c.id, c.nombre, c.descripcion) for c in servicios.listar_categorias()]
        llenar_tabla(self.tabla, filas)

    def al_seleccionar(self, _evento):
        if id_seleccionado(self.tabla) is not None:
            _, nombre, descripcion = self.tabla.item(self.tabla.selection()[0], "values")
            self.nombre.set(nombre)
            self.descripcion.set(descripcion)

    def limpiar(self):
        self.nombre.set("")
        self.descripcion.set("")
        self.tabla.selection_remove(self.tabla.selection())

    def agregar(self):
        try:
            servicios.guardar_categoria(self.nombre.get(), self.descripcion.get())
        except ErrorNegocio as error:
            messagebox.showerror("Error", str(error))
            return
        self.limpiar()
        self.ventana.actualizar_todo()

    def modificar(self):
        categoria_id = id_seleccionado(self.tabla)
        if categoria_id is None:
            messagebox.showwarning("Atención", "Seleccione una categoría de la tabla.")
            return
        try:
            servicios.guardar_categoria(self.nombre.get(), self.descripcion.get(), categoria_id)
        except ErrorNegocio as error:
            messagebox.showerror("Error", str(error))
            return
        self.ventana.actualizar_todo()

    def eliminar(self):
        categoria_id = id_seleccionado(self.tabla)
        if categoria_id is None:
            messagebox.showwarning("Atención", "Seleccione una categoría de la tabla.")
            return
        if not messagebox.askyesno("Confirmar", "¿Eliminar la categoría seleccionada?"):
            return
        try:
            servicios.eliminar_categoria(categoria_id)
        except ErrorNegocio as error:
            messagebox.showerror("No se puede eliminar", str(error))
            return
        self.limpiar()
        self.ventana.actualizar_todo()
