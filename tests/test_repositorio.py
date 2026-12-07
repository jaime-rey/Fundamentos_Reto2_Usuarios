"""Tests de las operaciones CRUD de repositorio.py."""

from datetime import date

import repositorio
from puesto_empleado import PuestoEmpleado
from tests.base_datos import TestConBaseDatos, cliente, dni, empleado


class TestClientes(TestConBaseDatos):
    """Alta, consulta, modificación y baja de clientes."""

    def test_insertar_y_obtener(self):
        original = cliente(1, segundo_apellido=None)
        repositorio.insertar_cliente(self.conexion, original)
        leido = repositorio.obtener_cliente(self.conexion, dni(1).lower())
        self.assertIsNotNone(leido)
        self.assertEqual(leido.nombre, original.nombre)
        self.assertEqual(leido.fecha_alta_cliente, date(2025, 1, 1))
        self.assertIsNone(leido.segundo_apellido)

    def test_obtener_inexistente(self):
        self.assertIsNone(repositorio.obtener_cliente(self.conexion, dni(9)))

    def test_cliente_repetido(self):
        repositorio.insertar_cliente(self.conexion, cliente(1))
        repetido = cliente(1)
        with self.assertRaisesRegex(ValueError, "Ya existe un cliente"):
            repositorio.insertar_cliente(self.conexion, repetido)

    def test_email_de_otra_persona(self):
        repositorio.insertar_cliente(self.conexion, cliente(1))
        mismo_email = cliente(2, email="persona1@example.com")
        with self.assertRaisesRegex(ValueError, "email"):
            repositorio.insertar_cliente(self.conexion, mismo_email)
        self.assertEqual(self.contar("Persona"), 1)  # no queda nada a medias

    def test_fallo_a_mitad_deshace_todo(self):
        # Un trigger fuerza un error en el segundo INSERT (el de Cliente)
        self.conexion.execute(
            "CREATE TRIGGER fallo BEFORE INSERT ON Cliente"
            " BEGIN SELECT RAISE(ABORT, 'fallo forzado'); END")
        nuevo = cliente(1)
        with self.assertRaises(ValueError):
            repositorio.insertar_cliente(self.conexion, nuevo)
        self.assertEqual(self.contar("Persona"), 0)

    def test_actualizar(self):
        repositorio.insertar_cliente(self.conexion, cliente(1))
        cambiado = cliente(1, ciudad_cliente="Huelva", edad=31)
        self.assertTrue(repositorio.actualizar_cliente(self.conexion, cambiado))
        leido = repositorio.obtener_cliente(self.conexion, dni(1))
        self.assertEqual((leido.ciudad_cliente, leido.edad), ("Huelva", 31))

    def test_actualizar_inexistente(self):
        self.assertFalse(repositorio.actualizar_cliente(self.conexion, cliente(1)))

    def test_actualizar_como_cliente_a_un_empleado(self):
        repositorio.insertar_empleado(self.conexion, empleado(1))
        self.assertFalse(repositorio.actualizar_cliente(
            self.conexion, cliente(1, nombre="Otro")))
        self.assertEqual(
            repositorio.obtener_empleado(self.conexion, dni(1)).nombre, "Luis")

    def test_borrar(self):
        repositorio.insertar_cliente(self.conexion, cliente(1))
        self.assertTrue(repositorio.borrar_cliente(self.conexion, dni(1)))
        self.assertEqual(self.contar("Persona"), 0)

    def test_borrar_inexistente(self):
        self.assertFalse(repositorio.borrar_cliente(self.conexion, dni(1)))


class TestEmpleados(TestConBaseDatos):
    """Alta, consulta, modificación y baja de empleados."""

    def test_insertar_y_obtener(self):
        repositorio.insertar_empleado(
            self.conexion, empleado(1, salario_empleado=1900.5,
                                    puesto_empleado=PuestoEmpleado.GERENTE))
        leido = repositorio.obtener_empleado(self.conexion, dni(1))
        self.assertEqual(leido.salario_empleado, 1900.5)
        self.assertIs(leido.puesto_empleado, PuestoEmpleado.GERENTE)

    def test_empleado_repetido(self):
        repositorio.insertar_empleado(self.conexion, empleado(1))
        repetido = empleado(1)
        with self.assertRaisesRegex(ValueError, "Ya existe un empleado"):
            repositorio.insertar_empleado(self.conexion, repetido)

    def test_actualizar(self):
        repositorio.insertar_empleado(self.conexion, empleado(1))
        cambiado = empleado(1, puesto_empleado=PuestoEmpleado.OPERARIO)
        self.assertTrue(repositorio.actualizar_empleado(self.conexion, cambiado))
        self.assertIs(repositorio.obtener_empleado(self.conexion, dni(1))
                      .puesto_empleado, PuestoEmpleado.OPERARIO)

    def test_borrar(self):
        repositorio.insertar_empleado(self.conexion, empleado(1))
        self.assertTrue(repositorio.borrar_empleado(self.conexion, dni(1)))
        self.assertEqual(self.contar("Persona"), 0)


class TestClienteYEmpleado(TestConBaseDatos):
    """Una misma persona puede ser cliente y empleado a la vez."""

    def setUp(self):
        super().setUp()
        repositorio.insertar_cliente(self.conexion, cliente(1, edad=30))
        repositorio.insertar_empleado(self.conexion, empleado(1, edad=31))

    def test_una_sola_persona_con_los_dos_papeles(self):
        self.assertEqual(self.contar("Persona"), 1)
        self.assertIsNotNone(repositorio.obtener_cliente(self.conexion, dni(1)))
        self.assertIsNotNone(repositorio.obtener_empleado(self.conexion, dni(1)))

    def test_el_segundo_alta_actualiza_los_datos_comunes(self):
        self.assertEqual(repositorio.obtener_cliente(self.conexion, dni(1)).edad, 31)

    def test_baja_como_empleado_conserva_el_cliente(self):
        repositorio.borrar_empleado(self.conexion, dni(1))
        self.assertIsNone(repositorio.obtener_empleado(self.conexion, dni(1)))
        self.assertIsNotNone(repositorio.obtener_cliente(self.conexion, dni(1)))

    def test_baja_como_cliente_conserva_el_empleado(self):
        repositorio.borrar_cliente(self.conexion, dni(1))
        self.assertIsNone(repositorio.obtener_cliente(self.conexion, dni(1)))
        self.assertIsNotNone(repositorio.obtener_empleado(self.conexion, dni(1)))
