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

CREATE TABLE IF NOT EXISTS Cliente (
    dni TEXT PRIMARY KEY,
    ciudad_cliente TEXT NOT NULL,
    fecha_alta_cliente TEXT NOT NULL,
    CONSTRAINT chk_fecha_alta CHECK (date(fecha_alta_cliente) IS NOT NULL),
    FOREIGN KEY (dni) REFERENCES Persona(dni) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Empleado (
    dni TEXT PRIMARY KEY,
    salario_empleado REAL NOT NULL,
    puesto_empleado TEXT NOT NULL,
    CONSTRAINT chk_salario CHECK (typeof(salario_empleado) IN ('integer', 'real') AND salario_empleado >= {SALARIO_MINIMO}),
    CONSTRAINT chk_puesto CHECK (puesto_empleado IN ({PUESTOS})),
    FOREIGN KEY (dni) REFERENCES Persona(dni) ON DELETE CASCADE
);
