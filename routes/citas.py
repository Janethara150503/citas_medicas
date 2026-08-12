from flask import Blueprint, render_template, request, redirect, url_for
from db import query_all, query_one, execute

citas_bp = Blueprint("citas", __name__, url_prefix="/citas")

DIAS_SEMANA = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]


@citas_bp.route("/")
def listar():
    estado_filtro = request.args.get("estado") or None
    if estado_filtro:
        citas = query_all(
            """SELECT c.*, p.nombre AS paciente_nombre, p.apellido AS paciente_apellido,
                      m.nombre AS medico_nombre, m.apellido AS medico_apellido
               FROM citas c
               JOIN pacientes p ON p.id = c.paciente_id
               JOIN medicos m ON m.id = c.medico_id
               WHERE c.estado = %s
               ORDER BY c.fecha DESC, c.hora DESC;""",
            (estado_filtro,),
        )
    else:
        citas = query_all(
            """SELECT c.*, p.nombre AS paciente_nombre, p.apellido AS paciente_apellido,
                      m.nombre AS medico_nombre, m.apellido AS medico_apellido
               FROM citas c
               JOIN pacientes p ON p.id = c.paciente_id
               JOIN medicos m ON m.id = c.medico_id
               ORDER BY c.fecha DESC, c.hora DESC;"""
        )
    pacientes = query_all("SELECT id, nombre, apellido FROM pacientes ORDER BY apellido, nombre;")
    medicos = query_all("SELECT id, nombre, apellido FROM medicos ORDER BY apellido, nombre;")
    return render_template(
        "citas/index.html",
        citas=citas,
        pacientes=pacientes,
        medicos=medicos,
        estado_filtro=estado_filtro,
    )


@citas_bp.route("/agendar", methods=["POST"])
def agendar():
    paciente_id = request.form.get("paciente_id")
    medico_id = request.form.get("medico_id")
    fecha = request.form.get("fecha")
    hora = request.form.get("hora")
    motivo = request.form.get("motivo")

    # Validar que no exista ya una cita activa para ese médico en esa fecha/hora
    choque = query_one(
        """SELECT id FROM citas
           WHERE medico_id = %s AND fecha = %s AND hora = %s
             AND estado IN ('pendiente', 'confirmada');""",
        (medico_id, fecha, hora),
    )
    if choque:
        citas = query_all(
            """SELECT c.*, p.nombre AS paciente_nombre, p.apellido AS paciente_apellido,
                      m.nombre AS medico_nombre, m.apellido AS medico_apellido
               FROM citas c JOIN pacientes p ON p.id = c.paciente_id
               JOIN medicos m ON m.id = c.medico_id
               ORDER BY c.fecha DESC, c.hora DESC;"""
        )
        pacientes = query_all("SELECT id, nombre, apellido FROM pacientes ORDER BY apellido, nombre;")
        medicos = query_all("SELECT id, nombre, apellido FROM medicos ORDER BY apellido, nombre;")
        return render_template(
            "citas/index.html",
            citas=citas,
            pacientes=pacientes,
            medicos=medicos,
            estado_filtro=None,
            error="Ese médico ya tiene una cita agendada en esa fecha y hora.",
        )

    nueva = query_one(
        """INSERT INTO citas (paciente_id, medico_id, fecha, hora, motivo, estado)
           VALUES (%s, %s, %s, %s, %s, 'pendiente') RETURNING id;""",
        (paciente_id, medico_id, fecha, hora, motivo),
    )
    execute(
        """INSERT INTO notificaciones (cita_id, tipo, mensaje)
           VALUES (%s, 'agendada', %s);""",
        (nueva["id"], f"Cita agendada para el {fecha} a las {hora}."),
    )
    return redirect(url_for("citas.listar"))


@citas_bp.route("/<int:cita_id>/confirmar", methods=["POST"])
def confirmar(cita_id):
    execute("UPDATE citas SET estado = 'confirmada' WHERE id = %s;", (cita_id,))
    return redirect(url_for("citas.listar"))


@citas_bp.route("/<int:cita_id>/cancelar", methods=["POST"])
def cancelar(cita_id):
    motivo = request.form.get("motivo")
    execute("UPDATE citas SET estado = 'cancelada' WHERE id = %s;", (cita_id,))
    execute(
        "INSERT INTO cancelaciones (cita_id, motivo) VALUES (%s, %s);",
        (cita_id, motivo),
    )
    execute(
        """INSERT INTO notificaciones (cita_id, tipo, mensaje)
           VALUES (%s, 'cancelada', %s);""",
        (cita_id, f"Cita cancelada. Motivo: {motivo or 'no especificado'}."),
    )
    return redirect(url_for("citas.listar"))


@citas_bp.route("/<int:cita_id>/historial", methods=["GET", "POST"])
def historial(cita_id):
    cita = query_one(
        """SELECT c.*, p.nombre AS paciente_nombre, p.apellido AS paciente_apellido,
                  m.nombre AS medico_nombre, m.apellido AS medico_apellido
           FROM citas c JOIN pacientes p ON p.id = c.paciente_id
           JOIN medicos m ON m.id = c.medico_id
           WHERE c.id = %s;""",
        (cita_id,),
    )
    if request.method == "POST":
        diagnostico = request.form.get("diagnostico")
        tratamiento = request.form.get("tratamiento")
        notas = request.form.get("notas")
        execute(
            """INSERT INTO historial_consultas (cita_id, diagnostico, tratamiento, notas)
               VALUES (%s, %s, %s, %s);""",
            (cita_id, diagnostico, tratamiento, notas),
        )
        execute("UPDATE citas SET estado = 'completada' WHERE id = %s;", (cita_id,))
        return redirect(url_for("citas.listar"))

    registros = query_all(
        "SELECT * FROM historial_consultas WHERE cita_id = %s ORDER BY fecha_consulta DESC;",
        (cita_id,),
    )
    return render_template("citas/historial.html", cita=cita, registros=registros)


@citas_bp.route("/historial-paciente/<int:paciente_id>")
def historial_paciente(paciente_id):
    paciente = query_one("SELECT * FROM pacientes WHERE id = %s;", (paciente_id,))
    registros = query_all(
        """SELECT hc.*, c.fecha AS fecha_cita, c.hora AS hora_cita,
                  m.nombre AS medico_nombre, m.apellido AS medico_apellido
           FROM historial_consultas hc
           JOIN citas c ON c.id = hc.cita_id
           JOIN medicos m ON m.id = c.medico_id
           WHERE c.paciente_id = %s
           ORDER BY hc.fecha_consulta DESC;""",
        (paciente_id,),
    )
    return render_template(
        "citas/historial_paciente.html", paciente=paciente, registros=registros
    )
