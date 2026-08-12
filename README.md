# Sistema de Citas Médicas

Aplicación web construida con **Flask + PostgreSQL** (mismo stack que `gestor_gastos`),
pensada como proyecto de Ingeniería de Software.

## Módulos incluidos

| Módulo | Qué hace |
|---|---|
| Pacientes | Registro, búsqueda y eliminación de pacientes |
| Médicos | Registro de médicos, asociados a una especialidad |
| Especialidades | Catálogo de especialidades médicas |
| Horarios | Disponibilidad semanal de cada médico |
| Citas | Agendar, confirmar y cancelar citas; valida choques de horario |
| Cancelaciones | Se registran automáticamente al cancelar una cita (motivo + fecha) |
| Historial de consultas | Diagnóstico/tratamiento por cita; historial completo por paciente |
| Notificaciones | Se generan automáticamente al agendar/cancelar (simulan aviso al paciente) |
| Reportes | Citas por especialidad, por médico y por estado |

## Estructura del proyecto

```
citas_medicas/
├── app.py                # App principal, registra los blueprints y el dashboard
├── db.py                 # Conexión a PostgreSQL y helpers (query_all, query_one, execute)
├── schema.sql             # Script SQL para crear todas las tablas
├── requirements.txt
├── .env.example
├── routes/                # Un blueprint por módulo
│   ├── pacientes.py
│   ├── medicos.py
│   ├── especialidades.py
│   ├── horarios.py
│   ├── citas.py
│   ├── notificaciones.py
│   └── reportes.py
├── templates/              # Vistas Jinja2, organizadas por módulo
└── static/style.css
```

## Cómo correrlo localmente

1. Crea una base de datos PostgreSQL (puede ser local, o gratis en [Render](https://render.com) / [Supabase](https://supabase.com), igual que en `gestor_gastos`).

2. Copia `.env.example` a `.env` y coloca tu cadena de conexión:
   ```
   DATABASE_URL=postgresql://usuario:password@host:puerto/nombre_basededatos
   ```

3. Instala las dependencias:
   ```bash
   python -m venv venv
   source venv/bin/activate        # En Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

4. Crea las tablas ejecutando `schema.sql` contra tu base de datos, por ejemplo:
   ```bash
   psql "$DATABASE_URL" -f schema.sql
   ```
   (o pega el contenido de `schema.sql` en el editor SQL de Render/Supabase).

5. Corre la app:
   ```bash
   python app.py
   ```
   Abre [http://localhost:8000](http://localhost:8000)

## Flujo típico de uso

1. Registra **especialidades** → luego **médicos** (se les asigna una especialidad) → luego **pacientes**.
2. Registra el **horario** de cada médico (día y rango de hora).
3. En **Citas**, agenda una cita eligiendo paciente, médico, fecha y hora.
   - El sistema no deja agendar dos citas activas para el mismo médico en la misma fecha/hora.
   - Al agendar y al cancelar se crea automáticamente una **notificación**.
4. Puedes **confirmar** una cita pendiente, o **cancelar** (se pide motivo y queda guardado en `cancelaciones`).
5. Desde "Atender" en una cita, se registra el **diagnóstico/tratamiento** — esto la marca como `completada`
   y queda en el historial del paciente.
6. **Reportes** muestra conteos de citas por especialidad, médico y estado.

## Posibles extensiones (para el curso)

- Autenticación con roles (recepcionista, médico, administrador).
- Recordatorios reales por correo (usando `smtplib` o un servicio como SendGrid).
- Paginación en listados largos.
- Editar registros (hoy solo se permite agregar/eliminar, como en el ejemplo original).
- Exportar reportes a PDF/Excel.
