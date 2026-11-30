# aca estan las funciones que validan y guardan en la bd
# si algo esta mal se lanza ErrorNegocio y como no se hace commit no se guarda nada
from datetime import date

from sqlalchemy import func, select

from app.database import Session
from app.factory import CREADORES, crear_equipo_por_tipo
from app.models import ACTIVO, DEVUELTO, Arriendo, Categoria, Cliente, Equipo


class ErrorNegocio(Exception):
    # error que despues se muestra en un messagebox
    pass


def obtener(sesion, modelo, id_, nombre):
    # busca por id, si no lo encuentra tira error
    objeto = sesion.get(modelo, id_) if id_ else None
    if objeto is None:
        raise ErrorNegocio(f"El {nombre} seleccionado no existe.")
    return objeto


# ===== CATEGORIAS =====
def listar_categorias():
    with Session() as sesion:
        return sesion.scalars(select(Categoria).order_by(Categoria.nombre)).all()


def guardar_categoria(nombre, descripcion="", categoria_id=None):
    # si no viene categoria_id se crea una nueva, si viene se modifica
    nombre = nombre.strip()
    if not nombre:
        raise ErrorNegocio("El nombre de la categoría es obligatorio.")
    with Session() as sesion:
        repetida = sesion.scalar(select(Categoria).where(Categoria.nombre == nombre))
        if repetida and repetida.id != categoria_id:
            raise ErrorNegocio(f"Ya existe una categoría llamada '{nombre}'.")
        if categoria_id is None:
            categoria = Categoria()
            sesion.add(categoria)
        else:
            categoria = obtener(sesion, Categoria, categoria_id, "categoría")
        categoria.nombre = nombre
        categoria.descripcion = descripcion.strip()
        sesion.commit()
        return categoria


def eliminar_categoria(categoria_id):
    with Session() as sesion:
        categoria = obtener(sesion, Categoria, categoria_id, "categoría")
        if categoria.equipos:
            raise ErrorNegocio(
                f"No se puede eliminar '{categoria.nombre}': tiene "
                f"{len(categoria.equipos)} equipo(s). Elimine o cambie esos equipos primero."
            )
        sesion.delete(categoria)
        sesion.commit()


# ===== EQUIPOS =====
def listar_equipos(solo_disponibles=False):
    with Session() as sesion:
        consulta = select(Equipo).order_by(Equipo.nombre)
        if solo_disponibles:
            consulta = consulta.where(Equipo.stock_disponible > 0)
        return sesion.scalars(consulta).all()


def validar_datos_equipo(nombre, precio_diario, stock_total):
    if not nombre.strip():
        raise ErrorNegocio("El nombre del equipo es obligatorio.")
    if precio_diario <= 0:
        raise ErrorNegocio("El precio diario debe ser mayor que 0.")
    if stock_total < 0:
        raise ErrorNegocio("El stock total no puede ser negativo.")


def crear_equipo(tipo, nombre, categoria_id, precio_diario, stock_total):
    validar_datos_equipo(nombre, precio_diario, stock_total)
    if tipo not in CREADORES:
        raise ErrorNegocio("Debe seleccionar un tipo de equipo válido.")
    with Session() as sesion:
        obtener(sesion, Categoria, categoria_id, "categoría")
        # aca se usa el factory method
        equipo = crear_equipo_por_tipo(
            tipo, nombre.strip(), categoria_id, precio_diario, stock_total
        )
        sesion.add(equipo)
        sesion.commit()
        return equipo


def modificar_equipo(equipo_id, nombre, categoria_id, precio_diario, stock_total):
    validar_datos_equipo(nombre, precio_diario, stock_total)
    with Session() as sesion:
        equipo = obtener(sesion, Equipo, equipo_id, "equipo")
        obtener(sesion, Categoria, categoria_id, "categoría")
        # hay que mantener las unidades que estan arrendadas
        arrendadas = equipo.stock_total - equipo.stock_disponible
        if stock_total < arrendadas:
            raise ErrorNegocio(
                f"El stock total no puede ser menor que {arrendadas}: "
                "esas unidades están arrendadas."
            )
        equipo.nombre = nombre.strip()
        equipo.categoria_id = categoria_id
        equipo.precio_diario = precio_diario
        equipo.stock_total = stock_total
        equipo.stock_disponible = stock_total - arrendadas
        sesion.commit()
        return equipo


def eliminar_equipo(equipo_id):
    with Session() as sesion:
        equipo = obtener(sesion, Equipo, equipo_id, "equipo")
        if equipo.arriendos:
            raise ErrorNegocio(
                f"No se puede eliminar '{equipo.nombre}': tiene "
                f"{len(equipo.arriendos)} arriendo(s) registrados (se conserva el historial)."
            )
        sesion.delete(equipo)
        sesion.commit()


