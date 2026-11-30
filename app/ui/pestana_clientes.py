import tkinter as tk
from tkinter import messagebox, ttk

from app import servicios
from app.servicios import ErrorNegocio
from app.ui.tabla import crear_tabla, id_seleccionado, llenar_tabla


class PestanaClientes(ttk.Frame):
    def __init__(self, padre, ventana):
        super().__init__(padre, padding=10)
        self.ventana = ventana

        # formulario
        formulario = ttk.LabelFrame(self, text="Cliente", padding=10)
        formulario.pack(side="left", fill="y", padx=(0, 10))
        self.nombre = tk.StringVar()
        self.correo = tk.StringVar()
        self.telefono = tk.StringVar()
        for texto, variable in [
            ("Nombre:", self.nombre),
            ("Correo:", self.correo),
            ("Teléfono:", self.telefono),
        ]:
            ttk.Label(formulario, text=texto).pack(anchor="w")
            ttk.Entry(formulario, textvariable=variable, width=30).pack(pady=(0, 8))
        ttk.Button(formulario, text="Agregar", command=self.agregar).pack(fill="x", pady=2)
        ttk.Button(formulario, text="Modificar", command=self.modificar).pack(fill="x", pady=2)
        ttk.Button(formulario, text="Eliminar", command=self.eliminar).pack(fill="x", pady=2)
        ttk.Button(formulario, text="Limpiar", command=self.limpiar).pack(fill="x", pady=2)

        # tabla
        self.tabla = crear_tabla(
            self, [("ID", 50), ("Nombre", 200), ("Correo", 250), ("Teléfono", 150)]
        )
        self.tabla.bind("<<TreeviewSelect>>", self.al_seleccionar)

    def actualizar(self):
        filas = [(c.id, c.nombre, c.correo, c.telefono) for c in servicios.listar_clientes()]
        llenar_tabla(self.tabla, filas)

    def al_seleccionar(self, _evento):
        if id_seleccionado(self.tabla) is not None:
            _, nombre, correo, telefono = self.tabla.item(self.tabla.selection()[0], "values")
            self.nombre.set(nombre)
            self.correo.set(correo)
            self.telefono.set(telefono)

    def limpiar(self):
        self.nombre.set("")
        self.correo.set("")
        self.telefono.set("")
        self.tabla.selection_remove(self.tabla.selection())

    def agregar(self):
        try:
            servicios.guardar_cliente(self.nombre.get(), self.correo.get(), self.telefono.get())
        except ErrorNegocio as error:
            messagebox.showerror("Error", str(error))
            return
        self.limpiar()
        self.ventana.actualizar_todo()

    def modificar(self):
        cliente_id = id_seleccionado(self.tabla)
        if cliente_id is None:
            messagebox.showwarning("Atención", "Seleccione un cliente de la tabla.")
            return
        try:
            servicios.guardar_cliente(
                self.nombre.get(), self.correo.get(), self.telefono.get(), cliente_id
            )
        except ErrorNegocio as error:
            messagebox.showerror("Error", str(error))
            return
        self.ventana.actualizar_todo()

    def eliminar(self):
        cliente_id = id_seleccionado(self.tabla)
        if cliente_id is None:
            messagebox.showwarning("Atención", "Seleccione un cliente de la tabla.")
            return
        if not messagebox.askyesno("Confirmar", "¿Eliminar el cliente seleccionado?"):
            return
        try:
            servicios.eliminar_cliente(cliente_id)
        except ErrorNegocio as error:
            messagebox.showerror("No se puede eliminar", str(error))
            return
        self.limpiar()
        self.ventana.actualizar_todo()
