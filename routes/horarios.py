from flask import Blueprint, render_template, request, redirect, url_for
from db import query_all, execute

horarios_bp = Blueprint("horarios", __name__, url_prefix="/horarios")

DIAS_SEMANA = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]


@horarios_bp.route("/")
def listar():
    horarios = query_all(
        """SELECT h.*, m.nombre AS medico_nombre, m.apellido AS medico_apellido
           FROM horarios h
           JOIN medicos m ON m.id = h.medico_id
           ORDER BY m.apellido, h.dia_semana, h.hora_inicio;"""
    )
    medicos = query_all("SELECT id, nombre, apellido FROM medicos ORDER BY apellido, nombre;")
    return render_template(
        "horarios/index.html", horarios=horarios, medicos=medicos, dias=DIAS_SEMANA
    )


@horarios_bp.route("/agregar", methods=["POST"])
def agregar():
    medico_id = request.form.get("medico_id")
    dia_semana = request.form.get("dia_semana")
    hora_inicio = request.form.get("hora_inicio")
    hora_fin = request.form.get("hora_fin")
    execute(
        """INSERT INTO horarios (medico_id, dia_semana, hora_inicio, hora_fin)
           VALUES (%s, %s, %s, %s);""",
        (medico_id, dia_semana, hora_inicio, hora_fin),
    )
    return redirect(url_for("horarios.listar"))


@horarios_bp.route("/eliminar/<int:horario_id>", methods=["POST"])
def eliminar(horario_id):
    execute("DELETE FROM horarios WHERE id = %s;", (horario_id,))
    return redirect(url_for("horarios.listar"))
