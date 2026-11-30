# graficos con matplotlib
from app import servicios

COLOR = "#257de0"


def dibujar_barras(ax, datos, titulo):
    ax.clear()
    ax.set_title(titulo, fontweight="bold")
    if not datos:
        ax.text(0.5, 0.5, "Sin arriendos registrados", ha="center", transform=ax.transAxes)
        return
    nombres = [fila[0] for fila in datos][::-1]  # se invierte para que el mayor quede arriba
    cantidades = [fila[1] for fila in datos][::-1]
    barras = ax.barh(nombres, cantidades, color=COLOR)
    ax.bar_label(barras, padding=3)  # pone el numero en cada barra
    ax.set_xlabel("Cantidad de arriendos")
    ax.spines[["top", "right"]].set_visible(False)


def dibujar_graficos(figura):
    # los 2 graficos que pide el enunciado
    figura.clear()
    ax1, ax2 = figura.subplots(1, 2)
    dibujar_barras(ax1, servicios.arriendos_por_categoria(), "Arriendos por categoría")
    dibujar_barras(ax2, servicios.equipos_mas_arrendados(), "Equipos más arrendados (top 5)")
