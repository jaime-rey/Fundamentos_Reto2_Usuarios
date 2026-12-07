# Sistema de Usuarios y Base de Datos

Reto 2 del módulo *Fundamentos de la Programación* (Técnico Superior en
Desarrollo de Aplicaciones Multiplataforma).

Sistema de gestión de clientes y empleados con programación orientada a
objetos en Python y persistencia en una base de datos SQLite.

## Estructura

| Fichero | Contenido |
|---|---|
| `main.py` | Programa principal: menú de consola |
| `entrada.py` | Lectura segura de datos por teclado |
| `modelo.py` | Clases `Persona`, `Cliente` y `Empleado` (herencia y encapsulamiento, con validación de datos) |
| `puesto_empleado.py` | Enum `PuestoEmpleado` con los puestos posibles |
| `constantes.py` | Valores fijos: salario mínimo y rutas de la base de datos |
| `esquema.sql` | Script `CREATE TABLE` de las tablas y sus restricciones |
| `bd.py` | Conexión con SQLite y creación de las tablas |
| `repositorio.py` | Operaciones CRUD: insertar, obtener, actualizar y borrar clientes y empleados |
| `datos_prueba.py` | Vuelve a crear `usuarios.db` con registros de prueba |
| `busquedas.py` | Listados de todos los clientes o empleados y búsquedas filtradas: por ciudad, por puesto, por rango de salario y por nombre |
| `tests/` | Tests unitarios (`unittest`) del modelo, la base de datos, el CRUD y las búsquedas |
| `diagrama_clases.mmd` | Diagrama de clases en Mermaid (código fuente) |
| `diagrama_clases.png` | Diagrama de clases en imagen |

## Base de datos

Una tabla por clase: `Persona` guarda los datos comunes y `Cliente` y
`Empleado` los propios de cada uno. Su clave primaria (`dni`) es también
clave foránea hacia `Persona`, con borrado en cascada. Una misma persona
puede ser cliente y empleado a la vez.

La integridad se protege en dos niveles: las clases de Python validan los
datos antes de guardarlos y las tablas lo vuelven a comprobar con
restricciones `NOT NULL`, `UNIQUE`, `CHECK` y `FOREIGN KEY`. Todas las
consultas usan parámetros (`?`) y las operaciones que afectan a varias
tablas se hacen dentro de una transacción.

## Cómo ejecutarlo

Requiere Python 3.10 o superior. No necesita librerías externas.

```
python main.py
```

La primera vez se crea la base de datos `usuarios.db` junto al código.

Para empezar con datos de prueba (7 clientes y 6 empleados ficticios, uno
de ellos cliente y empleado a la vez):

```
python datos_prueba.py
```

Ojo: borra el contenido actual de `usuarios.db`.

## Tests

59 tests unitarios con `unittest` (incluido en Python). Usan una base de
datos temporal en memoria, así que no tocan `usuarios.db`:

```
python -m unittest
```

## Diagrama de clases

```mermaid
classDiagram
    class Persona {
        -str dni
        -str nombre
        -str primer_apellido
        -str | None segundo_apellido
        -int edad
        -str email
        -str telefono
        +#95;#95;init#95;#95;(dni, nombre, primer_apellido, segundo_apellido, edad, email, telefono)
        +dni() str
        +dni(valor: str)
        +nombre() str
        +nombre(valor: str)
        +primer_apellido() str
        +primer_apellido(valor: str)
        +segundo_apellido() str | None
        +segundo_apellido(valor: str | None)
        +edad() int
        +edad(valor: int)
        +email() str
        +email(valor: str)
        +telefono() str
        +telefono(valor: str)
        +#95;#95;str#95;#95;() str
    }

    class Cliente {
        -str ciudad_cliente
        -date fecha_alta_cliente
        +#95;#95;init#95;#95;(dni, nombre, primer_apellido, segundo_apellido, edad, email, telefono, ciudad_cliente, fecha_alta_cliente)
        +ciudad_cliente() str
        +ciudad_cliente(valor: str)
        +fecha_alta_cliente() date
        +fecha_alta_cliente(valor: date | None)
        +#95;#95;str#95;#95;() str
    }

    class Empleado {
        -float salario_empleado
        -PuestoEmpleado puesto_empleado
        +#95;#95;init#95;#95;(dni, nombre, primer_apellido, segundo_apellido, edad, email, telefono, salario_empleado, puesto_empleado)
        +salario_empleado() float
        +salario_empleado(valor: float)
        +puesto_empleado() PuestoEmpleado
        +puesto_empleado(valor: PuestoEmpleado)
        +#95;#95;str#95;#95;() str
    }

    class PuestoEmpleado {
        <<enumeration>>
        GERENTE
        ADMINISTRATIVO
        TECNICO
        OPERARIO
    }

    Persona <|-- Cliente
    Persona <|-- Empleado
    Empleado --> PuestoEmpleado : puesto_empleado
```