# ===== CLIENTES =====
def listar_clientes():
    with Session() as sesion:
        return sesion.scalars(select(Cliente).order_by(Cliente.nombre)).all()


def guardar_cliente(nombre, correo, telefono="", cliente_id=None):
    # igual que guardar_categoria, sin id crea y con id modifica
    nombre, correo = nombre.strip(), correo.strip().lower()
    if not nombre:
        raise ErrorNegocio("El nombre del cliente es obligatorio.")
    if "@" not in correo or "." not in correo:
        raise ErrorNegocio("Ingrese un correo válido (ejemplo: ana@correo.cl).")
    with Session() as sesion:
        repetido = sesion.scalar(select(Cliente).where(Cliente.correo == correo))
        if repetido and repetido.id != cliente_id:
            raise ErrorNegocio(f"Ya existe un cliente con el correo '{correo}'.")
        if cliente_id is None:
            cliente = Cliente()
            sesion.add(cliente)
        else:
            cliente = obtener(sesion, Cliente, cliente_id, "cliente")
        cliente.nombre = nombre
        cliente.correo = correo
        cliente.telefono = telefono.strip()
        sesion.commit()
        return cliente


def eliminar_cliente(cliente_id):
    with Session() as sesion:
        cliente = obtener(sesion, Cliente, cliente_id, "cliente")
        if cliente.arriendos:
            raise ErrorNegocio(
                f"No se puede eliminar a '{cliente.nombre}': tiene "
                f"{len(cliente.arriendos)} arriendo(s) registrados (se conserva el historial)."
            )
        sesion.delete(cliente)
        sesion.commit()


# ===== ARRIENDOS Y DEVOLUCIONES =====
def registrar_arriendo(equipo_id, cliente_id, cantidad, fecha_inicio, fecha_fin_prevista):
    if cantidad <= 0:
        raise ErrorNegocio("La cantidad debe ser mayor que 0.")
    if fecha_fin_prevista < fecha_inicio:
        raise ErrorNegocio("La fecha de término no puede ser anterior a la fecha de inicio.")
    with Session() as sesion:
        equipo = obtener(sesion, Equipo, equipo_id, "equipo")
        obtener(sesion, Cliente, cliente_id, "cliente")
        if cantidad > equipo.stock_disponible:
            raise ErrorNegocio(
                f"Stock insuficiente: pidió {cantidad} y solo hay "
                f"{equipo.stock_disponible} disponible(s) de '{equipo.nombre}'."
            )
        # se descuenta el stock y se crea el arriendo con el mismo commit
        equipo.stock_disponible -= cantidad
        arriendo = Arriendo(
            equipo_id=equipo_id,
            cliente_id=cliente_id,
            cantidad=cantidad,
            fecha_inicio=fecha_inicio,
            fecha_fin_prevista=fecha_fin_prevista,
            estado=ACTIVO,
            garantia=equipo.calcular_garantia(cantidad),  # cambia segun el tipo
        )
        sesion.add(arriendo)
        sesion.commit()
        return arriendo


def devolver_arriendo(arriendo_id):
    with Session() as sesion:
        arriendo = obtener(sesion, Arriendo, arriendo_id, "arriendo")
        if arriendo.estado == DEVUELTO:
            raise ErrorNegocio(f"El arriendo N° {arriendo.id} ya fue devuelto.")
        # se devuelven las mismas unidades que se arrendaron
        arriendo.equipo.stock_disponible += arriendo.cantidad
        arriendo.estado = DEVUELTO
        arriendo.fecha_devolucion = date.today()
        sesion.commit()
        return arriendo


def listar_arriendos(estado=None):
    # si estado es None muestra todos
    with Session() as sesion:
        consulta = select(Arriendo).order_by(Arriendo.id.desc())
        if estado:
            consulta = consulta.where(Arriendo.estado == estado)
        return sesion.scalars(consulta).unique().all()


# ===== GRAFICOS =====
def arriendos_por_categoria():
    # cuenta los arriendos de cada categoria (cuenta arriendos, no unidades)
    with Session() as sesion:
        consulta = (
            select(Categoria.nombre, func.count(Arriendo.id))
            .join(Equipo, Equipo.categoria_id == Categoria.id)
            .join(Arriendo, Arriendo.equipo_id == Equipo.id)
            .group_by(Categoria.nombre)
            .order_by(func.count(Arriendo.id).desc())
        )
        return sesion.execute(consulta).all()


def equipos_mas_arrendados(limite=5):
    # los equipos que mas se arriendan
    with Session() as sesion:
        consulta = (
            select(Equipo.nombre, func.count(Arriendo.id))
            .join(Arriendo, Arriendo.equipo_id == Equipo.id)
            .group_by(Equipo.id)
            .order_by(func.count(Arriendo.id).desc())
            .limit(limite)
        )
        return sesion.execute(consulta).all()
