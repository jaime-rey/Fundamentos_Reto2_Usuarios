"""Valores fijos de la aplicación.

En Python no existen constantes de verdad: por convenio se escriben en
MAYÚSCULAS para indicar que no deben modificarse.
"""

from pathlib import Path

SALARIO_MINIMO = 1221.0   # SMI mensual (€)

# ---- DNI ----
# La letra de control de un DNI es la que ocupa la posición (número % 23)
# en esta cadena oficial.
# noinspection SpellCheckingInspection
LETRAS_DNI = "TRWAGMYFPDXBNJZSQVHLCKE"

# ---- Base de datos ----
# Las rutas se calculan desde la carpeta de este fichero, así funcionan
# se ejecute el programa desde donde se ejecute.
RUTA_BD = Path(__file__).parent / "usuarios.db"
RUTA_ESQUEMA = Path(__file__).parent / "esquema.sql"
