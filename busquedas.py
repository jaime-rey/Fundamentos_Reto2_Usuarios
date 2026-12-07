"""Listados y búsquedas filtradas de clientes y empleados.

Cada función ejecuta un SELECT (los listados sin filtro, las búsquedas con
un WHERE distinto) y devuelve una lista de objetos del modelo, vacía si no
hay resultados. Se ordena por apellidos y nombre, salvo la búsqueda por
salario, que ordena de menor a mayor salario.
"""

import sqlite3

from modelo import Cliente, Empleado, Persona
from puesto_empleado import PuestoEmpleado
from repositorio import (SELECT_CLIENTE, SELECT_EMPLEADO, fila_a_cliente,
                         fila_a_empleado)

ORDEN = " ORDER BY p.primer_apellido, p.segundo_apellido, p.nombre"


def listar_clientes(conexion: sqlite3.Connection) -> list[Cliente]:
    """Devuelve todos los clientes.

    Args:
        conexion: Conexión abierta con la base de datos.

    Returns:
        Lista con todos los clientes.
    """
    filas = conexion.execute(SELECT_CLIENTE + ORDEN).fetchall()
    return [fila_a_cliente(fila) for fila in filas]


def listar_empleados(conexion: sqlite3.Connection) -> list[Empleado]:
    """Devuelve todos los empleados.

    Args:
        conexion: Conexión abierta con la base de datos.

    Returns:
        Lista con todos los empleados.
    """
    filas = conexion.execute(SELECT_EMPLEADO + ORDEN).fetchall()
    return [fila_a_empleado(fila) for fila in filas]


def buscar_clientes_por_ciudad(conexion: sqlite3.Connection,
                               ciudad: str) -> list[Cliente]:
    """Devuelve los clientes de una ciudad (sin distinguir mayúsculas).

    Args:
        conexion: Conexión abierta con la base de datos.
        ciudad: Ciudad que se busca.

    Returns:
        Lista de clientes de esa ciudad.
    """
    filas = conexion.execute(
        f"{SELECT_CLIENTE} WHERE c.ciudad_cliente = ? COLLATE NOCASE{ORDEN}",
        (ciudad.strip(),),
    ).fetchall()
    return [fila_a_cliente(fila) for fila in filas]


def buscar_empleados_por_puesto(conexion: sqlite3.Connection,
                                puesto: PuestoEmpleado) -> list[Empleado]:
    """Devuelve los empleados que ocupan un puesto.

    Args:
        conexion: Conexión abierta con la base de datos.
        puesto: Puesto que se busca.

    Returns:
        Lista de empleados con ese puesto.
    """
    filas = conexion.execute(
        f"{SELECT_EMPLEADO} WHERE e.puesto_empleado = ?{ORDEN}",
        (puesto.value,),
    ).fetchall()
    return [fila_a_empleado(fila) for fila in filas]


def buscar_empleados_por_salario(conexion: sqlite3.Connection, minimo: float,
                                 maximo: float) -> list[Empleado]:
    """Devuelve los empleados con un salario entre dos valores (incluidos).

    Args:
        conexion: Conexión abierta con la base de datos.
        minimo: Salario mínimo del rango, en euros.
        maximo: Salario máximo del rango, en euros.

    Returns:
        Lista de empleados ordenada de menor a mayor salario.

    Raises:
        ValueError: Si el mínimo es mayor que el máximo.
    """
    if minimo > maximo:
        raise ValueError("El salario mínimo no puede ser mayor que el máximo.")
    filas = conexion.execute(
        f"{SELECT_EMPLEADO} WHERE e.salario_empleado BETWEEN ? AND ?"
        " ORDER BY e.salario_empleado, p.primer_apellido, p.nombre",
        (minimo, maximo),
    ).fetchall()
    return [fila_a_empleado(fila) for fila in filas]


def buscar_personas_por_nombre(conexion: sqlite3.Connection,
                               texto: str) -> list[Persona]:
    """Busca clientes y empleados cuyo nombre o apellidos contengan un texto.

    Si alguien es cliente y empleado a la vez, aparece una vez como cada uno.

    Args:
        conexion: Conexión abierta con la base de datos.
        texto: Parte del nombre o de un apellido (p. ej. "gil").

    Returns:
        Lista con los clientes y empleados encontrados.
    """
    # % = "cualquier cosa" en LIKE: "%gil%" encuentra Gil, Gilabert, Argil...
    patron = f"%{texto.strip()}%"
    filtro = (" WHERE (p.nombre LIKE ? OR p.primer_apellido LIKE ?"
              " OR p.segundo_apellido LIKE ?)")
    parametros = (patron, patron, patron)

    clientes = conexion.execute(
        SELECT_CLIENTE + filtro + ORDEN, parametros).fetchall()
    empleados = conexion.execute(
        SELECT_EMPLEADO + filtro + ORDEN, parametros).fetchall()

    personas: list[Persona] = [fila_a_cliente(fila) for fila in clientes]
    personas += [fila_a_empleado(fila) for fila in empleados]
    return personas
