"""Reto 2: sistema de gestión de clientes y empleados.

Punto de entrada: abre la base de datos, muestra el menú y ejecuta la
opción elegida hasta que el usuario sale.

Ejecutar con:  python main.py      (Python 3.10 o superior)
"""

import sqlite3
from collections.abc import Callable, Sequence
from typing import Any

import bd
import busquedas
import repositorio
from entrada import (leer_decimal, leer_entero, leer_fecha, leer_opcion_enum,
                     leer_si_no, leer_texto, leer_texto_opcional,
                     mostrar_error, mostrar_ok)
from modelo import Cliente, Empleado, Persona
from puesto_empleado import PuestoEmpleado

MENU = """
  ============ GESTIÓN DE USUARIOS ============
   CLIENTES                 EMPLEADOS
   1) Alta                  5) Alta
   2) Consultar             6) Consultar
   3) Modificar             7) Modificar
   4) Baja                  8) Baja

   9) Búsquedas             0) Salir
  ============================================="""

MENU_BUSQUEDAS = """
  ---------------- BÚSQUEDAS ----------------
   1) Todos los clientes
   2) Todos los empleados
   3) Clientes por ciudad
   4) Empleados por puesto
   5) Empleados por rango de salario
   6) Personas por nombre o apellido
   0) Volver
  -------------------------------------------"""


# =====================================================================
#  Formularios: piden los datos y crean el objeto (el modelo los valida)
# =====================================================================

def _pedir_datos_persona(valores: dict[str, Any], pedir_dni: bool) -> None:
    """Pide los datos comunes de Persona y los guarda en ``valores``."""
    if pedir_dni:
        valores["dni"] = leer_texto("DNI", valores.get("dni"))
    valores["nombre"] = leer_texto("Nombre", valores.get("nombre"))
    valores["ap1"] = leer_texto("Primer apellido", valores.get("ap1"))
    valores["ap2"] = leer_texto_opcional("Segundo apellido", valores.get("ap2"))
    valores["edad"] = leer_entero("Edad", valores.get("edad"))
    valores["email"] = leer_texto("Email", valores.get("email"))
    valores["telefono"] = leer_texto("Teléfono", valores.get("telefono"))


# Tupla de 7 elementos: así se sabe cuántos datos se pasan al constructor
DatosPersona = tuple[Any, Any, Any, Any, Any, Any, Any]


def _datos_persona(valores: dict[str, Any]) -> DatosPersona:
    """Devuelve los datos de Persona en el orden de su constructor."""
    return (valores["dni"], valores["nombre"], valores["ap1"], valores["ap2"],
            valores["edad"], valores["email"], valores["telefono"])


def _valores_de(persona: Persona) -> dict[str, Any]:
    """Copia los datos de una persona existente (para modificarla)."""
    return {"dni": persona.dni, "nombre": persona.nombre,
            "ap1": persona.primer_apellido, "ap2": persona.segundo_apellido,
            "edad": persona.edad, "email": persona.email,
            "telefono": persona.telefono}


def _formulario_cliente(valores: dict[str, Any],
                        pedir_dni: bool) -> Cliente | None:
    """Pide los datos de un cliente hasta que sean válidos.

    Si un dato no es válido, se muestra el error y se ofrece corregirlo:
    se vuelve a preguntar la totalidad de los datos, pero Intro conserva lo ya escrito.

    Returns:
        El cliente creado, o None si el usuario desiste.
    """
    while True:
        _pedir_datos_persona(valores, pedir_dni)
        valores["ciudad"] = leer_texto("Ciudad", valores.get("ciudad"))
        valores["fecha"] = leer_fecha("Fecha de alta (DD/MM/AAAA, Intro = hoy)",
                                      valores.get("fecha"))
        try:
            return Cliente(*_datos_persona(valores), valores["ciudad"],
                           valores["fecha"])
        except ValueError as error:
            mostrar_error(str(error))
            if not leer_si_no("¿Corregir los datos?"):
                return None


