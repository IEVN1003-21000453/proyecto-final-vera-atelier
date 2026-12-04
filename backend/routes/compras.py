"""Control de compras: registro de órdenes (Almacenista) y resumen de compras (Administrador)."""
from flask import Blueprint, g, jsonify, request

from db import ErrorNegocio, conexion, datos_json, siguiente_folio
from inventario import mover_mp
from routes._comun import fecha, filtro_fechas, hoy, numero, solo_perfiles, texto
from seguridad import requiere_modulo

bp = Blueprint('compras', __name__, url_prefix='/api/compras')


def _orden(cur, id_orden):
    cur.execute("""SELECT o.*, pr.nombre_empresa AS proveedor, pr.contacto, pr.telefono, pr.condiciones_pago,
                          CONCAT(u.nombre,' ',u.apellidos) AS registro
                   FROM ordenes_compra o JOIN proveedores pr ON pr.id_proveedor = o.id_proveedor
                   LEFT JOIN usuarios u ON u.id_usuario = o.id_usuario WHERE o.id_orden = %s""", (id_orden,))
    o = cur.fetchone()
    if not o:
        raise ErrorNegocio('La orden de compra no existe', 404)
    cur.execute("""SELECT d.*, m.nombre_material, m.unidad, m.existencias FROM detalle_orden_compra d
                   JOIN materias_primas m ON m.id_material = d.id_material WHERE d.id_orden = %s""", (id_orden,))
    o['detalles'] = cur.fetchall()
    return o


@bp.get('')
@requiere_modulo('compras')
def lista():
    condiciones, parametros = ['1=1'], []
    if request.args.get('estado'):
        condiciones.append('o.estado = %s'); parametros.append(request.args['estado'])
    if request.args.get('id_proveedor'):
        condiciones.append('o.id_proveedor = %s'); parametros.append(request.args['id_proveedor'])
    filtro_fechas(request.args, 'o.fecha_emision', condiciones, parametros)
    where = ' AND '.join(condiciones)
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(f"""SELECT o.*, pr.nombre_empresa AS proveedor,
                               (SELECT COUNT(*) FROM detalle_orden_compra d WHERE d.id_orden = o.id_orden) AS renglones
                        FROM ordenes_compra o JOIN proveedores pr ON pr.id_proveedor = o.id_proveedor
                        WHERE {where} ORDER BY o.fecha_emision DESC, o.id_orden DESC""", parametros)
        ordenes = cur.fetchall()
        cur.execute(f"""SELECT pr.nombre_empresa AS proveedor, COUNT(*) AS ordenes, SUM(o.total) AS total
                        FROM ordenes_compra o JOIN proveedores pr ON pr.id_proveedor = o.id_proveedor
                        WHERE {where} AND o.estado = 'Recibida' GROUP BY pr.id_proveedor ORDER BY total DESC""", parametros)
        por_proveedor = cur.fetchall()
        cur.execute(f"""SELECT LEFT(CAST(o.fecha_emision AS CHAR), 7) AS mes, SUM(o.total) AS total
                        FROM ordenes_compra o WHERE {where} AND o.estado = 'Recibida' GROUP BY mes ORDER BY mes""", parametros)
        por_mes = cur.fetchall()
        cur.execute(f"""SELECT m.categoria, SUM(d.subtotal) AS total FROM ordenes_compra o
                        JOIN detalle_orden_compra d ON d.id_orden = o.id_orden
                        JOIN materias_primas m ON m.id_material = d.id_material
                        WHERE {where} AND o.estado = 'Recibida' GROUP BY m.categoria ORDER BY total DESC""", parametros)
        por_categoria = cur.fetchall()
    recibidas = [o for o in ordenes if o['estado'] == 'Recibida']
    return jsonify({'exito': True, 'ordenes': ordenes, 'resumen': {
        'total_comprado': round(sum(float(o['total']) for o in recibidas), 2),
        'por_recibir': round(sum(float(o['total']) for o in ordenes if o['estado'] == 'Enviada'), 2),
        'ordenes': len(ordenes), 'recibidas': len(recibidas),
        'por_proveedor': por_proveedor, 'por_mes': por_mes, 'por_categoria': por_categoria}})


@bp.get('/<int:id_orden>')
@requiere_modulo('compras')
def detalle(id_orden):
    with conexion() as conn:
        return jsonify({'exito': True, 'orden': _orden(conn.cursor(dictionary=True), id_orden)})


