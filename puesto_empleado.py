"""Puestos de trabajo posibles para un Empleado."""

from enum import Enum


class PuestoEmpleado(Enum):
    """Lista cerrada de puestos.

    El nombre (GERENTE) se usa en el código y el valor ("Gerente") es el
    texto que se muestra al usuario y se guarda en la base de datos.
    """

    GERENTE = "Gerente"
    ADMINISTRATIVO = "Administrativo"
    TECNICO = "Técnico"
    OPERARIO = "Operario"