def _formulario_empleado(valores: dict[str, Any],
                         pedir_dni: bool) -> Empleado | None:
    """Pide los datos de un empleado hasta que sean válidos.

    Returns:
        El empleado creado, o None si el usuario desiste.
    """
    while True:
        _pedir_datos_persona(valores, pedir_dni)
        valores["salario"] = leer_decimal("Salario mensual (€)",
                                          valores.get("salario"))
        print("  Puesto:")
        valores["puesto"] = leer_opcion_enum("Elige el puesto", PuestoEmpleado,
                                             valores.get("puesto"))
        try:
            return Empleado(*_datos_persona(valores), valores["salario"],
                            valores["puesto"])
        except ValueError as error:
            mostrar_error(str(error))
            if not leer_si_no("¿Corregir los datos?"):
                return None


# =====================================================================
#  Opciones del menú
# =====================================================================

def alta_cliente(conexion: sqlite3.Connection) -> None:
    """1) Da de alta un cliente nuevo."""
    cliente = _formulario_cliente({}, pedir_dni=True)
    if cliente is not None:
        repositorio.insertar_cliente(conexion, cliente)
        mostrar_ok(f"Cliente {cliente.dni} dado de alta.")


def alta_empleado(conexion: sqlite3.Connection) -> None:
    """5) Da de alta un empleado nuevo."""
    empleado = _formulario_empleado({}, pedir_dni=True)
    if empleado is not None:
        repositorio.insertar_empleado(conexion, empleado)
        mostrar_ok(f"Empleado {empleado.dni} dado de alta.")


def consultar(conexion: sqlite3.Connection,
              obtener: Callable[[sqlite3.Connection, str], Persona | None],
              tipo: str) -> None:
    """2) y 6) Muestra un cliente o un empleado buscándolo por DNI.

    Args:
        conexion: Conexión abierta con la base de datos.
        obtener: Función del repositorio que lo busca (cliente o empleado).
        tipo: "cliente" o "empleado", para los mensajes.
    """
    dni = leer_texto("DNI")
    persona = obtener(conexion, dni)
    if persona is None:
        mostrar_error(f"No existe ningún {tipo} con DNI {dni}.")
    else:
        print(f"  {persona}")


def modificar_cliente(conexion: sqlite3.Connection) -> None:
    """3) Modifica los datos de un cliente (Intro conserva cada dato)."""
    cliente = repositorio.obtener_cliente(conexion, leer_texto("DNI"))
    if cliente is None:
        mostrar_error("No existe ese cliente.")
        return
    valores = _valores_de(cliente)
    valores["ciudad"] = cliente.ciudad_cliente
    valores["fecha"] = cliente.fecha_alta_cliente
    print("  Pulsa Intro para dejar un dato como está.")
    nuevo = _formulario_cliente(valores, pedir_dni=False)
    if nuevo is not None:
        repositorio.actualizar_cliente(conexion, nuevo)
        mostrar_ok("Cliente modificado.")


def modificar_empleado(conexion: sqlite3.Connection) -> None:
    """7) Modifica los datos de un empleado (Intro conserva cada dato)."""
    empleado = repositorio.obtener_empleado(conexion, leer_texto("DNI"))
    if empleado is None:
        mostrar_error("No existe ese empleado.")
        return
    valores = _valores_de(empleado)
    valores["salario"] = empleado.salario_empleado
    valores["puesto"] = empleado.puesto_empleado
    print("  Pulsa Intro para dejar un dato como está.")
    nuevo = _formulario_empleado(valores, pedir_dni=False)
    if nuevo is not None:
        repositorio.actualizar_empleado(conexion, nuevo)
        mostrar_ok("Empleado modificado.")


