# conexion a la bd (sqlite con sqlalchemy)
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

RUTA_DB = Path(__file__).parent.parent / "data" / "arriendos.db"


class Base(DeclarativeBase):
    # todos los modelos heredan de esta clase
    pass


# con esto se crean las sesiones, el engine se le pasa despues en iniciar_db()
# expire_on_commit=False es para poder seguir usando los objetos despues del commit
Session = sessionmaker(expire_on_commit=False)


def activar_claves_foraneas(conexion, _registro):
    # sqlite no revisa las foreign keys si no se activan, por eso se hace esto
    cursor = conexion.cursor()
    cursor.execute("PRAGMA foreign_keys = ON")
    cursor.close()


def iniciar_db(ruta=RUTA_DB):
    # crea la bd y las tablas (si ya existen no hace nada)
    from app import models  # noqa: F401  hay que importarlo para que se creen las tablas

    Path(ruta).parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(f"sqlite:///{ruta}")
    event.listen(engine, "connect", activar_claves_foraneas)
    Base.metadata.create_all(engine)
    Session.configure(bind=engine)
    return engine
