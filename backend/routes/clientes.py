"""Directorio de clientes para el personal (pedidos, ventas, facturación y soporte)."""
from flask import Blueprint, jsonify, request

from db import ErrorNegocio, conexion
from seguridad import requiere_modulo

bp = Blueprint('clientes', __name__, url_prefix='/api/clientes')


@bp.get('')
@requiere_modulo('pedidos', 'ventas', 'facturacion', 'soporte', 'usuarios')
def lista():
    q = request.args.get('q', '')
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("""SELECT c.*, u.estado, COUNT(p.id_pedido) AS pedidos,
                              COALESCE(SUM(CASE WHEN p.estado_pedido = 'Entregado' THEN p.total END),0) AS comprado,
                              MAX(p.fecha_pedido) AS ultimo_pedido
                       FROM clientes c JOIN usuarios u ON u.id_usuario = c.id_usuario
                       LEFT JOIN pedidos p ON p.id_cliente = c.id_cliente
                       WHERE CONCAT(c.nombre,' ',c.apellidos,' ',c.correo_electronico) LIKE %s
                       GROUP BY c.id_cliente ORDER BY comprado DESC""", ('%' + q + '%',))
        return jsonify({'exito': True, 'clientes': cur.fetchall()})


@bp.get('/<int:id_cliente>')
@requiere_modulo('pedidos', 'ventas', 'facturacion', 'soporte', 'usuarios')
def detalle(id_cliente):
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM clientes WHERE id_cliente = %s", (id_cliente,))
        cliente = cur.fetchone()
        if not cliente:
            raise ErrorNegocio('El cliente no existe', 404)
        cur.execute("""SELECT id_pedido, numero_pedido, fecha_pedido, total, estado_pedido FROM pedidos
                       WHERE id_cliente = %s ORDER BY fecha_pedido DESC""", (id_cliente,))
        cliente['pedidos'] = cur.fetchall()
    return jsonify({'exito': True, 'cliente': cliente})
