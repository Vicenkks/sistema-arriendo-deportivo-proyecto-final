# funciones para las tablas (treeview) que se usan en todas las pestañas
from tkinter import ttk


def crear_tabla(padre, columnas):
    # columnas es una lista de (titulo, ancho)
    marco = ttk.Frame(padre)
    marco.pack(fill="both", expand=True)
    tabla = ttk.Treeview(marco, columns=[c[0] for c in columnas], show="headings", height=15)
    for titulo, ancho in columnas:
        tabla.heading(titulo, text=titulo)
        tabla.column(titulo, width=ancho)
    barra = ttk.Scrollbar(marco, orient="vertical", command=tabla.yview)
    tabla.configure(yscrollcommand=barra.set)
    tabla.pack(side="left", fill="both", expand=True)
    barra.pack(side="right", fill="y")
    return tabla


def llenar_tabla(tabla, filas):
    # borra todo y vuelve a llenar, el primer valor de la fila es el id
    tabla.delete(*tabla.get_children())
    for fila in filas:
        tabla.insert("", "end", iid=fila[0], values=fila)


def id_seleccionado(tabla):
    # retorna None si no hay nada seleccionado
    seleccion = tabla.selection()
    return int(seleccion[0]) if seleccion else None
