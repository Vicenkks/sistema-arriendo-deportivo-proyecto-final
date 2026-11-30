# modelos (tablas) de la bd
# una categoria tiene muchos equipos, un equipo tiene muchos arriendos
# y un cliente tiene muchos arriendos
from datetime import date

from sqlalchemy import CheckConstraint, Date, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

ACTIVO = "ACTIVO"
DEVUELTO = "DEVUELTO"


class Categoria(Base):
    __tablename__ = "categorias"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    descripcion: Mapped[str] = mapped_column(String(200), default="")

    equipos: Mapped[list["Equipo"]] = relationship(back_populates="categoria")


class Equipo(Base):
    __tablename__ = "equipos"
    __table_args__ = (
        CheckConstraint("precio_diario > 0"),
        CheckConstraint("stock_total >= 0"),
        CheckConstraint("stock_disponible >= 0"),
        CheckConstraint("stock_disponible <= stock_total"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(80), nullable=False)
    categoria_id: Mapped[int] = mapped_column(ForeignKey("categorias.id"), nullable=False)
    precio_diario: Mapped[float] = mapped_column(Float, nullable=False)
    stock_total: Mapped[int] = mapped_column(Integer, nullable=False)
    stock_disponible: Mapped[int] = mapped_column(Integer, nullable=False)
    tipo: Mapped[str] = mapped_column(String(20), nullable=False)

    # lazy="joined" para que traiga la categoria junto con el equipo
    categoria: Mapped[Categoria] = relationship(back_populates="equipos", lazy="joined")
    arriendos: Mapped[list["Arriendo"]] = relationship(back_populates="equipo")

    # herencia: todos los tipos van en la misma tabla y la columna tipo dice cual es
    __mapper_args__ = {"polymorphic_on": "tipo", "polymorphic_identity": "GENERAL"}

    # cada subclase cambia estos valores
    NOMBRE_TIPO = "General"
    GARANTIA_POR_UNIDAD = 0

    def calcular_garantia(self, cantidad):
        return self.GARANTIA_POR_UNIDAD * cantidad


# subclases de Equipo, son las que crea el factory method (ver factory.py)
class Balon(Equipo):
    __mapper_args__ = {"polymorphic_identity": "BALON"}
    NOMBRE_TIPO = "Balón"
    GARANTIA_POR_UNIDAD = 2000


class Bicicleta(Equipo):
    __mapper_args__ = {"polymorphic_identity": "BICICLETA"}
    NOMBRE_TIPO = "Bicicleta"
    GARANTIA_POR_UNIDAD = 20000


class Acuatico(Equipo):
    __mapper_args__ = {"polymorphic_identity": "ACUATICO"}
    NOMBRE_TIPO = "Acuático"
    GARANTIA_POR_UNIDAD = 30000


class Cliente(Base):
    __tablename__ = "clientes"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100), nullable=False)
    correo: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    telefono: Mapped[str] = mapped_column(String(20), default="")

    arriendos: Mapped[list["Arriendo"]] = relationship(back_populates="cliente")


class Arriendo(Base):
    __tablename__ = "arriendos"
    __table_args__ = (
        CheckConstraint("cantidad > 0"),
        CheckConstraint("fecha_fin_prevista >= fecha_inicio"),
        CheckConstraint("estado IN ('ACTIVO', 'DEVUELTO')"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    equipo_id: Mapped[int] = mapped_column(ForeignKey("equipos.id"), nullable=False)
    cliente_id: Mapped[int] = mapped_column(ForeignKey("clientes.id"), nullable=False)
    fecha_inicio: Mapped[date] = mapped_column(Date, nullable=False)
    fecha_fin_prevista: Mapped[date] = mapped_column(Date, nullable=False)
    cantidad: Mapped[int] = mapped_column(Integer, nullable=False)
    estado: Mapped[str] = mapped_column(String(10), nullable=False, default=ACTIVO)
    # atributos extra que agregué
    garantia: Mapped[float] = mapped_column(Float, default=0)
    fecha_devolucion: Mapped[date | None] = mapped_column(Date, nullable=True)

    equipo: Mapped[Equipo] = relationship(back_populates="arriendos", lazy="joined")
    cliente: Mapped[Cliente] = relationship(back_populates="arriendos", lazy="joined")
