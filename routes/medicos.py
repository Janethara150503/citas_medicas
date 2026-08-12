from flask import Blueprint, render_template, request, redirect, url_for
from db import query_all, execute

medicos_bp = Blueprint("medicos", __name__, url_prefix="/medicos")


@medicos_bp.route("/")
def listar():
    medicos = query_all(
        """SELECT m.*, e.nombre AS especialidad_nombre
           FROM medicos m
           LEFT JOIN especialidades e ON e.id = m.especialidad_id
           ORDER BY m.apellido, m.nombre;"""
    )
    especialidades = query_all("SELECT * FROM especialidades ORDER BY nombre;")
    return render_template("medicos/index.html", medicos=medicos, especialidades=especialidades)


@medicos_bp.route("/agregar", methods=["POST"])
def agregar():
    nombre = request.form.get("nombre")
    apellido = request.form.get("apellido")
    cedula = request.form.get("cedula_profesional")
    especialidad_id = request.form.get("especialidad_id") or None
    telefono = request.form.get("telefono")
    email = request.form.get("email")
    execute(
        """INSERT INTO medicos (nombre, apellido, cedula_profesional, especialidad_id, telefono, email)
           VALUES (%s, %s, %s, %s, %s, %s);""",
        (nombre, apellido, cedula, especialidad_id, telefono, email),
    )
    return redirect(url_for("medicos.listar"))


@medicos_bp.route("/eliminar/<int:medico_id>", methods=["POST"])
def eliminar(medico_id):
    execute("DELETE FROM medicos WHERE id = %s;", (medico_id,))
    return redirect(url_for("medicos.listar"))
