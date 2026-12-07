"""Crea usuarios.db de nuevo y la rellena con registros de prueba.

Los datos son ficticios (DNI con letra correcta, emails del dominio
reservado example.com) y cubren casos variados: personas sin segundo
apellido, varias ciudades, todos los puestos, el salario mínimo exacto y
una persona que es cliente y empleada a la vez.

Ejecutar con:  python datos_prueba.py
"""

from datetime import date

import bd
import repositorio
from constantes import RUTA_BD
from entrada import leer_si_no, mostrar_ok
from modelo import Cliente, Empleado
from puesto_empleado import PuestoEmpleado

CLIENTES = [
    Cliente("28431576B", "Ana", "García", "López", 34, "ana.garcia@example.com",
            "611234567", "Sevilla", date(2023, 3, 15)),
    Cliente("30982714N", "Luis", "Martín", "Ruiz", 45, "luis.martin@example.com",
            "622345678", "Sevilla", date(2024, 11, 2)),
    Cliente("45617293J", "Carmen", "Sánchez", None, 29,
            "carmen.sanchez@example.com", "633456789", "Cádiz",
            date(2025, 6, 20)),
    Cliente("52018347Y", "Javier", "Romero", "Gil", 52,
            "javier.romero@example.com", "644567890", "Huelva",
            date(2022, 1, 10)),
    Cliente("61740925R", "Lucía", "Navarro", "Ortiz", 38,
            "lucia.navarro@example.com", "655678901", "Málaga",
            date(2026, 2, 14)),
    Cliente("71359802W", "Pedro", "Gil", "Moreno", 61, "pedro.gil@example.com",
            "666789012", "Sevilla", date(2021, 9, 30)),
    # Elena también es empleada (ver EMPLEADOS)
    Cliente("33590471Y", "Elena", "Ruiz", "Castro", 33,
            "elena.ruiz@example.com", "677890123", "Sevilla", date(2025, 1, 8)),
]

EMPLEADOS = [
    Empleado("29104683T", "María", "Torres", "Vega", 41,
             "maria.torres@example.com", "688901234", 2850.0,
             PuestoEmpleado.GERENTE),
    Empleado("48276519W", "David", "Jiménez", None, 27,
             "david.jimenez@example.com", "699012345", 1350.0,
             PuestoEmpleado.OPERARIO),
    Empleado("33590471Y", "Elena", "Ruiz", "Castro", 33,
             "elena.ruiz@example.com", "677890123", 1650.0,
             PuestoEmpleado.ADMINISTRATIVO),
    Empleado("76823140N", "Sergio", "Morales", "Díaz", 36,
             "sergio.morales@example.com", "610123456", 2100.0,
             PuestoEmpleado.TECNICO),
    Empleado("54091386D", "Laura", "Ortega", "Gilabert", 30,
             "laura.ortega@example.com", "620234567", 1900.5,
             PuestoEmpleado.TECNICO),
    # Cobra exactamente el salario mínimo
    Empleado("25768904A", "Antonio", "Vázquez", "Rey", 58,
             "antonio.vazquez@example.com", "630345678", 1221.0,
             PuestoEmpleado.OPERARIO),
]


def main() -> None:
    """Borra la base de datos (si existe), la crea y la rellena."""
    if RUTA_BD.exists():
        if not leer_si_no("Se borrará usuarios.db y sus datos. ¿Continuar?"):
            return
        RUTA_BD.unlink()

    conexion = bd.conectar()
    try:
        bd.crear_tablas(conexion)
        for cliente in CLIENTES:
            repositorio.insertar_cliente(conexion, cliente)
        for empleado in EMPLEADOS:
            repositorio.insertar_empleado(conexion, empleado)
    finally:
        conexion.close()
    mostrar_ok(f"{len(CLIENTES)} clientes y {len(EMPLEADOS)} empleados "
               f"guardados en {RUTA_BD.name}.")


if __name__ == "__main__":
    main()