def baja(conexion: sqlite3.Connection,
         obtener: Callable[[sqlite3.Connection, str], Persona | None],
         borrar: Callable[[sqlite3.Connection, str], bool],
         tipo: str) -> None:
    """4) y 8) Da de baja un cliente o un empleado, pidiendo confirmación."""
    dni = leer_texto("DNI")
    persona = obtener(conexion, dni)
    if persona is None:
        mostrar_error(f"No existe ningún {tipo} con DNI {dni}.")
        return
    print(f"  {persona}")
    if leer_si_no(f"¿Seguro que quieres dar de baja a este {tipo}?"):
        borrar(conexion, dni)
        mostrar_ok(f"{tipo.capitalize()} dado de baja.")


def _mostrar_resultados(personas: Sequence[Persona]) -> None:
    """Muestra una lista de resultados (cada objeto usa su propio __str__)."""
    if not personas:
        print("  No hay resultados.")
        return
    for persona in personas:
        print(f"  - {persona}")
    print(f"  {len(personas)} resultado(s).")


def menu_busquedas(conexion: sqlite3.Connection) -> None:
    """9) Submenú de listados y búsquedas filtradas."""
    while True:
        print(MENU_BUSQUEDAS)
        match leer_entero("Opción", minimo=0, maximo=6):
            case 1:
                _mostrar_resultados(busquedas.listar_clientes(conexion))
            case 2:
                _mostrar_resultados(busquedas.listar_empleados(conexion))
            case 3:
                ciudad = leer_texto("Ciudad")
                _mostrar_resultados(
                    busquedas.buscar_clientes_por_ciudad(conexion, ciudad))
            case 4:
                puesto = leer_opcion_enum("Elige el puesto", PuestoEmpleado)
                _mostrar_resultados(
                    busquedas.buscar_empleados_por_puesto(conexion, puesto))
            case 5:
                minimo = leer_decimal("Salario mínimo (€)")
                maximo = leer_decimal("Salario máximo (€)")
                try:
                    _mostrar_resultados(busquedas.buscar_empleados_por_salario(
                        conexion, minimo, maximo))
                except ValueError as error:  # sigue en el submenú
                    mostrar_error(str(error))
            case 6:
                texto = leer_texto("Nombre o apellido (o parte)")
                _mostrar_resultados(
                    busquedas.buscar_personas_por_nombre(conexion, texto))
            case 0:
                return


# =====================================================================
#  Programa principal
# =====================================================================

def main() -> None:
    """Abre la base de datos y repite el menú hasta que el usuario sale."""
    try:
        conexion = bd.conectar()
        bd.crear_tablas(conexion)
    except (sqlite3.Error, OSError) as error:
        mostrar_error(f"No se pudo abrir la base de datos: {error}")
        return

    try:
        while True:
            print(MENU)
            opcion = leer_entero("Opción", minimo=0, maximo=9)
            if opcion == 0:
                break
            try:
                match opcion:
                    case 1:
                        alta_cliente(conexion)
                    case 2:
                        consultar(conexion, repositorio.obtener_cliente,
                                  "cliente")
                    case 3:
                        modificar_cliente(conexion)
                    case 4:
                        baja(conexion, repositorio.obtener_cliente,
                             repositorio.borrar_cliente, "cliente")
                    case 5:
                        alta_empleado(conexion)
                    case 6:
                        consultar(conexion, repositorio.obtener_empleado,
                                  "empleado")
                    case 7:
                        modificar_empleado(conexion)
                    case 8:
                        baja(conexion, repositorio.obtener_empleado,
                             repositorio.borrar_empleado, "empleado")
                    case 9:
                        menu_busquedas(conexion)
            # Los errores de una opción se muestran y se vuelve al menú
            except ValueError as error:
                mostrar_error(str(error))
            except sqlite3.Error as error:
                mostrar_error(f"Error de la base de datos: {error}")
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C o fin de la entrada: se sale de forma ordenada
        print("\n  Salida interrumpida.")
    finally:
        conexion.close()
        print("  ¡Hasta pronto!")


if __name__ == "__main__":
    main()
