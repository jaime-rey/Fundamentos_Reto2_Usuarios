"""Utilidades comunes de los tests que usan la base de datos."""

import sqlite3
import unittest
from datetime import date

import bd
import repositorio
from constantes import LETRAS_DNI
from modelo import Cliente, Empleado
from puesto_empleado import PuestoEmpleado


def dni(numero: int) -> str:
    """Devuelve un DNI válido a partir de un número (p. ej. 1 -> 00000001R)."""
    return f"{numero:08d}{LETRAS_DNI[numero % 23]}"


def cliente(numero: int, **cambios) -> Cliente:
    """Crea un cliente válido con DNI y email únicos según ``numero``."""
    datos = {"dni": dni(numero), "nombre": "Ana", "primer_apellido": "García",
             "segundo_apellido": None, "edad": 30,
             "email": f"persona{numero}@example.com", "telefono": "600111222",
             "ciudad_cliente": "Sevilla", "fecha_alta_cliente": date(2025, 1, 1)}
    return Cliente(**{**datos, **cambios})


def empleado(numero: int, **cambios) -> Empleado:
    """Crea un empleado válido con DNI y email únicos según ``numero``."""
    datos = {"dni": dni(numero), "nombre": "Luis", "primer_apellido": "Gil",
             "segundo_apellido": None, "edad": 40,
             "email": f"persona{numero}@example.com", "telefono": "600111222",
             "salario_empleado": 1500.0,
             "puesto_empleado": PuestoEmpleado.TECNICO}
    return Empleado(**{**datos, **cambios})


class TestConBaseDatos(unittest.TestCase):
    """Base de los tests con BD: cada test empieza con una BD vacía en memoria."""

    conexion: sqlite3.Connection

    def setUp(self):
        self.conexion = bd.conectar(":memory:")
        bd.crear_tablas(self.conexion)

    def tearDown(self):
        self.conexion.close()

    def cliente_guardado(self, numero: int) -> Cliente:
        """Lee de la BD el cliente ``numero`` (el test falla si no existe)."""
        leido = repositorio.obtener_cliente(self.conexion, dni(numero))
        if leido is None:
            self.fail(f"No existe el cliente {dni(numero)}")
        return leido

    def empleado_guardado(self, numero: int) -> Empleado:
        """Lee de la BD el empleado ``numero`` (el test falla si no existe)."""
        leido = repositorio.obtener_empleado(self.conexion, dni(numero))
        if leido is None:
            self.fail(f"No existe el empleado {dni(numero)}")
        return leido

    def contar(self, tabla: str) -> int:
        """Número de filas de una tabla."""
        return self.conexion.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0]
