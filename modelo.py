"""Modelo de datos del sistema de usuarios (Reto 2).

Define la jerarquía de clases Persona -> Cliente / Empleado.
Todos los atributos son privados (doble guion bajo) y se leen y modifican
mediante propiedades (@property), que validan cada dato y lanzan
ValueError si no es correcto.
"""

from datetime import date, datetime
import math

from puesto_empleado import PuestoEmpleado
from constantes import LETRAS_DNI, SALARIO_MINIMO


class Persona:
    """Datos comunes a cualquier persona del sistema.

    Clase base de Cliente y Empleado. El constructor asigna cada dato a
    través de su propiedad, así que todos pasan por la validación.

    Args:
        dni: 8 números y la letra de control.
        nombre: Nombre de pila.
        primer_apellido: Primer apellido.
        segundo_apellido: Segundo apellido (opcional: None o vacío).
        edad: Edad en años (de 0 a 150).
        email: Correo electrónico.
        telefono: Teléfono de 9 dígitos.

    Raises:
        ValueError: Si algún dato no es válido.
    """

    def __init__(self, dni, nombre, primer_apellido, segundo_apellido, edad, email, telefono):
        """Crea la persona validando cada dato (argumentos: ver la clase)."""
        self.dni = dni
        self.nombre = nombre
        self.primer_apellido = primer_apellido
        self.segundo_apellido = segundo_apellido
        self.edad = edad
        self.email = email
        self.telefono = telefono

    @property
    def dni(self) -> str:
        """DNI en mayúsculas, con la letra de control comprobada."""
        return self.__dni

    @dni.setter
    def dni(self, valor: str):
        valor = _texto_obligatorio(valor, "DNI").upper()
        if len(valor) != 9 or not valor[0:8].isdigit() or not valor[8].isalpha():
            raise ValueError("El DNI debe tener 8 números y una letra.")
        if valor[8] != LETRAS_DNI[int(valor[0:8]) % 23]:  # letra de control
            raise ValueError("La letra del DNI no es válida.")
        self.__dni = valor

    @property
    def nombre(self) -> str:
        """Nombre de pila (obligatorio)."""
        return self.__nombre

    @nombre.setter
    def nombre(self, valor: str):
        self.__nombre = _texto_obligatorio(valor, "nombre")

    @property
    def primer_apellido(self) -> str:
        """Primer apellido (obligatorio)."""
        return self.__primer_apellido

    @primer_apellido.setter
    def primer_apellido(self, valor: str):
        self.__primer_apellido = _texto_obligatorio(valor, "primer apellido")

    @property
    def segundo_apellido(self) -> str | None:
        """Segundo apellido (no obligatorio)."""
        return self.__segundo_apellido

    @segundo_apellido.setter
    def segundo_apellido(self, valor: str | None):
        # Opcional: si no llega nada (None o texto vacío) se guarda None,
        # que en la base de datos se convierte en NULL
        if valor is None or (isinstance(valor, str) and not valor.strip()):
            self.__segundo_apellido = None
        else:
            self.__segundo_apellido = _texto_obligatorio(valor, "segundo apellido")

    @property
    def edad(self) -> int:
        """Edad en años, entero entre 0 y 150."""
        return self.__edad

    @edad.setter
    def edad(self, valor: int):
        # bool es subclase de int: se descarta para que True no valga 1
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise ValueError("La edad debe ser un número entero.")
        if valor < 0:
            raise ValueError("La edad no puede ser negativa.")
        if valor > 150:
            raise ValueError("La edad no puede ser mayor a 150.")
        self.__edad = valor

    @property
    def email(self) -> str:
        """Correo electrónico con una sola '@' y un punto en el dominio."""
        return self.__email

    @email.setter
    def email(self, valor: str):
        valor = _texto_obligatorio(valor, "email")
        if "." not in valor.split("@")[-1] or valor.count("@") != 1 or valor.startswith("@"):
            raise ValueError("El email no es válido.")
        self.__email = valor

    @property
    def telefono(self) -> str:
        """Teléfono de 9 dígitos (se guarda como texto)."""
        return self.__telefono

    @telefono.setter
    def telefono(self, valor: str):
        valor = _texto_obligatorio(valor, "teléfono")
        if not valor.isdigit() or len(valor) != 9:
            raise ValueError("El teléfono debe ser un número de 9 dígitos.")
        self.__telefono = valor

    def __str__(self):
        """Devuelve los datos de la persona en una línea legible."""
        return (f"DNI: {self.dni}, Nombre: {self.nombre}, "
                f"Primer Apellido: {self.primer_apellido}, "
                f"Segundo Apellido: {self.segundo_apellido or '-'}, "
                f"Edad: {self.edad}, Email: {self.email}, "
                f"Teléfono: {self.telefono}")


