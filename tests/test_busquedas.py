"""Tests de los listados y búsquedas de busquedas.py."""

import busquedas
import repositorio
from modelo import Cliente, Empleado
from puesto_empleado import PuestoEmpleado
from tests.base_datos import TestConBaseDatos, cliente, empleado


class TestBusquedas(TestConBaseDatos):
    """Búsquedas sobre unos pocos clientes y empleados de prueba."""

    def setUp(self):
        super().setUp()
        for c in [cliente(1, nombre="Ana", primer_apellido="Gil",
                          ciudad_cliente="Sevilla"),
                  cliente(2, nombre="Bea", primer_apellido="Ruiz",
                          ciudad_cliente="sevilla"),
                  cliente(3, nombre="Carlos", primer_apellido="Pérez",
                          segundo_apellido="Argil", ciudad_cliente="Cádiz")]:
            repositorio.insertar_cliente(self.conexion, c)
        for e in [empleado(4, nombre="Diego", primer_apellido="López",
                           salario_empleado=1300),
                  empleado(5, nombre="Eva", primer_apellido="Alonso",
                           salario_empleado=2000),
                  empleado(6, nombre="Gilda", primer_apellido="Sanz",
                           salario_empleado=1500,
                           puesto_empleado=PuestoEmpleado.GERENTE)]:
            repositorio.insertar_empleado(self.conexion, e)

    @staticmethod
    def nombres(personas) -> list[str]:
        return [p.nombre for p in personas]

    def test_listar_clientes_ordenados_por_apellido(self):
        self.assertEqual(self.nombres(busquedas.listar_clientes(self.conexion)),
                         ["Ana", "Carlos", "Bea"])  # Gil, Pérez, Ruiz

    def test_listar_empleados(self):
        self.assertEqual(len(busquedas.listar_empleados(self.conexion)), 3)

    def test_ciudad_sin_distinguir_mayusculas(self):
        self.assertEqual(self.nombres(busquedas.buscar_clientes_por_ciudad(
            self.conexion, "  SEVILLA ")), ["Ana", "Bea"])

    def test_ciudad_sin_resultados(self):
        self.assertEqual(
            busquedas.buscar_clientes_por_ciudad(self.conexion, "Huelva"), [])

    def test_puesto(self):
        self.assertEqual(self.nombres(busquedas.buscar_empleados_por_puesto(
            self.conexion, PuestoEmpleado.GERENTE)), ["Gilda"])

    def test_rango_de_salario_incluye_los_limites(self):
        self.assertEqual(self.nombres(busquedas.buscar_empleados_por_salario(
            self.conexion, 1300, 1500)), ["Diego", "Gilda"])

    def test_rango_de_salario_al_reves(self):
        with self.assertRaises(ValueError):
            busquedas.buscar_empleados_por_salario(self.conexion, 2000, 1000)

    def test_nombre_busca_en_nombre_y_apellidos(self):
        encontrados = busquedas.buscar_personas_por_nombre(self.conexion, "gil")
        # Gil (1er apellido), Argil (2º apellido) y Gilda (nombre)
        self.assertEqual(sorted(self.nombres(encontrados)),
                         ["Ana", "Carlos", "Gilda"])

    def test_nombre_devuelve_clientes_y_empleados(self):
        encontrados = busquedas.buscar_personas_por_nombre(self.conexion, "gil")
        tipos = {type(p) for p in encontrados}
        self.assertEqual(tipos, {Cliente, Empleado})
