"""Operaciones CRUD de clientes y empleados sobre la base de datos.

Cada función recibe una conexión abierta (ver bd.conectar) y trabaja con
objetos del modelo: convierte los objetos en filas al guardar y las filas
en objetos al leer. Todas las consultas usan parámetros (?) para que los
datos nunca se mezclen con el texto del SQL.
"""

import sqlite3
from datetime import date

from modelo import Cliente, Empleado, Persona
from puesto_empleado import PuestoEmpleado

# Consultas base: devuelven las columnas en el orden del constructor de cada
# clase. Se completan con un WHERE distinto según la búsqueda.
SELECT_CLIENTE = (
    "SELECT p.dni, p.nombre, p.primer_apellido, p.segundo_apellido, p.edad,"
    " p.email, p.telefono, c.ciudad_cliente, c.fecha_alta_cliente"
    " FROM Persona p JOIN Cliente c ON c.dni = p.dni"
)
SELECT_EMPLEADO = (
    "SELECT p.dni, p.nombre, p.primer_apellido, p.segundo_apellido, p.edad,"
    " p.email, p.telefono, e.salario_empleado, e.puesto_empleado"
    " FROM Persona p JOIN Empleado e ON e.dni = p.dni"
)


def fila_a_cliente(fila: tuple) -> Cliente:
    """Convierte una fila de SELECT_CLIENTE en un objeto Cliente."""
    (dni, nombre, primer_apellido, segundo_apellido, edad, email, telefono,
     ciudad, fecha_texto) = fila
    return Cliente(dni, nombre, primer_apellido, segundo_apellido, edad, email,
                   telefono, ciudad, date.fromisoformat(fecha_texto))


def fila_a_empleado(fila: tuple) -> Empleado:
    """Convierte una fila de SELECT_EMPLEADO en un objeto Empleado."""
    (dni, nombre, primer_apellido, segundo_apellido, edad, email, telefono,
     salario, puesto) = fila
    return Empleado(dni, nombre, primer_apellido, segundo_apellido, edad, email,
                    telefono, salario, PuestoEmpleado(puesto))


def insertar_cliente(conexion: sqlite3.Connection, cliente: Cliente) -> None:
    """Guarda un cliente nuevo (sus datos de Persona y de Cliente).

    Las dos inserciones van en una transacción: o se guardan las dos o
    ninguna, para que nunca quede una persona a medias. Si la persona ya
    existe como empleado, se actualizan sus datos y se añade como cliente.

    Args:
        conexion: Conexión abierta con la base de datos.
        cliente: Cliente ya validado por el modelo.

    Raises:
        ValueError: Si ya es cliente o el email lo usa otra persona.
    """
    try:
        with conexion:  # transacción: commit si va bien, rollback si falla
            _guardar_persona(conexion, cliente)
            conexion.execute(
                "INSERT INTO Cliente (dni, ciudad_cliente, fecha_alta_cliente)"
                " VALUES (?, ?, ?)",
                (cliente.dni, cliente.ciudad_cliente,
                 cliente.fecha_alta_cliente.isoformat()),  # date -> 'AAAA-MM-DD'
            )
    except sqlite3.IntegrityError as error:
        raise ValueError(_traducir_error(error)) from error


def obtener_cliente(conexion: sqlite3.Connection, dni: str) -> Cliente | None:
    """Busca un cliente por su DNI.

    Args:
        conexion: Conexión abierta con la base de datos.
        dni: DNI del cliente.

    Returns:
        El cliente, o None si no existe ningún cliente con ese DNI.
    """
    fila = conexion.execute(
        f"{SELECT_CLIENTE} WHERE p.dni = ?", (dni.strip().upper(),)
    ).fetchone()
    return None if fila is None else fila_a_cliente(fila)


def actualizar_cliente(conexion: sqlite3.Connection, cliente: Cliente) -> bool:
    """Guarda los cambios de un cliente que ya existe.

    El DNI no se puede cambiar: es lo que identifica a quién se modifica.

    Args:
        conexion: Conexión abierta con la base de datos.
        cliente: Cliente con los datos nuevos, ya validado por el modelo.

    Returns:
        True si se ha modificado, False si no existe ese cliente.

    Raises:
        ValueError: Si el nuevo email ya lo usa otra persona.
    """
    try:
        with conexion:
            # Primero Cliente: si no hay fila, no es un cliente y no se
            # toca Persona (podría ser solo un empleado)
            cursor = conexion.execute(
                "UPDATE Cliente SET ciudad_cliente = ?, fecha_alta_cliente = ?"
                " WHERE dni = ?",
                (cliente.ciudad_cliente, cliente.fecha_alta_cliente.isoformat(),
                 cliente.dni),
            )
            if cursor.rowcount == 0:  # rowcount = filas afectadas
                return False
            conexion.execute(
                "UPDATE Persona SET nombre = ?, primer_apellido = ?,"
                " segundo_apellido = ?, edad = ?, email = ?, telefono = ?"
                " WHERE dni = ?",
                (cliente.nombre, cliente.primer_apellido,
                 cliente.segundo_apellido, cliente.edad, cliente.email,
                 cliente.telefono, cliente.dni),
            )
        return True
    except sqlite3.IntegrityError as error:
        raise ValueError(_traducir_error(error)) from error


