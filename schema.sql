-- Esquema de base de datos: Sistema de Citas Médicas
-- Ejecutar una sola vez sobre la base de datos PostgreSQL indicada en DATABASE_URL

CREATE TABLE IF NOT EXISTS especialidades (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL UNIQUE,
    descripcion TEXT
);

CREATE TABLE IF NOT EXISTS medicos (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    apellido VARCHAR(100) NOT NULL,
    cedula_profesional VARCHAR(50),
    especialidad_id INTEGER REFERENCES especialidades(id) ON DELETE SET NULL,
    telefono VARCHAR(30),
    email VARCHAR(150)
);

CREATE TABLE IF NOT EXISTS horarios (
    id SERIAL PRIMARY KEY,
    medico_id INTEGER NOT NULL REFERENCES medicos(id) ON DELETE CASCADE,
    dia_semana VARCHAR(15) NOT NULL, -- Lunes, Martes, ...
    hora_inicio TIME NOT NULL,
    hora_fin TIME NOT NULL
);

CREATE TABLE IF NOT EXISTS pacientes (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    apellido VARCHAR(100) NOT NULL,
    fecha_nacimiento DATE,
    telefono VARCHAR(30),
    email VARCHAR(150),
    direccion VARCHAR(255),
    creado_en TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS citas (
    id SERIAL PRIMARY KEY,
    paciente_id INTEGER NOT NULL REFERENCES pacientes(id) ON DELETE CASCADE,
    medico_id INTEGER NOT NULL REFERENCES medicos(id) ON DELETE CASCADE,
    fecha DATE NOT NULL,
    hora TIME NOT NULL,
    motivo TEXT,
    estado VARCHAR(20) NOT NULL DEFAULT 'pendiente', -- pendiente, confirmada, cancelada, completada
    creada_en TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS cancelaciones (
    id SERIAL PRIMARY KEY,
    cita_id INTEGER NOT NULL REFERENCES citas(id) ON DELETE CASCADE UNIQUE,
    motivo TEXT,
    cancelada_en TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS historial_consultas (
    id SERIAL PRIMARY KEY,
    cita_id INTEGER NOT NULL REFERENCES citas(id) ON DELETE CASCADE,
    diagnostico TEXT,
    tratamiento TEXT,
    notas TEXT,
    fecha_consulta TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS notificaciones (
    id SERIAL PRIMARY KEY,
    cita_id INTEGER NOT NULL REFERENCES citas(id) ON DELETE CASCADE,
    tipo VARCHAR(30) NOT NULL, -- agendada, recordatorio, cancelada
    mensaje TEXT NOT NULL,
    enviada_en TIMESTAMP NOT NULL DEFAULT NOW(),
    leida BOOLEAN NOT NULL DEFAULT FALSE
);

-- Datos de ejemplo (opcional, útil para probar la app rápido)
INSERT INTO especialidades (nombre, descripcion) VALUES
    ('Medicina General', 'Consulta general y chequeos de rutina'),
    ('Pediatría', 'Atención médica infantil'),
    ('Cardiología', 'Enfermedades del corazón y sistema circulatorio'),
    ('Dermatología', 'Enfermedades de la piel')
ON CONFLICT (nombre) DO NOTHING;
