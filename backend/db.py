"""Conexión a MySQL y utilidades comunes de las rutas.

Uso típico en una ruta:
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT ...", (param,))
        conn.commit()          # solo si hubo cambios
Si ocurre un error dentro del bloque, se hace rollback y se cierra la conexión.
"""
from contextlib import contextmanager

import mysql.connector

from config import Config


class ErrorNegocio(Exception):
    """Error esperado (validación, permisos, stock). app.py lo convierte en JSON con su código HTTP."""

    def __init__(self, mensaje, status=400):
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.status = status


@contextmanager
def conexion():
    conn = mysql.connector.connect(**Config.DB)
    try:
        yield conn
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def datos_json(request, obligatorios=()):
    """Lee el JSON del cuerpo y valida que traiga los campos obligatorios."""
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        raise ErrorNegocio('Los datos enviados no son válidos')
    faltan = [c for c in obligatorios if datos.get(c) in (None, '')]
    if faltan:
        raise ErrorNegocio('Faltan datos obligatorios: ' + ', '.join(faltan))
    return datos


def siguiente_folio(cur, tabla, columna, prefijo):
    """Folio consecutivo: VA-0016, OC-0005, FAC-0004, SOP-0004."""
    cur.execute(f"SELECT {columna} AS f FROM {tabla} WHERE {columna} LIKE %s ORDER BY {columna} DESC LIMIT 1",
                (prefijo + '-%',))
    fila = cur.fetchone()
    numero = int(fila['f'].split('-')[-1]) + 1 if fila else 1
    return f"{prefijo}-{numero:04d}"
