# Decisiones técnicas (guía para explicar el proyecto)

## 1. Cómo está organizado

```
Interfaz (app/ui)  →  servicios.py  →  models.py  →  SQLite (data/arriendos.db)
```

- **ui/**: muestra formularios y tablas. Cuando el usuario aprieta un botón, lee los datos y
  llama a una función de `servicios.py`.
- **servicios.py**: valida las reglas de negocio y guarda en la BD.
- **models.py**: define las tablas como clases de Python (ORM).

Separar así permite probar las reglas con `pytest` sin abrir la ventana.

## 2. SQLAlchemy ORM (`database.py`, `models.py`)

- **ORM** = cada tabla es una clase y cada fila un objeto. En vez de escribir SQL se escribe
  `sesion.get(Equipo, 3)` o `select(Equipo).where(...)`.
- `Base` es la clase de la que heredan todos los modelos; `Base.metadata.create_all(engine)`
  crea las tablas que no existen (no borra datos).
- `Session` es la fábrica de sesiones. Una sesión es una "conversación" con la BD: se hacen
  cambios y `sesion.commit()` los guarda todos juntos.
- **Relaciones:** `relationship(back_populates=...)` en ambos lados. Ejemplo:
  `categoria.equipos` (lista) y `equipo.categoria` (objeto).
- `lazy="joined"`: al cargar un equipo, también se carga su categoría en la misma consulta.
  Así se puede usar `equipo.categoria.nombre` después de cerrar la sesión.
- **Restricciones en la BD:** `CheckConstraint("stock_disponible <= stock_total")`,
  `unique=True`, `nullable=False`. Aunque el código Python fallara, la BD no acepta datos malos.
- **Claves foráneas:** SQLite las trae apagadas; `activar_claves_foraneas()` ejecuta
  `PRAGMA foreign_keys = ON` en cada conexión.

## 3. Transacciones (`servicios.py`)

```python
with Session() as sesion:
    ...cambios...
    sesion.commit()
```

- Si todo sale bien, `commit()` guarda todos los cambios juntos.
- Si se lanza un error antes del `commit()`, la sesión se cierra y los cambios se descartan.
- En `registrar_arriendo` el stock se descuenta y el arriendo se crea **antes del mismo
  `commit()`**: se guardan los dos o ninguno. Por eso en el paso 3 de la demostración el stock
  sigue en 3.

## 4. Reglas de negocio

| Pregunta | Respuesta |
|---|---|
| ¿Dónde se controla el stock? | En `registrar_arriendo` (`cantidad > stock_disponible` → error) y con `CheckConstraint` en la BD. |
| ¿Cómo se impide devolver dos veces? | `devolver_arriendo` revisa `if arriendo.estado == DEVUELTO` → error, antes de tocar el stock. |
| ¿Cómo se devuelve el stock exacto? | `arriendo.equipo.stock_disponible += arriendo.cantidad`. |
| ¿Qué pasa si cambio el stock total de un equipo con unidades arrendadas? | Se calcula `arrendadas = total - disponible`; el nuevo total no puede ser menor y el disponible queda `nuevo_total - arrendadas`. |
| ¿Por qué no se puede eliminar un cliente con arriendos? | Para no perder el historial. Se avisa al usuario cuántos arriendos tiene. |
| ¿Cómo se muestran los errores? | Los servicios lanzan `ErrorNegocio("mensaje")`; la interfaz hace `except ErrorNegocio` y muestra `messagebox.showerror`. |

## 5. Factory Method (`factory.py`)

**Qué es:** un patrón de diseño donde una clase "creadora" tiene un método (`crear_equipo`)
que crea objetos, y cada subclase creadora decide **qué clase concreta** crear.

- `CreadorEquipo` es abstracta (`ABC`) y declara `crear_equipo()` con `@abstractmethod`.
- `construir()` usa `crear_equipo()` y completa los datos comunes (nombre, precio, stock).
- `CreadorBicicleta.crear_equipo()` devuelve `Bicicleta()`, etc.
- El diccionario `CREADORES` asocia cada texto ("BICICLETA") con su creador.

**Para qué sirve aquí:** cada tipo de equipo tiene una garantía distinta. El servicio no usa
`if tipo == "BICICLETA"`: pide el objeto a la fábrica y después llama a
`equipo.calcular_garantia(cantidad)`, que cada clase resuelve con su propio valor
(polimorfismo). Para agregar un tipo nuevo no hay que cambiar los servicios ni la interfaz.

**Cómo se integra con la BD:** `Balon`, `Bicicleta` y `Acuatico` heredan de `Equipo` usando
*herencia de tabla única*:

```python
__mapper_args__ = {"polymorphic_on": "tipo", "polymorphic_identity": "GENERAL"}  # en Equipo
__mapper_args__ = {"polymorphic_identity": "BICICLETA"}                          # en Bicicleta
```

Todos se guardan en la tabla `equipos`, y la columna `tipo` dice qué clase es. Al leer la BD,
SQLAlchemy crea un objeto `Bicicleta` si `tipo = "BICICLETA"`.

**Diferencia entre categoría y tipo:** la categoría la crea el usuario (es un dato). El tipo
define comportamiento en el código (cómo se calcula la garantía), por eso es una clase.

## 6. Tkinter (`ui/`)

- `tk.Tk`: la ventana principal. `ttk.Notebook`: las pestañas.
- Cada pestaña es una clase que hereda de `ttk.Frame` y tiene un método `actualizar()`.
- `ttk.LabelFrame` agrupa el formulario; `ttk.Entry` + `tk.StringVar` para los campos.
- `ttk.Combobox(state="readonly")`: el usuario solo puede elegir clientes/equipos que existen.
  El texto tiene la forma `"3 - Camila"` y el id se obtiene con `split(" - ")[0]`.
- `ttk.Treeview(show="headings")`: la tabla. El `iid` de cada fila es el id del registro, así
  al seleccionar una fila se sabe qué registro es.
- `<<TreeviewSelect>>`: evento al seleccionar una fila (llena el formulario).
- `messagebox`: mensajes de error, confirmación e información.
- `pack()` organiza los widgets uno debajo o al lado del otro.

## 7. Matplotlib (`graficos.py`, `ui/pestana_graficos.py`)

- Se usa `Figure` (no `pyplot`) porque el gráfico va dentro de la ventana de Tkinter.
- `FigureCanvasTkAgg(figura, master=self)` convierte la figura en un widget de Tkinter.
- `NavigationToolbar2Tk` agrega la barra con zoom y botón para guardar.
- `figura.subplots(1, 2)` crea dos áreas de dibujo; `ax.barh()` dibuja barras horizontales y
  `ax.bar_label()` escribe el número de cada barra.
- Los datos vienen de consultas con `func.count(Arriendo.id)` y `group_by`, o sea, se cuentan
  **operaciones** de arriendo, no unidades.