def borrar_cliente(conexion: sqlite3.Connection, dni: str) -> bool:
    """Da de baja a un cliente.

    Si esa persona también es empleado, se conservan sus datos de Persona
    y de Empleado; si solo era cliente, se borra la persona entera.

    Args:
        conexion: Conexión abierta con la base de datos.
        dni: DNI del cliente.

    Returns:
        True si se ha borrado, False si no existe ese cliente.
    """
    dni = dni.strip().upper()
    with conexion:
        cursor = conexion.execute("DELETE FROM Cliente WHERE dni = ?", (dni,))
        if cursor.rowcount == 0:
            return False
        conexion.execute(
            "DELETE FROM Persona WHERE dni = ?"
            " AND NOT EXISTS (SELECT 1 FROM Empleado WHERE dni = ?)",
            (dni, dni),
        )
    return True


def insertar_empleado(conexion: sqlite3.Connection, empleado: Empleado) -> None:
    """Guarda un empleado nuevo (sus datos de Persona y de Empleado).

    Si la persona ya existe como cliente, se actualizan sus datos y se
    añade como empleado.

    Args:
        conexion: Conexión abierta con la base de datos.
        empleado: Empleado ya validado por el modelo.

    Raises:
        ValueError: Si ya es empleado o el email lo usa otra persona.
    """
    try:
        with conexion:
            _guardar_persona(conexion, empleado)
            conexion.execute(
                "INSERT INTO Empleado (dni, salario_empleado, puesto_empleado)"
                " VALUES (?, ?, ?)",
                (empleado.dni, empleado.salario_empleado,
                 empleado.puesto_empleado.value),
            )
    except sqlite3.IntegrityError as error:
        raise ValueError(_traducir_error(error)) from error


def obtener_empleado(conexion: sqlite3.Connection, dni: str) -> Empleado | None:
    """Busca un empleado por su DNI.

    Args:
        conexion: Conexión abierta con la base de datos.
        dni: DNI del empleado.

    Returns:
        El empleado, o None si no existe.
    """
    fila = conexion.execute(
        f"{SELECT_EMPLEADO} WHERE p.dni = ?", (dni.strip().upper(),)
    ).fetchone()
    return None if fila is None else fila_a_empleado(fila)


def actualizar_empleado(conexion: sqlite3.Connection, empleado: Empleado) -> bool:
    """Guarda los cambios de un empleado que ya existe.

    El DNI no se puede cambiar: es lo que identifica a quién se modifica.

    Args:
        conexion: Conexión abierta con la base de datos.
        empleado: Empleado con los datos nuevos, ya validado por el modelo.

    Returns:
        True si se ha modificado, False si no existe ese empleado.

    Raises:
        ValueError: Si el nuevo email ya lo usa otra persona.
    """
    try:
        with conexion:
            # Primero Empleado: si no hay fila, no es un empleado y no se
            # toca Persona (podría ser solo un cliente)
            cursor = conexion.execute(
                "UPDATE Empleado SET salario_empleado = ?, puesto_empleado = ?"
                " WHERE dni = ?",
                (empleado.salario_empleado, empleado.puesto_empleado.value,
                 empleado.dni),
            )
            if cursor.rowcount == 0:  # rowcount = filas afectadas
                return False
            conexion.execute(
                "UPDATE Persona SET nombre = ?, primer_apellido = ?,"
                " segundo_apellido = ?, edad = ?, email = ?, telefono = ?"
                " WHERE dni = ?",
                (empleado.nombre, empleado.primer_apellido,
                 empleado.segundo_apellido, empleado.edad, empleado.email,
                 empleado.telefono, empleado.dni),
            )
        return True
    except sqlite3.IntegrityError as error:
        raise ValueError(_traducir_error(error)) from error


def borrar_empleado(conexion: sqlite3.Connection, dni: str) -> bool:
    """Da de baja a un empleado.

    Si esa persona también es cliente, se conservan sus datos de Persona
    y de Cliente; si solo era empleado, se borra la persona entera.

    Args:
        conexion: Conexión abierta con la base de datos.
        dni: DNI del empleado.

    Returns:
        True si se ha borrado, False si no existe ese empleado.
    """
    dni = dni.strip().upper()
    with conexion:
        cursor = conexion.execute("DELETE FROM Empleado WHERE dni = ?", (dni,))
        if cursor.rowcount == 0:
            return False
        conexion.execute(
            "DELETE FROM Persona WHERE dni = ?"
            " AND NOT EXISTS (SELECT 1 FROM Cliente WHERE dni = ?)",
            (dni, dni),
        )
    return True


def _guardar_persona(conexion: sqlite3.Connection, persona: Persona) -> None:
    """Inserta los datos de Persona o, si ese DNI ya existe, los actualiza.

    Así una persona que ya es cliente puede darse de alta como empleado (y
    al revés) sin repetir sus datos comunes.
    """
    conexion.execute(
        "INSERT INTO Persona (dni, nombre, primer_apellido, segundo_apellido,"
        " edad, email, telefono) VALUES (?, ?, ?, ?, ?, ?, ?)"
        " ON CONFLICT (dni) DO UPDATE SET nombre = excluded.nombre,"
        " primer_apellido = excluded.primer_apellido,"
        " segundo_apellido = excluded.segundo_apellido, edad = excluded.edad,"
        " email = excluded.email, telefono = excluded.telefono",
        (persona.dni, persona.nombre, persona.primer_apellido,
         persona.segundo_apellido, persona.edad, persona.email,
         persona.telefono),
    )


def _traducir_error(error: sqlite3.IntegrityError) -> str:
    """Convierte un error de SQLite en un mensaje comprensible."""
    texto = str(error)
    if "Cliente.dni" in texto:
        return "Ya existe un cliente con ese DNI."
    if "Empleado.dni" in texto:
        return "Ya existe un empleado con ese DNI."
    if "Persona.email" in texto:
        return "Ya existe una persona con ese email."
    return f"Los datos no cumplen las reglas de la base de datos ({texto})."
