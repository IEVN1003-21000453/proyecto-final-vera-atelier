"""Control de ventas: entregar pedidos terminados y resumen de ventas (Administrador y Ventas)."""
from flask import Blueprint, g, jsonify, request

from db import ErrorNegocio, conexion, datos_json
from inventario import mover_pt
from routes._comun import filtro_fechas, solo_perfiles
from seguridad import requiere_modulo

bp = Blueprint('ventas', __name__, url_prefix='/api/ventas')


@bp.get('')
@requiere_modulo('ventas', 'facturacion')
def lista():
    condiciones, parametros = ['1=1'], []
    filtro_fechas(request.args, 'v.fecha_venta', condiciones, parametros)
    if request.args.get('metodo_pago'):
        condiciones.append('v.metodo_pago = %s'); parametros.append(request.args['metodo_pago'])
    if request.args.get('sin_factura') == '1':
        condiciones.append("NOT EXISTS (SELECT 1 FROM facturas f2 WHERE f2.id_venta = v.id_venta AND f2.estado_factura = 'Emitida')")
    where = ' AND '.join(condiciones)
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(f"""SELECT v.*, p.numero_pedido, p.metodo_entrega, CONCAT(c.nombre,' ',c.apellidos) AS cliente,
                               CONCAT(u.nombre,' ',u.apellidos) AS vendedor, f.id_factura, f.folio AS folio_factura,
                               (SELECT SUM(cantidad) FROM pedido_detalles d WHERE d.id_pedido = p.id_pedido) AS piezas
                        FROM ventas v JOIN pedidos p ON p.id_pedido = v.id_pedido
                        JOIN clientes c ON c.id_cliente = p.id_cliente
                        LEFT JOIN usuarios u ON u.id_usuario = v.id_usuario
                        LEFT JOIN facturas f ON f.id_venta = v.id_venta AND f.estado_factura = 'Emitida'
                        WHERE {where} ORDER BY v.fecha_venta DESC""", parametros)
        ventas = cur.fetchall()
        validas = [v for v in ventas if v['estado_pago'] != 'Cancelada']
        total = round(sum(float(v['total_venta']) for v in validas), 2)
        cur.execute(f"""SELECT v.metodo_pago, COUNT(*) AS ventas, SUM(v.total_venta) AS total FROM ventas v
                        WHERE {where} AND v.estado_pago <> 'Cancelada' GROUP BY v.metodo_pago""", parametros)
        por_metodo = cur.fetchall()
        cur.execute(f"""SELECT d.nombre_producto, SUM(d.cantidad) AS piezas, SUM(d.subtotal) AS total
                        FROM ventas v JOIN pedido_detalles d ON d.id_pedido = v.id_pedido
                        WHERE {where} AND v.estado_pago <> 'Cancelada'
                        GROUP BY d.nombre_producto ORDER BY total DESC""", parametros)
        por_producto = cur.fetchall()
        cur.execute(f"""SELECT DATE(v.fecha_venta) AS fecha, COUNT(*) AS ventas, SUM(v.total_venta) AS total FROM ventas v
                        WHERE {where} AND v.estado_pago <> 'Cancelada' GROUP BY DATE(v.fecha_venta) ORDER BY fecha""",
                    parametros)
        por_dia = cur.fetchall()
    return jsonify({'exito': True, 'ventas': ventas,
                    'resumen': {'total': total, 'ventas': len(validas),
                                'ticket_promedio': round(total / len(validas), 2) if validas else 0,
                                'por_metodo': por_metodo, 'por_producto': por_producto, 'por_dia': por_dia}})


@bp.post('')
@requiere_modulo('ventas', 'pedidos')
def registrar():
    """Entrega de un pedido terminado: descuenta producto terminado y registra la venta."""
    solo_perfiles('Ventas')
    d = datos_json(request, ('id_pedido', 'metodo_pago'))
    if d['metodo_pago'] not in ('Efectivo', 'Tarjeta', 'Transferencia'):
        raise ErrorNegocio('Método de pago no válido')
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM pedidos WHERE id_pedido = %s FOR UPDATE", (d['id_pedido'],))
        p = cur.fetchone()
        if not p:
            raise ErrorNegocio('El pedido no existe', 404)
        if p['estado_pedido'] != 'Terminado':
            raise ErrorNegocio(f"El pedido está «{p['estado_pedido']}». Solo se entregan pedidos terminados.", 409)
        cur.execute("SELECT id_producto, cantidad FROM pedido_detalles WHERE id_pedido = %s", (d['id_pedido'],))
        for r in cur.fetchall():
            mover_pt(cur, r['id_producto'], 'Salida', 'Venta', r['cantidad'], g.usuario['id_usuario'], id_pedido=p['id_pedido'])
        cur.execute("""INSERT INTO ventas (id_pedido, id_usuario, total_venta, metodo_pago, estado_pago)
                       VALUES (%s,%s,%s,%s,'Pagada')""", (p['id_pedido'], g.usuario['id_usuario'], p['total'], d['metodo_pago']))
        id_venta = cur.lastrowid
        cur.execute("UPDATE pedidos SET estado_pedido = 'Entregado' WHERE id_pedido = %s", (p['id_pedido'],))
        conn.commit()
    return jsonify({'exito': True, 'mensaje': f"Pedido {p['numero_pedido']} entregado y venta registrada",
                    'id_venta': id_venta}), 201
