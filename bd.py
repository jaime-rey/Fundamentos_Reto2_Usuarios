"""Conexión con la base de datos SQLite y creación de las tablas."""

import sqlite3
from pathlib import Path

from constantes import RUTA_BD, RUTA_ESQUEMA, SALARIO_MINIMO
from puesto_empleado import PuestoEmpleado


def conectar(ruta: Path | str = RUTA_BD) -> sqlite3.Connection:
    """Abre la base de datos y activa las claves foráneas.

    Si el fichero de la base de datos no existe, SQLite lo crea vacío.

    Args:
        ruta: Fichero de la base de datos. Por defecto, usuarios.db; los
            tests usan ":memory:" (una base de datos temporal en memoria).

    Returns:
        La conexión abierta.
    """
    conexion_sqlite = sqlite3.connect(ruta)
    # En SQLite las claves foráneas vienen desactivadas: hay que activarlas
    # en cada conexión, o el ON DELETE CASCADE y las FOREIGN KEY no actúan.
    conexion_sqlite.execute("PRAGMA foreign_keys = ON")
    return conexion_sqlite


def crear_tablas(conexion_sqlite: sqlite3.Connection) -> None:
    """Crea las tablas si no existen, a partir de esquema.sql.

    Antes de ejecutar el script se sustituyen las marcas {SALARIO_MINIMO}
    y {PUESTOS} por los valores del código, para que esos datos solo
    estén escritos en un sitio.

    Args:
        conexion_sqlite: Conexión abierta con la base de datos.
    """
    sql = RUTA_ESQUEMA.read_text(encoding="utf-8")

    # 'Gerente', 'Administrativo', 'Técnico', 'Operario'
    puestos = ", ".join(f"'{puesto.value}'" for puesto in PuestoEmpleado)

    sql = sql.replace("{SALARIO_MINIMO}", str(SALARIO_MINIMO))
    sql = sql.replace("{PUESTOS}", puestos)

    conexion_sqlite.executescript(sql)


def _probar() -> None:
    """Prueba rápida: crea usuarios.db y muestra sus tablas."""
    conexion_sqlite = conectar()
    crear_tablas(conexion_sqlite)
    tablas = conexion_sqlite.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table'"
    ).fetchall()
    print("Tablas creadas:", ", ".join(nombre for (nombre,) in tablas))
    conexion_sqlite.close()


if __name__ == "__main__":
    _probar()
