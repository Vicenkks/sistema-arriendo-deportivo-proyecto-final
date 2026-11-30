# Sistema de Gestión de Arriendo de Equipamiento Deportivo

Proyecto Final – Evaluación 3 · Programación II · Universidad Católica de Temuco

**Autor:** Vicente Huilcaman

Es una aplicacion de escritorio para manejar el arriendo de equipos deportivos. Se pueden
agregar categorias, equipos y clientes, hacer arriendos y devoluciones, y el programa va
controlando cuanto stock queda.

**Tecnologías:** Python 3 · SQLAlchemy ORM · SQLite · Tkinter · Matplotlib · Factory Method

![Arriendos](docs/capturas/01_arriendos.png)

## 1. Instalación y ejecución

Se necesita Python 3.10 o mas nuevo. En Windows y Mac tkinter ya viene con Python, en Linux
hay que instalarlo con `sudo apt install python3-tk`.

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows
source .venv/bin/activate         # Linux / macOS

pip install -r requirements.txt

python main.py --ejemplo          # primera vez: carga datos de ejemplo
python main.py                    # siguientes veces
```

Si se usa `uv` tambien se puede: `uv sync` y despues `uv run main.py --ejemplo`.

**Base de datos:** no hay que crearla, el programa la crea solo en `data/arriendos.db` la
primera vez que se abre. Con `--ejemplo` se llenan datos de prueba (4 categorias, 7 equipos,
4 clientes y 12 arriendos), pero solo si la bd esta vacia. Los datos quedan guardados aunque
se cierre el programa.

## 2. Estructura

```
main.py                    Punto de entrada
app/
  database.py              Conexión SQLite, Base y Session
  models.py                Modelos ORM: Categoria, Equipo (+ subclases), Cliente, Arriendo
  factory.py               Factory Method
  servicios.py             Reglas de negocio: CRUD, arriendos, devoluciones, consultas
  graficos.py              Gráficos Matplotlib
  datos_ejemplo.py         Datos de ejemplo
  ui/
    ventana.py             Ventana principal con pestañas
    tabla.py               Funciones para usar ttk.Treeview
    pestana_arriendos.py   Registrar arriendos, devoluciones, activos e historial
    pestana_equipos.py     CRUD de equipos y filtro de disponibles
    pestana_categorias.py  CRUD de categorías
    pestana_clientes.py    CRUD de clientes
    pestana_graficos.py    Gráficos dentro de la ventana
