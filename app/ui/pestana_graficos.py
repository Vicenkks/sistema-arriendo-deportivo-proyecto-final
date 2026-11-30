from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure

from app.graficos import dibujar_graficos


class PestanaGraficos(ttk.Frame):
    def __init__(self, padre, ventana):
        super().__init__(padre, padding=10)
        ttk.Button(self, text="Actualizar gráficos", command=self.actualizar).pack(anchor="w")

        # FigureCanvasTkAgg sirve para meter el grafico en la ventana de tkinter
        self.figura = Figure(figsize=(10, 5), layout="constrained")
        self.canvas = FigureCanvasTkAgg(self.figura, master=self)
        NavigationToolbar2Tk(self.canvas, self)  # barra para hacer zoom y guardar
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def actualizar(self):
        dibujar_graficos(self.figura)
        self.canvas.draw()
