"""Tests de las clases del modelo: validación, encapsulamiento y herencia."""

import math
import unittest
from datetime import date, datetime, timedelta

from constantes import SALARIO_MINIMO
from modelo import Cliente, Empleado, Persona
from puesto_empleado import PuestoEmpleado

# Datos válidos de partida; cada test cambia solo el dato que prueba
PERSONA = {"dni": "12345678Z", "nombre": "Ana", "primer_apellido": "García",
           "segundo_apellido": "López", "edad": 30,
           "email": "ana@example.com", "telefono": "600111222"}


def crear_persona(**cambios) -> Persona:
    """Crea una Persona válida, sustituyendo los datos indicados."""
    return Persona(**{**PERSONA, **cambios})


class TestPersona(unittest.TestCase):
    """Validaciones de los datos comunes."""

    def test_persona_valida(self):
        persona = crear_persona()
        self.assertEqual(persona.dni, "12345678Z")
        self.assertEqual(persona.nombre, "Ana")

    def test_textos_se_guardan_sin_espacios(self):
        persona = crear_persona(nombre="  Ana  ", email=" ana@example.com ")
        self.assertEqual(persona.nombre, "Ana")
        self.assertEqual(persona.email, "ana@example.com")

    def test_dni_en_minuscula_y_con_espacios(self):
        self.assertEqual(crear_persona(dni=" 12345678z ").dni, "12345678Z")

    def test_dni_no_valido(self):
        for dni in ["12345678A", "1234567Z", "patata", "1234567XZ", "", None, 123]:
            with self.subTest(dni=dni):
                with self.assertRaises(ValueError):
                    crear_persona(dni=dni)

    def test_textos_obligatorios(self):
        for campo in ["nombre", "primer_apellido"]:
            for valor in ["", "   ", None, 123]:
                with self.subTest(campo=campo, valor=valor):
                    with self.assertRaises(ValueError):
                        crear_persona(**{campo: valor})

    def test_segundo_apellido_opcional(self):
        for valor in [None, "", "   "]:
            with self.subTest(valor=valor):
                self.assertIsNone(crear_persona(segundo_apellido=valor).segundo_apellido)

    def test_segundo_apellido_que_no_es_texto(self):
        with self.assertRaises(ValueError):
            crear_persona(segundo_apellido=123)

    def test_edad(self):
        for edad in [0, 150]:
            with self.subTest(edad=edad):
                self.assertEqual(crear_persona(edad=edad).edad, edad)
        for edad_mala in [-1, 151, 30.5, "30", True, None]:
            with self.subTest(edad=edad_mala):
                with self.assertRaises(ValueError):
                    crear_persona(edad=edad_mala)

    def test_email(self):
        self.assertEqual(crear_persona(email="a@x.es").email, "a@x.es")
        for email in ["sinarroba", "@x.es", "ana@@x.es", "ana@gmail", "", None]:
            with self.subTest(email=email):
                with self.assertRaises(ValueError):
                    crear_persona(email=email)

    def test_telefono(self):
        self.assertEqual(crear_persona(telefono=" 600111222 ").telefono, "600111222")
        for telefono in ["60011122", "6001112223", "6001112a2", "", None]:
            with self.subTest(telefono=telefono):
                with self.assertRaises(ValueError):
                    crear_persona(telefono=telefono)

    def test_cambio_no_valido_conserva_el_valor_anterior(self):
        persona = crear_persona()
        with self.assertRaises(ValueError):
            persona.email = "no-es-un-email"
        self.assertEqual(persona.email, "ana@example.com")

    def test_atributos_privados(self):
        persona = crear_persona()
        # Con getattr y el nombre en texto, Python no "disfraza" el nombre
        # (dentro de una clase, persona.__dni se convertiría en otro nombre)
        with self.assertRaises(AttributeError):
            getattr(persona, "__dni")

    def test_str_sin_segundo_apellido_muestra_guion(self):
        self.assertIn("Segundo Apellido: -", str(crear_persona(segundo_apellido=None)))


class TestCliente(unittest.TestCase):
    """Datos propios de Cliente y herencia de Persona."""

    def crear(self, **cambios) -> Cliente:
        datos = {**PERSONA, "ciudad_cliente": "Sevilla",
                 "fecha_alta_cliente": date(2025, 3, 1), **cambios}
        return Cliente(**datos)

    def test_es_una_persona(self):
        self.assertIsInstance(self.crear(), Persona)

    def test_hereda_las_validaciones_de_persona(self):
        with self.assertRaises(ValueError):
            self.crear(dni="12345678A")

    def test_fecha_por_defecto_es_hoy(self):
        self.assertEqual(self.crear(fecha_alta_cliente=None).fecha_alta_cliente,
                         date.today())

    def test_fecha_no_valida(self):
        manana = date.today() + timedelta(days=1)
        for fecha in [manana, datetime(2025, 3, 1, 10, 0), "01/03/2025", 20250301]:
            with self.subTest(fecha=fecha):
                with self.assertRaises(ValueError):
                    self.crear(fecha_alta_cliente=fecha)

    def test_ciudad_obligatoria(self):
        for ciudad in ["", "  ", None]:
            with self.subTest(ciudad=ciudad):
                with self.assertRaises(ValueError):
                    self.crear(ciudad_cliente=ciudad)

    def test_str_anade_sus_datos(self):
        texto = str(self.crear())
        self.assertIn("Fecha Alta Cliente: 01/03/2025", texto)
        self.assertIn("Ciudad Cliente: Sevilla", texto)


class TestEmpleado(unittest.TestCase):
    """Datos propios de Empleado y herencia de Persona."""

    def crear(self, **cambios) -> Empleado:
        datos = {**PERSONA, "salario_empleado": 1500.0,
                 "puesto_empleado": PuestoEmpleado.TECNICO, **cambios}
        return Empleado(**datos)

    def test_es_una_persona(self):
        self.assertIsInstance(self.crear(), Persona)

    def test_salario_minimo_exacto(self):
        self.assertEqual(self.crear(salario_empleado=SALARIO_MINIMO).salario_empleado,
                         SALARIO_MINIMO)

    def test_salario_no_valido(self):
        for salario in [SALARIO_MINIMO - 0.01, -1, "1500", True, None,
                        math.nan, math.inf]:
            with self.subTest(salario=salario):
                with self.assertRaises(ValueError):
                    self.crear(salario_empleado=salario)

    def test_puesto_debe_ser_del_enum(self):
        for puesto in ["Técnico", "TECNICO", None]:
            with self.subTest(puesto=puesto):
                with self.assertRaises(ValueError):
                    self.crear(puesto_empleado=puesto)

    def test_str_anade_sus_datos(self):
        texto = str(self.crear())
        self.assertIn("Salario Empleado: 1500.00 €", texto)
        self.assertIn("Puesto Empleado: Técnico", texto)


if __name__ == "__main__":
    unittest.main()
