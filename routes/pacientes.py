from flask import Blueprint, render_template, request, redirect, url_for
from db import query_all, execute

pacientes_bp = Blueprint("pacientes", __name__, url_prefix="/pacientes")


@pacientes_bp.route("/")
def listar():
    busqueda = request.args.get("q") or None
    if busqueda:
        pacientes = query_all(
            """SELECT * FROM pacientes
               WHERE nombre ILIKE %s OR apellido ILIKE %s OR email ILIKE %s
               ORDER BY apellido, nombre;""",
            (f"%{busqueda}%", f"%{busqueda}%", f"%{busqueda}%"),
        )
    else:
        pacientes = query_all("SELECT * FROM pacientes ORDER BY apellido, nombre;")
    return render_template("pacientes/index.html", pacientes=pacientes, busqueda=busqueda)


@pacientes_bp.route("/agregar", methods=["POST"])
def agregar():
    nombre = request.form.get("nombre")
    apellido = request.form.get("apellido")
    fecha_nacimiento = request.form.get("fecha_nacimiento") or None
    telefono = request.form.get("telefono")
    email = request.form.get("email")
    direccion = request.form.get("direccion")
    execute(
        """INSERT INTO pacientes (nombre, apellido, fecha_nacimiento, telefono, email, direccion)
           VALUES (%s, %s, %s, %s, %s, %s);""",
        (nombre, apellido, fecha_nacimiento, telefono, email, direccion),
    )
    return redirect(url_for("pacientes.listar"))


@pacientes_bp.route("/eliminar/<int:paciente_id>", methods=["POST"])
def eliminar(paciente_id):
    execute("DELETE FROM pacientes WHERE id = %s;", (paciente_id,))
    return redirect(url_for("pacientes.listar"))
