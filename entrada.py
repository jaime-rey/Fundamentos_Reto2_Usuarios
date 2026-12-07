"""Funciones para pedir datos por teclado de forma segura.

Adaptadas del Reto 1. Si el usuario escribe algo con un formato incorrecto
(letras en un número, una fecha mal escrita...), se le vuelve a preguntar.
Las reglas de los datos (DNI válido, salario mínimo...) no se comprueban
aquí, sino en las clases del modelo.

Si se pasa un valor ``actual``, se muestra entre corchetes y pulsar Intro
sin escribir nada lo conserva (se usa al modificar y al corregir datos).
"""

from datetime import date, datetime
from enum import Enum
from typing import TypeVar

E = TypeVar("E", bound=Enum)


def _preguntar(mensaje: str, actual: object = None) -> str:
    """Muestra el mensaje (con el valor actual, si lo hay) y lee la respuesta."""
    if actual is not None and actual != "":
        mensaje = f"{mensaje} [{actual}]"
    return input(f"  {mensaje}: ").strip()


def leer_texto(mensaje: str, actual: str | None = None) -> str:
    """Pide un texto. Intro conserva el valor actual."""
    texto = _preguntar(mensaje, actual)
    if not texto and actual:
        return actual
    return texto


def leer_texto_opcional(mensaje: str, actual: str | None = None) -> str | None:
    """Pide un texto que se puede dejar vacío.

    Intro conserva el valor actual (o lo deja vacío si no había) y un
    guion (-) lo borra.
    """
    texto = _preguntar(f"{mensaje} (- para dejarlo vacío)", actual)
    if texto == "-":
        return None
    if not texto:
        return actual
    return texto


def leer_entero(mensaje: str, actual: int | None = None,
                minimo: int | None = None, maximo: int | None = None) -> int:
    """Pide un número entero, opcionalmente dentro de un rango."""
    while True:
        texto = _preguntar(mensaje, actual)
        if not texto and actual is not None:
            return actual
        try:
            valor = int(texto)
        except ValueError:
            mostrar_error("Escribe un número entero (sin letras ni decimales).")
            continue
        if (minimo is not None and valor < minimo) or (
                maximo is not None and valor > maximo):
            mostrar_error(f"Escribe un número entre {minimo} y {maximo}.")
            continue
        return valor


def leer_decimal(mensaje: str, actual: float | None = None) -> float:
    """Pide un número decimal. Acepta coma o punto: 1500,50 o 1500.50."""
    while True:
        texto = _preguntar(mensaje, actual)
        if not texto and actual is not None:
            return actual
        try:
            return float(texto.replace(",", "."))
        except ValueError:
            mostrar_error("Escribe un número (por ejemplo 1500,50).")


def leer_fecha(mensaje: str, actual: date | None = None) -> date | None:
    """Pide una fecha DD/MM/AAAA. Si se deja vacía, devuelve el valor actual."""
    while True:
        mostrado = actual.strftime("%d/%m/%Y") if actual else None
        texto = _preguntar(mensaje, mostrado)
        if not texto:
            return actual
        try:
            return datetime.strptime(texto, "%d/%m/%Y").date()
        except ValueError:
            mostrar_error("Fecha no válida. Usa el formato DD/MM/AAAA.")


def leer_opcion_enum(mensaje: str, tipo: type[E], actual: E | None = None) -> E:
    """Muestra los valores de un enum numerados y devuelve el elegido."""
    opciones = list(tipo)
    for numero, opcion in enumerate(opciones, start=1):
        print(f"    {numero}) {opcion.value}")
    actual_numero = opciones.index(actual) + 1 if actual is not None else None
    numero = leer_entero(mensaje, actual_numero, 1, len(opciones))
    return opciones[numero - 1]


def leer_si_no(mensaje: str) -> bool:
    """Pregunta de sí o no."""
    while True:
        respuesta = input(f"  {mensaje} (s/n): ").strip().lower()
        if respuesta in ("s", "si", "sí"):
            return True
        if respuesta in ("n", "no"):
            return False
        mostrar_error("Responde 's' o 'n'.")


def mostrar_error(mensaje: str) -> None:
    """Muestra un mensaje de error."""
    print(f"  [ERROR] {mensaje}")


def mostrar_ok(mensaje: str) -> None:
    """Muestra un mensaje de operación correcta."""
    print(f"  [OK] {mensaje}")