class Cliente(Persona):
    """Cliente de la empresa. Hereda todos los datos de Persona.

    Args:
        ciudad_cliente: Ciudad de residencia.
        fecha_alta_cliente: Fecha de alta. Si no se indica, se usa la de
            hoy. No puede ser una fecha futura.
        (resto de argumentos: ver Persona)

    Raises:
        ValueError: Si algún dato no es válido.
    """

    def __init__(self, dni, nombre, primer_apellido, segundo_apellido, edad,
                 email, telefono, ciudad_cliente,
                 fecha_alta_cliente: date | None = None):
        """Crea el cliente: primero los datos de Persona y luego los suyos."""
        super().__init__(dni, nombre, primer_apellido, segundo_apellido, edad, email, telefono)
        self.ciudad_cliente = ciudad_cliente
        self.fecha_alta_cliente = fecha_alta_cliente

    @property
    def fecha_alta_cliente(self) -> date:
        """Fecha de alta del cliente (hoy por defecto, nunca futura)."""
        return self.__fecha_alta_cliente

    @fecha_alta_cliente.setter
    def fecha_alta_cliente(self, valor: date | None):
        if valor is None:  # parámetro opcional: sin fecha, se toma la de hoy
            valor = date.today()
        # datetime es subclase de date: se descarta (no se compara con date)
        if isinstance(valor, datetime) or not isinstance(valor, date):
            raise ValueError("La fecha de alta no es válida.")
        if valor > date.today():
            raise ValueError("La fecha de alta no puede ser posterior a la fecha actual.")
        self.__fecha_alta_cliente = valor

    @property
    def ciudad_cliente(self) -> str:
        """Ciudad de residencia del cliente (obligatoria)."""
        return self.__ciudad_cliente

    @ciudad_cliente.setter
    def ciudad_cliente(self, valor: str):
        valor = _texto_obligatorio(valor, "ciudad")
        self.__ciudad_cliente = valor

    def __str__(self):
        """Añade a los datos de Persona la fecha de alta y la ciudad."""
        fecha = self.fecha_alta_cliente.strftime("%d/%m/%Y")
        return (f"{super().__str__()}, Fecha Alta Cliente: {fecha}, "
                f"Ciudad Cliente: {self.ciudad_cliente}")


class Empleado(Persona):
    """Empleado de la empresa. Hereda todos los datos de Persona.

    Args:
        salario_empleado: Salario mensual en euros (mínimo SALARIO_MINIMO).
        puesto_empleado: Puesto, uno de los valores de PuestoEmpleado.
        (resto de argumentos: ver Persona)

    Raises:
        ValueError: Si algún dato no es válido.
    """

    def __init__(self, dni, nombre, primer_apellido, segundo_apellido, edad,
                 email, telefono, salario_empleado, puesto_empleado):
        """Crea el empleado: primero los datos de Persona y luego los suyos."""
        super().__init__(dni, nombre, primer_apellido, segundo_apellido, edad, email, telefono)
        self.salario_empleado = salario_empleado
        self.puesto_empleado = puesto_empleado

    @property
    def salario_empleado(self) -> float:
        """Salario mensual en euros, no inferior a SALARIO_MINIMO."""
        return self.__salario_empleado

    @salario_empleado.setter
    def salario_empleado(self, valor: float):
        # Se descartan bool (True valdría 1) y nan / inf (no son importes)
        if (isinstance(valor, bool) or not isinstance(valor, (int, float))
                or not math.isfinite(valor)):
            raise ValueError("El salario debe ser un número.")
        if valor < SALARIO_MINIMO:
            raise ValueError(f"El salario no puede ser inferior a {SALARIO_MINIMO:.2f} €.")
        self.__salario_empleado = float(valor)

    @property
    def puesto_empleado(self) -> PuestoEmpleado:
        """Puesto del empleado (valor del enum PuestoEmpleado)."""
        return self.__puesto_empleado

    @puesto_empleado.setter
    def puesto_empleado(self, valor: PuestoEmpleado):
        if not isinstance(valor, PuestoEmpleado):
            raise ValueError("El puesto no es válido.")
        self.__puesto_empleado = valor

    def __str__(self):
        """Añade a los datos de Persona el salario y el puesto."""
        return (f"{super().__str__()}, "
                f"Salario Empleado: {self.salario_empleado:.2f} €, "
                f"Puesto Empleado: {self.puesto_empleado.value}")


def _texto_obligatorio(valor: object, campo: str) -> str:
    """Comprueba que un texto no esté vacío y lo devuelve limpio.

    El guion bajo inicial indica que es una función de uso interno
    de este módulo.

    Args:
        valor: Dato que se quiere comprobar (puede llegar de cualquier tipo).
        campo: Nombre del campo, para el mensaje de error.

    Returns:
        El texto sin espacios al principio ni al final.

    Raises:
        ValueError: Si el valor no es un texto o está vacío.
    """
    if valor is None:
        raise ValueError(f"El campo {campo} es obligatorio.")
    if not isinstance(valor, str):
        raise ValueError(f"El campo {campo} debe ser un texto.")
    valor = valor.strip()
    if not valor:
        raise ValueError(f"El campo {campo} es obligatorio.")
    return valor
