# Proyecto final Programacion II - arriendo de equipos deportivos
# para abrir: python main.py
# con --ejemplo se cargan datos de prueba (solo si la bd esta vacia)
import sys

from app.database import iniciar_db
from app.datos_ejemplo import cargar_datos_ejemplo
from app.ui.ventana import VentanaPrincipal

if __name__ == "__main__":
    iniciar_db()
    if "--ejemplo" in sys.argv:
        if cargar_datos_ejemplo():
            print("Datos de ejemplo cargados.")
        else:
            print("La base de datos ya tiene datos.")
    VentanaPrincipal().mainloop()