tests/test_proyecto.py     Pruebas automáticas
docs/                      Capturas y decisiones técnicas
```

Lo separé asi para que la interfaz (`ui/`) no tenga que ver directamente con la bd. Cuando
se aprieta un boton, la interfaz llama a una funcion de `servicios.py` y esa funcion es la que
valida todo y guarda usando los modelos.

## 3. Modelo de datos

```mermaid
erDiagram
    CATEGORIA ||--o{ EQUIPO : tiene
    EQUIPO ||--o{ ARRIENDO : tiene
    CLIENTE ||--o{ ARRIENDO : tiene
    CATEGORIA { int id PK
                string nombre "único"
                string descripcion }
    EQUIPO { int id PK
             string nombre
             int categoria_id FK
             float precio_diario "> 0"
             int stock_total ">= 0"
             int stock_disponible ">= 0 y <= total"
             string tipo "GENERAL, BALON, BICICLETA, ACUATICO" }
    CLIENTE { int id PK
              string nombre
              string correo "único"
              string telefono }
    ARRIENDO { int id PK
               int equipo_id FK
               int cliente_id FK
               date fecha_inicio
               date fecha_fin_prevista ">= fecha_inicio"
               int cantidad "> 0"
               string estado "ACTIVO o DEVUELTO"
               float garantia "adicional"
               date fecha_devolucion "adicional" }
```

- Las relaciones estan hechas con `relationship(back_populates=...)` en los dos lados.
- Algunas reglas tambien las puse en la bd con `CheckConstraint`, `unique=True` y foreign
  keys (en SQLite hay que activarlas con `PRAGMA foreign_keys = ON`), asi aunque falle el
  codigo la bd no deja guardar datos malos.
- Agregué algunos atributos que no pedian: `tipo` en Equipo (para el Factory Method) y
  `garantia` y `fecha_devolucion` en Arriendo.

## 4. Funcionalidades

| Requerimiento | Dónde está |
|---|---|
| CRUD de categorías, equipos y clientes | Pestañas Categorías, Equipos y Clientes (botones Agregar, Modificar, Eliminar y Limpiar) |
| Registrar arriendo | Pestaña Arriendos → *Registrar arriendo* |
| Registrar devolución | Pestaña Arriendos → elegir la fila → *Registrar devolución* |
| Equipos disponibles | Pestaña Equipos → *Mostrar solo equipos disponibles* |
| Arriendos activos e historial | Pestaña Arriendos → *Mostrar: Arriendos activos / Devueltos / Historial completo* |
| Gráficos | Pestaña Gráficos |

Cada vez que se hace algo se recargan todas las pestañas con `actualizar_todo()`, para que el
stock, el historial y los graficos esten siempre actualizados.

## 5. Reglas de negocio

Las reglas estan todas en `app/servicios.py`. Si alguna no se cumple se lanza un
`ErrorNegocio` con el mensaje y la interfaz lo muestra con `messagebox.showerror`.

| Regla | Cómo lo hice |
|---|---|
| Stock no negativo y disponible no mayor al total | Se valida en `crear_equipo` y `modificar_equipo`, y tambien hay `CheckConstraint` en la bd. Si se cambia el stock total se respetan las unidades que estan arrendadas. |
| Cantidad positiva y que no pase el stock disponible | En `registrar_arriendo` |
| Descontar el stock en la misma transacción | En `registrar_arriendo` se descuenta el stock y se crea el arriendo con un solo `commit()`, si algo falla no se guarda nada |
| Equipo o cliente que no existe | `obtener()` tira error si no encuentra el id |
| Fecha de término no antes que la de inicio | En `registrar_arriendo` y con `CheckConstraint` |
| Devolver solo arriendos activos y no dos veces | `devolver_arriendo` revisa el estado y devuelve justo `arriendo.cantidad` unidades |
| No eliminar registros relacionados | No se puede borrar una categoría con equipos ni un equipo o cliente con arriendos, y se le avisa al usuario cuantos tiene |
| Datos persistentes | Se guarda todo en `data/arriendos.db` |

## 6. Factory Method

Use el Factory Method para los tipos de equipo. Cada tipo cobra una **garantía**
diferente por unidad:

| Tipo | Clase | Garantía por unidad |
|---|---|---|
| GENERAL | `Equipo` | $0 |
| BALON | `Balon` | $2.000 |
| BICICLETA | `Bicicleta` | $20.000 |
| ACUATICO | `Acuatico` | $30.000 |

```mermaid
classDiagram
    class CreadorEquipo {
        <<abstract>>
        +crear_equipo()* Equipo
        +construir(nombre, categoria_id, precio, stock) Equipo
    }
    CreadorEquipo <|-- CreadorGeneral
    CreadorEquipo <|-- CreadorBalon
    CreadorEquipo <|-- CreadorBicicleta
    CreadorEquipo <|-- CreadorAcuatico
    Equipo <|-- Balon
    Equipo <|-- Bicicleta
    Equipo <|-- Acuatico
    CreadorBicicleta ..> Bicicleta : crea
```

- El factory method es `crear_equipo()`. Cada creador hijo decide que clase se crea.
- En `servicios.crear_equipo()` solo se llama a `crear_equipo_por_tipo(tipo, ...)`, asi no
  hay que poner un if por cada tipo.
- **Como se conecta con la bd:** `Balon`, `Bicicleta` y `Acuatico` heredan de `Equipo`
  (herencia de tabla unica). Todos se guardan en la tabla `equipos` y la columna `tipo` dice
  cual es. Cuando se lee un equipo, SQLAlchemy devuelve la subclase que corresponde y al
  arrendar se usa `equipo.calcular_garantia(cantidad)` para sacar la garantia segun el tipo.
- Para agregar un tipo nuevo solo hay que hacer una subclase en `models.py` y un creador en
  `factory.py`.

## 7. Gráficos

En la pestaña **Gráficos** salen dos: *arriendos por categoría* y *equipos más arrendados
(top 5)*. Cuentan la cantidad de arriendos (`COUNT(arriendos.id)`), no las unidades. Se
hacen con una `Figure` de Matplotlib y se meten en la ventana de Tkinter con
`FigureCanvasTkAgg`. Tambien tiene la barra `NavigationToolbar2Tk` para hacer zoom y guardar
la imagen.

![Gráficos](docs/capturas/05_graficos.png)

## 8. Pruebas

```bash
python -m pytest
```

En `tests/test_proyecto.py` hay 6 pruebas: los 6 pasos de la sección 6 del enunciado, el
Factory Method, las validaciones de arriendos y de stock, que no se puedan borrar registros
relacionados y los datos de ejemplo.

Tambien hice las pruebas de la sección 6 en la interfaz:

| Paso | Acción | Esperado | Obtenido |
|---|---|---|---|
| 1 | Crear categoría y equipo con stock total 5 | Disponible 5 | ✅ 5 |
| 2 | Crear cliente y arrendar 2 unidades | Disponible 3; ACTIVO | ✅ 3, ACTIVO |
| 3 | Arrendar 4 unidades más | Rechazado; sigue en 3 | ✅ "Stock insuficiente: pidió 4 y solo hay 3 disponible(s)" |
| 4 | Devolver el arriendo | Disponible 5; DEVUELTO | ✅ 5, DEVUELTO |
| 5 | Devolver el mismo arriendo | Rechazado; sigue en 5 | ✅ "El arriendo N° 1 ya fue devuelto." |
| 6 | Cerrar, volver a abrir y ver gráficos | Datos y gráficos desde la bd | ✅ Los datos siguen |

## 9. Capturas

| Equipos | Categorías | Clientes |
|---|---|---|
| ![](docs/capturas/02_equipos.png) | ![](docs/capturas/03_categorias.png) | ![](docs/capturas/04_clientes.png) |

## 10. Fuentes consultadas

**Tkinter**
- Documentación de Python, *tkinter*: https://docs.python.org/3/library/tkinter.html
- Documentación de Python, *tkinter.ttk* (Notebook, Treeview, Combobox): https://docs.python.org/3/library/tkinter.ttk.html
- TkDocs Tutorial: https://tkdocs.com/tutorial/

**Matplotlib**
- *Embedding in Tk*: https://matplotlib.org/stable/gallery/user_interfaces/embedding_in_tk_sgskip.html
- *Axes.barh*: https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.barh.html
- *Axes.bar_label*: https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.bar_label.html

**Factory Method**
- Refactoring.Guru, *Factory Method*: https://refactoring.guru/es/design-patterns/factory-method
- Gamma, Helm, Johnson y Vlissides (1994). *Design Patterns*. Addison-Wesley.

**SQLAlchemy**
- *ORM Quick Start*: https://docs.sqlalchemy.org/en/20/orm/quickstart.html
- *Single Table Inheritance*: https://docs.sqlalchemy.org/en/20/orm/inheritance.html
- *SQLite foreign keys*: https://docs.sqlalchemy.org/en/20/dialects/sqlite.html#foreign-key-support
# sistema-arriendo-deportivo-proyecto-final
