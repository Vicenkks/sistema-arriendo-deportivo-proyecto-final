# datos de prueba para no tener que ingresar todo a mano
from datetime import date, timedelta

from app import servicios


def cargar_datos_ejemplo():
    if servicios.listar_categorias():
        return False  # ya hay datos

    futbol = servicios.guardar_categoria("Fútbol", "Balones y arcos").id
    ciclismo = servicios.guardar_categoria("Ciclismo", "Bicicletas").id
    agua = servicios.guardar_categoria("Deportes acuáticos", "Kayaks y tablas").id
    montana = servicios.guardar_categoria("Montaña", "Carpas y bastones").id

    # tipo, nombre, categoria, precio, stock
    equipos = [
        ("BALON", "Balón de fútbol N°5", futbol, 2500, 10),
        ("GENERAL", "Arco portátil", futbol, 9000, 2),
        ("BICICLETA", "Bicicleta MTB", ciclismo, 15000, 6),
        ("BICICLETA", "Bicicleta de paseo", ciclismo, 9000, 4),
        ("ACUATICO", "Kayak doble", agua, 25000, 3),
        ("ACUATICO", "Tabla de surf", agua, 14000, 5),
        ("GENERAL", "Carpa 4 personas", montana, 12000, 4),
    ]
    ids_equipos = [servicios.crear_equipo(*datos).id for datos in equipos]

    clientes = [
        ("Camila Rojas", "camila@correo.cl", "+56 9 8123 4567"),
        ("Matías Fuentes", "matias@correo.cl", "+56 9 7234 5678"),
        ("Valentina Soto", "valentina@correo.cl", "+56 9 6345 6789"),
        ("Benjamín Muñoz", "benjamin@correo.cl", "+56 9 5456 7890"),
    ]
    ids_clientes = [servicios.guardar_cliente(*datos).id for datos in clientes]

    # equipo, cliente, cantidad, dias atras, si se devolvio
    arriendos = [
        (2, 0, 2, 30, True), (2, 1, 1, 25, True), (0, 2, 3, 20, True),
        (4, 3, 1, 18, True), (2, 3, 1, 15, True), (5, 0, 2, 12, True),
        (0, 1, 2, 10, True), (3, 2, 1, 8, True), (6, 0, 1, 6, True),
        (2, 2, 2, 3, False), (0, 3, 1, 2, False), (5, 1, 1, 1, False),
    ]
    hoy = date.today()
    for i_equipo, i_cliente, cantidad, dias, devuelto in arriendos:
        inicio = hoy - timedelta(days=dias)
        arriendo = servicios.registrar_arriendo(
            ids_equipos[i_equipo], ids_clientes[i_cliente], cantidad,
            inicio, inicio + timedelta(days=3),
        )
        if devuelto:
            servicios.devolver_arriendo(arriendo.id)
    return True
