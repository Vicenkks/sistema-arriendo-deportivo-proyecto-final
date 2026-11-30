# pruebas del proyecto, se corren con: python -m pytest
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from app import servicios  # noqa: E402
from app.database import iniciar_db  # noqa: E402
from app.models import Bicicleta  # noqa: E402
from app.servicios import ErrorNegocio  # noqa: E402

HOY = date.today()
MANANA = HOY + timedelta(days=1)


@pytest.fixture
def db(tmp_path):
    # cada test usa una bd nueva
    ruta = tmp_path / "prueba.db"
    iniciar_db(ruta)
    return ruta


def stock(equipo_id):
    return next(e for e in servicios.listar_equipos() if e.id == equipo_id).stock_disponible


def test_pruebas_minimas_de_demostracion(db):
    # paso 1: equipo con stock 5
    categoria = servicios.guardar_categoria("Ciclismo")
    equipo = servicios.crear_equipo("BICICLETA", "Bicicleta MTB", categoria.id, 15000, 5)
    assert stock(equipo.id) == 5

    # paso 2: se arriendan 2, quedan 3
    cliente = servicios.guardar_cliente("Camila Rojas", "camila@correo.cl")
    arriendo = servicios.registrar_arriendo(equipo.id, cliente.id, 2, HOY, MANANA)
    assert arriendo.estado == "ACTIVO"
    assert stock(equipo.id) == 3

    # paso 3: arrendar 4 tiene que dar error
    with pytest.raises(ErrorNegocio):
        servicios.registrar_arriendo(equipo.id, cliente.id, 4, HOY, MANANA)
    assert stock(equipo.id) == 3

    # paso 4: devolver, vuelve a 5
    assert servicios.devolver_arriendo(arriendo.id).estado == "DEVUELTO"
    assert stock(equipo.id) == 5

    # paso 5: devolver de nuevo tiene que dar error
    with pytest.raises(ErrorNegocio):
        servicios.devolver_arriendo(arriendo.id)
    assert stock(equipo.id) == 5

    # paso 6: se abre la bd de nuevo y los datos tienen que seguir
    iniciar_db(db)
    assert stock(equipo.id) == 5
    assert servicios.listar_arriendos()[0].estado == "DEVUELTO"
    assert servicios.arriendos_por_categoria() == [("Ciclismo", 1)]
    assert servicios.equipos_mas_arrendados() == [("Bicicleta MTB", 1)]


def test_factory_method_y_herencia(db):
    categoria = servicios.guardar_categoria("Ciclismo")
    equipo = servicios.crear_equipo("BICICLETA", "Bici", categoria.id, 1000, 3)
    assert isinstance(equipo, Bicicleta)
    # tiene que volver como Bicicleta por la columna tipo
    assert isinstance(servicios.listar_equipos()[0], Bicicleta)
    cliente = servicios.guardar_cliente("Ana", "ana@correo.cl")
    arriendo = servicios.registrar_arriendo(equipo.id, cliente.id, 2, HOY, MANANA)
    assert arriendo.garantia == 40000  # 20000 x 2


def test_validaciones_de_arriendo(db):
    categoria = servicios.guardar_categoria("Fútbol")
    equipo = servicios.crear_equipo("BALON", "Balón", categoria.id, 2500, 5)
    cliente = servicios.guardar_cliente("Ana", "ana@correo.cl")
    with pytest.raises(ErrorNegocio, match="mayor que 0"):
        servicios.registrar_arriendo(equipo.id, cliente.id, 0, HOY, MANANA)
    with pytest.raises(ErrorNegocio, match="anterior"):
        servicios.registrar_arriendo(equipo.id, cliente.id, 1, MANANA, HOY)
    with pytest.raises(ErrorNegocio, match="no existe"):
        servicios.registrar_arriendo(999, cliente.id, 1, HOY, MANANA)
    with pytest.raises(ErrorNegocio, match="no existe"):
        servicios.registrar_arriendo(equipo.id, 999, 1, HOY, MANANA)
    assert stock(equipo.id) == 5


def test_validaciones_de_equipos_y_stock(db):
    categoria = servicios.guardar_categoria("Fútbol")
    with pytest.raises(ErrorNegocio):
        servicios.crear_equipo("BALON", "Balón", categoria.id, 0, 5)
    with pytest.raises(ErrorNegocio):
        servicios.crear_equipo("BALON", "Balón", categoria.id, 100, -1)
    equipo = servicios.crear_equipo("BALON", "Balón", categoria.id, 100, 5)
    cliente = servicios.guardar_cliente("Ana", "ana@correo.cl")
    servicios.registrar_arriendo(equipo.id, cliente.id, 3, HOY, MANANA)
    with pytest.raises(ErrorNegocio, match="arrendadas"):
        servicios.modificar_equipo(equipo.id, "Balón", categoria.id, 100, 2)
    servicios.modificar_equipo(equipo.id, "Balón", categoria.id, 100, 8)
    assert stock(equipo.id) == 5  # 8 - 3 arrendadas


def test_no_eliminar_registros_con_arriendos_y_duplicados(db):
    categoria = servicios.guardar_categoria("Fútbol")
    equipo = servicios.crear_equipo("BALON", "Balón", categoria.id, 100, 5)
    cliente = servicios.guardar_cliente("Ana", "ana@correo.cl")
    servicios.registrar_arriendo(equipo.id, cliente.id, 1, HOY, MANANA)
    with pytest.raises(ErrorNegocio, match="No se puede eliminar"):
        servicios.eliminar_categoria(categoria.id)
    with pytest.raises(ErrorNegocio, match="No se puede eliminar"):
        servicios.eliminar_equipo(equipo.id)
    with pytest.raises(ErrorNegocio, match="No se puede eliminar"):
        servicios.eliminar_cliente(cliente.id)
    with pytest.raises(ErrorNegocio, match="Ya existe"):
        servicios.guardar_categoria("Fútbol")
    with pytest.raises(ErrorNegocio, match="Ya existe"):
        servicios.guardar_cliente("Otra", "ana@correo.cl")


def test_datos_de_ejemplo(db):
    from app.datos_ejemplo import cargar_datos_ejemplo

    assert cargar_datos_ejemplo() is True
    assert cargar_datos_ejemplo() is False  # la segunda vez no carga
    assert len(servicios.listar_arriendos("ACTIVO")) == 3
