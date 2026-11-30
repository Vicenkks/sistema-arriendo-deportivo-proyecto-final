import tkinter as tk
from tkinter import ttk

from app.ui.pestana_arriendos import PestanaArriendos
from app.ui.pestana_categorias import PestanaCategorias
from app.ui.pestana_clientes import PestanaClientes
from app.ui.pestana_equipos import PestanaEquipos
from app.ui.pestana_graficos import PestanaGraficos


class VentanaPrincipal(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Arriendo de Equipamiento Deportivo")
        self.geometry("1220x620")
        ttk.Style(self).theme_use("clam")

        cuaderno = ttk.Notebook(self)
        cuaderno.pack(fill="both", expand=True, padx=8, pady=8)
        self.pestanas = [
            PestanaArriendos(cuaderno, self),
            PestanaEquipos(cuaderno, self),
            PestanaCategorias(cuaderno, self),
            PestanaClientes(cuaderno, self),
            PestanaGraficos(cuaderno, self),
        ]
        nombres = ["Arriendos", "Equipos", "Categorías", "Clientes", "Gráficos"]
        for pestana, nombre in zip(self.pestanas, nombres):
            cuaderno.add(pestana, text=nombre)
        self.actualizar_todo()

    def actualizar_todo(self):
        # recarga todas las pestañas para que se vean los cambios
        for pestana in self.pestanas:
            pestana.actualizar()
