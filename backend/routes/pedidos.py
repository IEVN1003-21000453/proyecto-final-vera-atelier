"""Control de pedidos (Ventas y Atención al Cliente; el Administrador ve todo)."""
from flask import Blueprint, g, jsonify, request

from db import ErrorNegocio, conexion, datos_json
from inventario import mover_mp
from routes._comun import detalle_pedido, fecha, filtro_fechas, solo_perfiles, texto
from seguridad import requiere_modulo

bp = Blueprint('pedidos', __name__, url_prefix='/api/pedidos')


@bp.get('')
@requiere_modulo('pedidos', 'produccion', 'ventas')
def lista():
    condiciones, parametros = ['1=1'], []
    if request.args.get('estado'):
        condiciones.append('p.estado_pedido = %s'); parametros.append(request.args['estado'])
    if request.args.get('q'):
        condiciones.append("(p.numero_pedido LIKE %s OR CONCAT(c.nombre,' ',c.apellidos) LIKE %s)")
        parametros += ['%' + request.args['q'] + '%'] * 2
    filtro_fechas(request.args, 'p.fecha_pedido', condiciones, parametros)
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(f"""SELECT p.id_pedido, p.numero_pedido, p.fecha_pedido, p.fecha_entrega, p.metodo_entrega, p.total,
                               p.estado_pedido, CONCAT(c.nombre,' ',c.apellidos) AS cliente, c.telefono,
                               (SELECT SUM(cantidad) FROM pedido_detalles d WHERE d.id_pedido = p.id_pedido) AS piezas,
                               (SELECT GROUP_CONCAT(nombre_producto SEPARATOR ', ') FROM pedido_detalles d
                                 WHERE d.id_pedido = p.id_pedido) AS productos,
                               v.id_venta, f.folio AS folio_factura
                        FROM pedidos p JOIN clientes c ON c.id_cliente = p.id_cliente
                        LEFT JOIN ventas v ON v.id_pedido = p.id_pedido
                        LEFT JOIN facturas f ON f.id_venta = v.id_venta AND f.estado_factura = 'Emitida'
                        WHERE {' AND '.join(condiciones)} ORDER BY p.fecha_pedido DESC""", parametros)
        pedidos = cur.fetchall()
        cur.execute("SELECT estado_pedido, COUNT(*) AS n FROM pedidos GROUP BY estado_pedido")
        conteo = {f['estado_pedido']: f['n'] for f in cur.fetchall()}
    return jsonify({'exito': True, 'pedidos': pedidos, 'conteo': conteo})


@bp.get('/<int:id_pedido>')
@requiere_modulo('pedidos', 'produccion', 'ventas', 'facturacion', 'soporte')
def detalle(id_pedido):
    with conexion() as conn:
        return jsonify({'exito': True, 'pedido': detalle_pedido(conn.cursor(dictionary=True), id_pedido)})


@bp.put('/<int:id_pedido>')
@requiere_modulo('pedidos')
def actualizar(id_pedido):
    """Atención/Ventas pueden ajustar fecha de entrega, dirección u observaciones."""
    d = datos_json(request)
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT estado_pedido FROM pedidos WHERE id_pedido = %s", (id_pedido,))
        p = cur.fetchone()
        if not p:
            raise ErrorNegocio('El pedido no existe', 404)
        if p['estado_pedido'] in ('Entregado', 'Cancelado'):
            raise ErrorNegocio('El pedido ya está cerrado')
        cur.execute("""UPDATE pedidos SET fecha_entrega = COALESCE(%s, fecha_entrega),
                              direccion_entrega = COALESCE(%s, direccion_entrega), observaciones = %s
                       WHERE id_pedido = %s""",
                    (fecha(d.get('fecha_entrega'), 'entrega'), texto(d.get('direccion_entrega'), 'dirección', 255, False),
                     texto(d.get('observaciones'), 'observaciones', 1000, False), id_pedido))
        conn.commit()
        pedido = detalle_pedido(cur, id_pedido)
    return jsonify({'exito': True, 'mensaje': 'Pedido actualizado', 'pedido': pedido})


@bp.post('/<int:id_pedido>/cancelar')
@requiere_modulo('pedidos')
def cancelar(id_pedido):
    """Cancela un pedido no entregado. La materia prima surtida que siga en Corte regresa al almacén."""
    solo_perfiles('Ventas', 'Atencion')
    motivo = texto((request.get_json(silent=True) or {}).get('motivo'), 'motivo', 500, False)
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT numero_pedido, estado_pedido, observaciones FROM pedidos WHERE id_pedido = %s FOR UPDATE",
                    (id_pedido,))
        p = cur.fetchone()
        if not p:
            raise ErrorNegocio('El pedido no existe', 404)
        if p['estado_pedido'] in ('Entregado', 'Cancelado'):
            raise ErrorNegocio(f"El pedido ya está {p['estado_pedido'].lower()}", 409)
        cur.execute("""SELECT pr.id_produccion, pr.cantidad, pr.materia_prima_surtida, pr.departamento_actual, pr.estado,
                              d.id_producto
                       FROM produccion pr JOIN pedido_detalles d ON d.id_detalle_pedido = pr.id_detalle_pedido
                       WHERE pr.id_pedido = %s""", (id_pedido,))
        devoluciones = 0
        for orden in cur.fetchall():
            if orden['materia_prima_surtida'] and orden['estado'] == 'En proceso' and orden['departamento_actual'] == 'Corte':
                cur.execute("""SELECT rm.id_material, rm.cantidad FROM recetas r
                               JOIN receta_materiales rm ON rm.id_receta = r.id_receta WHERE r.id_producto = %s""",
                            (orden['id_producto'],))
                for m in cur.fetchall():
                    mover_mp(cur, m['id_material'], 'Entrada', 'Devolución', float(m['cantidad']) * orden['cantidad'],
                             g.usuario['id_usuario'], id_produccion=orden['id_produccion'],
                             observaciones=f"Cancelación del pedido {p['numero_pedido']}")
                    devoluciones += 1
            if orden['estado'] != 'Terminado':
                cur.execute("UPDATE produccion SET estado = 'Cancelado' WHERE id_produccion = %s", (orden['id_produccion'],))
        nota = (p['observaciones'] + '\n' if p['observaciones'] else '') + 'Cancelado por el taller' + (f': {motivo}' if motivo else '')
        cur.execute("UPDATE pedidos SET estado_pedido = 'Cancelado', observaciones = %s WHERE id_pedido = %s", (nota, id_pedido))
        conn.commit()
    extra = ' La materia prima que no se había usado regresó al almacén.' if devoluciones else ''
    return jsonify({'exito': True, 'mensaje': f"Pedido {p['numero_pedido']} cancelado.{extra}"})
