from flask import Blueprint, render_template, request, redirect, url_for
from db import query_all, execute

especialidades_bp = Blueprint("especialidades", __name__, url_prefix="/especialidades")


@especialidades_bp.route("/")
def listar():
    especialidades = query_all("SELECT * FROM especialidades ORDER BY nombre;")
    return render_template("especialidades/index.html", especialidades=especialidades)


@especialidades_bp.route("/agregar", methods=["POST"])
def agregar():
    nombre = request.form.get("nombre")
    descripcion = request.form.get("descripcion")
    execute(
        "INSERT INTO especialidades (nombre, descripcion) VALUES (%s, %s);",
        (nombre, descripcion),
    )
    return redirect(url_for("especialidades.listar"))


@especialidades_bp.route("/eliminar/<int:especialidad_id>", methods=["POST"])
def eliminar(especialidad_id):
    execute("DELETE FROM especialidades WHERE id = %s;", (especialidad_id,))
    return redirect(url_for("especialidades.listar"))
