from flask import Blueprint, render_template
from db import query_all, query_one

reportes_bp = Blueprint("reportes", __name__, url_prefix="/reportes")


@reportes_bp.route("/")
def index():
    por_especialidad = query_all(
        """SELECT e.nombre AS etiqueta, COUNT(c.id) AS total
           FROM citas c
           JOIN medicos m ON m.id = c.medico_id
           JOIN especialidades e ON e.id = m.especialidad_id
           GROUP BY e.nombre
           ORDER BY total DESC;"""
    )
    por_medico = query_all(
        """SELECT (m.nombre || ' ' || m.apellido) AS etiqueta, COUNT(c.id) AS total
           FROM citas c
           JOIN medicos m ON m.id = c.medico_id
           GROUP BY m.nombre, m.apellido
           ORDER BY total DESC;"""
    )
    por_estado = query_all(
        """SELECT estado AS etiqueta, COUNT(id) AS total
           FROM citas
           GROUP BY estado
           ORDER BY total DESC;"""
    )
    resumen = query_one(
        """SELECT
             (SELECT COUNT(*) FROM citas) AS total_citas,
             (SELECT COUNT(*) FROM citas WHERE estado = 'cancelada') AS total_canceladas,
             (SELECT COUNT(*) FROM citas WHERE estado = 'completada') AS total_completadas,
             (SELECT COUNT(*) FROM pacientes) AS total_pacientes,
             (SELECT COUNT(*) FROM medicos) AS total_medicos;"""
    )

    def con_porcentaje(filas):
        maximo = max((f["total"] for f in filas), default=0) or 1
        return [{**f, "porcentaje": round(f["total"] * 100 / maximo)} for f in filas]

    return render_template(
        "reportes/index.html",
        resumen=resumen,
        por_especialidad=con_porcentaje(por_especialidad),
        por_medico=con_porcentaje(por_medico),
        por_estado=con_porcentaje(por_estado),
    )
