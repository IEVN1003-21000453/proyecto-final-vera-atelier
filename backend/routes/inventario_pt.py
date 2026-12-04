"""Inventario de producto terminado (Producción y Ventas)."""
from flask import Blueprint, g, jsonify, request

from db import ErrorNegocio, conexion, datos_json
from inventario import mover_pt
from routes._comun import filtro_fechas, numero, pt_disponible
from seguridad import requiere_modulo

bp = Blueprint('inventario_pt', __name__, url_prefix='/api/inventario-pt')


@bp.get('')
@requiere_modulo('inventario_pt')
def lista():
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("""SELECT p.id_producto, p.SKU, p.nombre_producto, p.color, p.categoria, p.precio, p.imagen, p.estado,
                              COALESCE(i.existencias,0) AS existencias, COALESCE(i.stock_minimo,0) AS stock_minimo,
                              i.fecha_actualizacion,
                              (SELECT COALESCE(SUM(pr.cantidad),0) FROM produccion pr
                                 JOIN pedido_detalles d ON d.id_detalle_pedido = pr.id_detalle_pedido
                                WHERE d.id_producto = p.id_producto AND pr.estado IN ('Pendiente','En proceso')) AS en_produccion
                       FROM productos p LEFT JOIN inventario_pt i ON i.id_producto = p.id_producto
                       ORDER BY p.estado DESC, p.categoria, p.nombre_producto, p.color""")
        productos = cur.fetchall()
        for p in productos:
            p['disponible'] = pt_disponible(cur, p['id_producto'])
            p['apartado'] = int(p['existencias']) - p['disponible']
            p['bajo_minimo'] = int(p['existencias']) <= int(p['stock_minimo']) and int(p['stock_minimo']) > 0
        resumen = {
            'piezas': sum(int(p['existencias']) for p in productos),
            'apartadas': sum(p['apartado'] for p in productos),
            'valor': round(sum(int(p['existencias']) * float(p['precio']) for p in productos), 2),
            'en_produccion': sum(int(p['en_produccion']) for p in productos),
        }
    return jsonify({'exito': True, 'productos': productos, 'resumen': resumen})


@bp.get('/movimientos')
@requiere_modulo('inventario_pt')
def movimientos():
    condiciones, parametros = ['1=1'], []
    if request.args.get('id_producto'):
        condiciones.append('m.id_producto = %s'); parametros.append(request.args['id_producto'])
    filtro_fechas(request.args, 'm.fecha', condiciones, parametros)
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(f"""SELECT m.*, p.nombre_producto, p.color, p.SKU, pe.numero_pedido,
                               CONCAT(u.nombre,' ',u.apellidos) AS usuario
                        FROM movimientos_pt m JOIN productos p ON p.id_producto = m.id_producto
                        LEFT JOIN pedidos pe ON pe.id_pedido = m.id_pedido
                        LEFT JOIN usuarios u ON u.id_usuario = m.id_usuario
                        WHERE {' AND '.join(condiciones)} ORDER BY m.fecha DESC, m.id_movimiento DESC LIMIT 300""", parametros)
        return jsonify({'exito': True, 'movimientos': cur.fetchall()})


@bp.put('/<int:id_producto>/minimo')
@requiere_modulo('inventario_pt')
def minimo(id_producto):
    valor = numero(datos_json(request, ('stock_minimo',))['stock_minimo'], 'stock mínimo', 0, entero=True)
    with conexion() as conn:
        cur = conn.cursor()
        cur.execute("""INSERT INTO inventario_pt (id_producto, existencias, stock_minimo) VALUES (%s, 0, %s)
                       ON DUPLICATE KEY UPDATE stock_minimo = VALUES(stock_minimo)""", (id_producto, valor))
        conn.commit()
    return jsonify({'exito': True, 'mensaje': 'Stock mínimo actualizado'})


@bp.post('/ajuste')
@requiere_modulo('inventario_pt')
def ajuste():
    d = datos_json(request, ('id_producto', 'tipo', 'motivo', 'cantidad'))
    if d['tipo'] not in ('Entrada', 'Salida') or d['motivo'] not in ('Ajuste', 'Merma') or \
            (d['motivo'] == 'Merma' and d['tipo'] != 'Salida'):
        raise ErrorNegocio('Ajuste no válido: usa Entrada/Salida por Ajuste o Salida por Merma')
    cantidad = numero(d['cantidad'], 'cantidad', 1, entero=True)
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        if d['tipo'] == 'Salida' and pt_disponible(cur, d['id_producto']) < cantidad:
            raise ErrorNegocio('No puedes sacar piezas que están apartadas para un pedido', 409)
        nueva = mover_pt(cur, d['id_producto'], d['tipo'], d['motivo'], cantidad, g.usuario['id_usuario'])
        conn.commit()
    return jsonify({'exito': True, 'mensaje': f'Inventario ajustado. Existencia actual: {nueva} pz'})
