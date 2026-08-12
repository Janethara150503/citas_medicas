from flask import Flask, render_template
from db import query_all, query_one

from routes.pacientes import pacientes_bp
from routes.medicos import medicos_bp
from routes.especialidades import especialidades_bp
from routes.horarios import horarios_bp
from routes.citas import citas_bp
from routes.notificaciones import notificaciones_bp
from routes.reportes import reportes_bp

app = Flask(__name__)

app.register_blueprint(pacientes_bp)
app.register_blueprint(medicos_bp)
app.register_blueprint(especialidades_bp)
app.register_blueprint(horarios_bp)
app.register_blueprint(citas_bp)
app.register_blueprint(notificaciones_bp)
app.register_blueprint(reportes_bp)


@app.route("/")
def index():
    resumen = query_one(
        """SELECT
             (SELECT COUNT(*) FROM citas WHERE fecha = CURRENT_DATE) AS citas_hoy,
             (SELECT COUNT(*) FROM citas WHERE estado = 'pendiente') AS citas_pendientes,
             (SELECT COUNT(*) FROM pacientes) AS total_pacientes,
             (SELECT COUNT(*) FROM medicos) AS total_medicos;"""
    )
    proximas_citas = query_all(
        """SELECT c.*, p.nombre AS paciente_nombre, p.apellido AS paciente_apellido,
                  m.nombre AS medico_nombre, m.apellido AS medico_apellido
           FROM citas c
           JOIN pacientes p ON p.id = c.paciente_id
           JOIN medicos m ON m.id = c.medico_id
           WHERE c.fecha >= CURRENT_DATE AND c.estado IN ('pendiente', 'confirmada')
           ORDER BY c.fecha, c.hora
           LIMIT 8;"""
    )
    return render_template("index.html", resumen=resumen, proximas_citas=proximas_citas)


if __name__ == "__main__":
    app.run(debug=True, port=8000)
