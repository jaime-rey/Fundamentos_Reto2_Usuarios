-- Esquema de la base de datos del sistema de usuarios (SQLite).
-- Una tabla por clase: Persona guarda los datos comunes; Cliente y Empleado,
-- los propios. Su dni es a la vez clave primaria y clave foránea hacia
-- Persona, con borrado en cascada.
--
-- {SALARIO_MINIMO} y {PUESTOS} son marcas: bd.crear_tablas las sustituye por
-- los valores de constantes.py y del enum PuestoEmpleado antes de ejecutar.

CREATE TABLE IF NOT EXISTS Persona (
    dni TEXT PRIMARY KEY,
    nombre TEXT NOT NULL,
    primer_apellido TEXT NOT NULL,
    segundo_apellido TEXT,
    edad INTEGER NOT NULL,
    email TEXT NOT NULL UNIQUE,
    telefono TEXT NOT NULL,
    CONSTRAINT chk_edad CHECK (edad BETWEEN 0 AND 150),
    CONSTRAINT chk_email CHECK (email LIKE '%_@_%._%')
);

-- Una persona puede estar a la vez en Cliente y en Empleado
CREATE TABLE IF NOT EXISTS Cliente (
    dni TEXT PRIMARY KEY,
    ciudad_cliente TEXT NOT NULL,
    fecha_alta_cliente TEXT NOT NULL,
    -- date() devuelve NULL si el texto no es una fecha AAAA-MM-DD
    CONSTRAINT chk_fecha_alta CHECK (date(fecha_alta_cliente) IS NOT NULL),
    FOREIGN KEY (dni) REFERENCES Persona(dni) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Empleado (
    dni TEXT PRIMARY KEY,
    salario_empleado REAL NOT NULL,
    puesto_empleado TEXT NOT NULL,
    -- typeof() evita que se cuele un texto (en SQLite un texto es > que un número)
    CONSTRAINT chk_salario CHECK (typeof(salario_empleado) IN ('integer', 'real') AND salario_empleado >= {SALARIO_MINIMO}),
    CONSTRAINT chk_puesto CHECK (puesto_empleado IN ({PUESTOS})),
    FOREIGN KEY (dni) REFERENCES Persona(dni) ON DELETE CASCADE
);
