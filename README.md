# Sistema de Usuarios y Base de Datos

Reto 2 del módulo *Fundamentos de la Programación* (Técnico Superior en
Desarrollo de Aplicaciones Multiplataforma).

Sistema de gestión de clientes y empleados con programación orientada a
objetos en Python y persistencia en una base de datos SQLite.

> **Estado:** en desarrollo. Terminados el modelo de clases y el diagrama de clases.

## Estructura

| Fichero | Contenido |
|---|---|
| `modelo.py` | Clases `Persona`, `Cliente` y `Empleado` (herencia y encapsulamiento) |
| `puesto_empleado.py` | Enum `PuestoEmpleado` con los puestos posibles |
| `constantes.py` | Valores fijos de la aplicación |
| `diagrama_clases.mmd` | Diagrama de clases en Mermaid (código fuente) |
| `diagrama_clases.png` | Diagrama de clases en imagen |

## Diagrama de clases

```mermaid
classDiagram
    class Persona {
        -str dni
        -str nombre
        -str primer_apellido
        -str segundo_apellido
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
        +segundo_apellido() str
        +segundo_apellido(valor: str)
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

## Requisitos

Python 3.10 o superior. No necesita librerías externas.
