# Factory Method
# CreadorEquipo es la clase abstracta y tiene el metodo crear_equipo()
# cada creador hijo decide que tipo de equipo crear (Balon, Bicicleta, etc)
# asi en servicios.py no hay que poner un if por cada tipo
from abc import ABC, abstractmethod

from app.models import Acuatico, Balon, Bicicleta, Equipo


class CreadorEquipo(ABC):
    @abstractmethod
    def crear_equipo(self) -> Equipo:
        # este es el factory method, cada creador lo implementa
        pass

    def construir(self, nombre, categoria_id, precio_diario, stock_total):
        equipo = self.crear_equipo()
        equipo.nombre = nombre
        equipo.categoria_id = categoria_id
        equipo.precio_diario = precio_diario
        equipo.stock_total = stock_total
        equipo.stock_disponible = stock_total  # al crearlo esta todo disponible
        return equipo


class CreadorGeneral(CreadorEquipo):
    def crear_equipo(self):
        return Equipo()


class CreadorBalon(CreadorEquipo):
    def crear_equipo(self):
        return Balon()


class CreadorBicicleta(CreadorEquipo):
    def crear_equipo(self):
        return Bicicleta()


class CreadorAcuatico(CreadorEquipo):
    def crear_equipo(self):
        return Acuatico()


CREADORES = {
    "GENERAL": CreadorGeneral(),
    "BALON": CreadorBalon(),
    "BICICLETA": CreadorBicicleta(),
    "ACUATICO": CreadorAcuatico(),
}


def crear_equipo_por_tipo(tipo, nombre, categoria_id, precio_diario, stock_total):
    creador = CREADORES[tipo]
    return creador.construir(nombre, categoria_id, precio_diario, stock_total)
