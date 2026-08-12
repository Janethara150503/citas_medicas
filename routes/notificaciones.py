from flask import Blueprint, render_template, redirect, url_for
from db import query_all, execute

notificaciones_bp = Blueprint("notificaciones", __name__, url_prefix="/notificaciones")


@notificaciones_bp.route("/")
def listar():
    notificaciones = query_all(
        """SELECT n.*, c.fecha AS cita_fecha, c.hora AS cita_hora,
                  p.nombre AS paciente_nombre, p.apellido AS paciente_apellido
           FROM notificaciones n
           JOIN citas c ON c.id = n.cita_id
           JOIN pacientes p ON p.id = c.paciente_id
           ORDER BY n.enviada_en DESC;"""
    )
    return render_template("notificaciones/index.html", notificaciones=notificaciones)


@notificaciones_bp.route("/<int:notificacion_id>/marcar-leida", methods=["POST"])
def marcar_leida(notificacion_id):
    execute("UPDATE notificaciones SET leida = TRUE WHERE id = %s;", (notificacion_id,))
    return redirect(url_for("notificaciones.listar"))
