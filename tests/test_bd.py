"""Tests del esquema: tablas y restricciones de la base de datos."""

import sqlite3

import bd
from constantes import SALARIO_MINIMO
from tests.base_datos import TestConBaseDatos, dni


class TestEsquema(TestConBaseDatos):
    """La BD rechaza datos no válidos aunque no pasen por el modelo."""

    def insertar_persona(self, numero: int = 1) -> None:
        self.conexion.execute(
            "INSERT INTO Persona VALUES (?, 'Ana', 'García', NULL, 30, ?,"
            " '600111222')", (dni(numero), f"p{numero}@example.com"))

    def test_crea_las_tres_tablas(self):
        tablas = {nombre for (nombre,) in self.conexion.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'")}
        self.assertEqual(tablas, {"Persona", "Cliente", "Empleado"})

    def test_se_puede_ejecutar_dos_veces(self):
        bd.crear_tablas(self.conexion)  # no debe dar error

    def test_claves_foraneas_activadas(self):
        self.assertEqual(
            self.conexion.execute("PRAGMA foreign_keys").fetchone()[0], 1)

    def test_cliente_sin_persona(self):
        parametros = (dni(9),)
        with self.assertRaises(sqlite3.IntegrityError):
            self.conexion.execute(
                "INSERT INTO Cliente VALUES (?, 'Sevilla', '2025-01-01')", parametros)

    def test_salario_minimo_de_constantes(self):
        self.insertar_persona()
        sql = "INSERT INTO Empleado VALUES (?, ?, 'Gerente')"
        por_debajo = (dni(1), SALARIO_MINIMO - 0.01)
        with self.assertRaises(sqlite3.IntegrityError):
            self.conexion.execute(sql, por_debajo)
        self.conexion.execute(sql, (dni(1), SALARIO_MINIMO))

    def test_salario_texto(self):
        self.insertar_persona()
        parametros = (dni(1),)
        with self.assertRaises(sqlite3.IntegrityError):
            self.conexion.execute(
                "INSERT INTO Empleado VALUES (?, 'mucho', 'Gerente')", parametros)

    def test_puesto_fuera_del_enum(self):
        self.insertar_persona()
        parametros = (dni(1),)
        with self.assertRaises(sqlite3.IntegrityError):
            self.conexion.execute(
                "INSERT INTO Empleado VALUES (?, 1500, 'Astronauta')", parametros)

    def test_borrado_en_cascada(self):
        self.insertar_persona()
        self.conexion.execute(
            "INSERT INTO Cliente VALUES (?, 'Sevilla', '2025-01-01')", (dni(1),))
        self.conexion.execute("DELETE FROM Persona WHERE dni = ?", (dni(1),))
        self.assertEqual(self.contar("Cliente"), 0)