@bp.post('')
@requiere_modulo('compras')
def crear():
    solo_perfiles('Almacenista')
    d = datos_json(request, ('id_proveedor', 'detalles'))
    if not isinstance(d['detalles'], list) or not d['detalles']:
        raise ErrorNegocio('Agrega al menos un material a la orden')
    entrega = fecha(d.get('fecha_entrega_estimada'), 'entrega estimada')
    if entrega and entrega < hoy():
        raise ErrorNegocio('La fecha de entrega estimada no puede ser anterior a hoy')
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT nombre_empresa FROM proveedores WHERE id_proveedor = %s AND estado = 1", (d['id_proveedor'],))
        if not cur.fetchone():
            raise ErrorNegocio('El proveedor no existe o está dado de baja')
        renglones, vistos = [], set()
        for r in d['detalles']:
            if r.get('id_material') in vistos:
                raise ErrorNegocio('Un material aparece dos veces en la orden')
            vistos.add(r.get('id_material'))
            cur.execute("SELECT nombre_material FROM materias_primas WHERE id_material = %s AND estado = 1", (r.get('id_material'),))
            if not cur.fetchone():
                raise ErrorNegocio('Uno de los materiales no existe')
            cantidad, precio = numero(r.get('cantidad'), 'cantidad', 0.01), numero(r.get('precio_unitario'), 'precio', 0)
            renglones.append((r['id_material'], cantidad, precio, round(cantidad * precio, 2)))
        folio = siguiente_folio(cur, 'ordenes_compra', 'folio', 'OC')
        total = round(sum(r[3] for r in renglones), 2)
        cur.execute("""INSERT INTO ordenes_compra (folio, id_proveedor, id_usuario, fecha_emision, fecha_entrega_estimada,
                                                   total, observaciones)
                       VALUES (%s,%s,%s,CURDATE(),%s,%s,%s)""",
                    (folio, d['id_proveedor'], g.usuario['id_usuario'], entrega, total,
                     texto(d.get('observaciones'), 'observaciones', 1000, False)))
        id_orden = cur.lastrowid
        cur.executemany("""INSERT INTO detalle_orden_compra (id_orden, id_material, cantidad, precio_unitario, subtotal)
                           VALUES (%s,%s,%s,%s,%s)""", [(id_orden,) + r for r in renglones])
        conn.commit()
    return jsonify({'exito': True, 'mensaje': f'Orden {folio} registrada por ${total:,.2f}', 'id_orden': id_orden}), 201


@bp.post('/<int:id_orden>/recibir')
@requiere_modulo('compras')
def recibir(id_orden):
    """La mercancía llegó: suma al inventario de materia prima y actualiza el precio unitario."""
    solo_perfiles('Almacenista')
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT folio, estado FROM ordenes_compra WHERE id_orden = %s FOR UPDATE", (id_orden,))
        o = cur.fetchone()
        if not o:
            raise ErrorNegocio('La orden de compra no existe', 404)
        if o['estado'] != 'Enviada':
            raise ErrorNegocio(f"La orden ya está {o['estado'].lower()}", 409)
        cur.execute("SELECT id_material, cantidad, precio_unitario FROM detalle_orden_compra WHERE id_orden = %s", (id_orden,))
        for r in cur.fetchall():
            mover_mp(cur, r['id_material'], 'Entrada', 'Compra', r['cantidad'], g.usuario['id_usuario'], id_orden=id_orden,
                     observaciones=f"Recepción {o['folio']}")
            cur.execute("UPDATE materias_primas SET precio_unitario = %s WHERE id_material = %s",
                        (r['precio_unitario'], r['id_material']))
        cur.execute("UPDATE ordenes_compra SET estado = 'Recibida', fecha_recepcion = NOW() WHERE id_orden = %s", (id_orden,))
        conn.commit()
    return jsonify({'exito': True, 'mensaje': f"Orden {o['folio']} recibida: el material ya está en el almacén"})


@bp.post('/<int:id_orden>/cancelar')
@requiere_modulo('compras')
def cancelar(id_orden):
    solo_perfiles('Almacenista')
    with conexion() as conn:
        cur = conn.cursor()
        cur.execute("UPDATE ordenes_compra SET estado = 'Cancelada' WHERE id_orden = %s AND estado = 'Enviada'", (id_orden,))
        if not cur.rowcount:
            raise ErrorNegocio('Solo se cancelan órdenes que aún no se reciben', 409)
        conn.commit()
    return jsonify({'exito': True, 'mensaje': 'Orden de compra cancelada'})
