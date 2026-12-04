"""Catálogo público del sitio web (no requiere sesión)."""
from flask import Blueprint, jsonify, request

from db import ErrorNegocio, conexion
from routes._comun import pt_disponible

bp = Blueprint('catalogo', __name__, url_prefix='/api/catalogo')


@bp.get('')
def lista():
    condiciones, parametros = ['1=1'], []
    if request.args.get('categoria'):
        condiciones.append('categoria = %s')
        parametros.append(request.args['categoria'])
    if request.args.get('q'):
        condiciones.append('(nombre_producto LIKE %s OR color LIKE %s OR descripcion LIKE %s)')
        parametros += ['%' + request.args['q'] + '%'] * 3
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(f"SELECT * FROM vw_catalogo WHERE {' AND '.join(condiciones)} "
                    "ORDER BY destacado DESC, categoria, nombre_producto, color", parametros)
        productos = cur.fetchall()
        cur.execute("SELECT DISTINCT categoria FROM productos WHERE estado = 1 ORDER BY categoria")
        categorias = [f['categoria'] for f in cur.fetchall()]
    return jsonify({'exito': True, 'productos': productos, 'categorias': categorias})


@bp.get('/<int:id_producto>')
def detalle(id_producto):
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM vw_catalogo WHERE id_producto = %s", (id_producto,))
        producto = cur.fetchone()
        if not producto:
            raise ErrorNegocio('El producto no existe o ya no está disponible', 404)
        producto['disponible_inmediato'] = pt_disponible(cur, id_producto)
        cur.execute("""SELECT id_producto, color, imagen FROM productos
                       WHERE estado = 1 AND nombre_producto = %s ORDER BY id_producto""",
                    (producto['nombre_producto'],))
        producto['variantes'] = cur.fetchall()
        cur.execute("""SELECT * FROM vw_catalogo WHERE nombre_producto <> %s
                       ORDER BY categoria = %s DESC, destacado DESC, id_producto""",
                    (producto['nombre_producto'], producto['categoria']))
        relacionados, vistos = [], set()
        for r in cur.fetchall():          # uno por arreglo (no repetir el mismo en otro color)
            if r['nombre_producto'] not in vistos and len(relacionados) < 4:
                vistos.add(r['nombre_producto']); relacionados.append(r)
    return jsonify({'exito': True, 'producto': producto, 'relacionados': relacionados})
