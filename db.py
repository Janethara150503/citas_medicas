import os
import psycopg2
import psycopg2.extras
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.environ.get("DATABASE_URL")


def get_connection():
    """Abre una nueva conexión a PostgreSQL. Cada request abre/cierra la suya,
    igual que en el proyecto de ejemplo (gestor_gastos)."""
    return psycopg2.connect(DATABASE_URL)


def query_all(sql, params=None):
    """Ejecuta un SELECT y regresa todas las filas como diccionarios."""
    conn = get_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute(sql, params or ())
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def query_one(sql, params=None):
    """Ejecuta un SELECT y regresa una sola fila (o None)."""
    conn = get_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    cur.execute(sql, params or ())
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row


def execute(sql, params=None):
    """Ejecuta un INSERT/UPDATE/DELETE y hace commit."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(sql, params or ())
    conn.commit()
    cur.close()
    conn.close()
