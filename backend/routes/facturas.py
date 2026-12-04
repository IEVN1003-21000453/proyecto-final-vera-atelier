"""Facturación de ventas (Ventas y Atención al Cliente). Los precios ya incluyen IVA."""
import re

from flask import Blueprint, g, jsonify, request

from config import Config
from db import ErrorNegocio, conexion, datos_json, siguiente_folio
from routes._comun import correo, filtro_fechas, texto
from seguridad import requiere_modulo

bp = Blueprint('facturas', __name__, url_prefix='/api/facturas')

USOS_CFDI = {'G01': 'Adquisición de mercancías', 'G03': 'Gastos en general', 'S01': 'Sin efectos fiscales'}


def _factura(cur, id_factura):
    cur.execute("""SELECT f.*, v.fecha_venta, v.metodo_pago, p.numero_pedido, p.id_pedido, p.costo_envio,
                          CONCAT(c.nombre,' ',c.apellidos) AS cliente, CONCAT(u.nombre,' ',u.apellidos) AS emitio
                   FROM facturas f JOIN ventas v ON v.id_venta = f.id_venta
                   JOIN pedidos p ON p.id_pedido = v.id_pedido JOIN clientes c ON c.id_cliente = p.id_cliente
                   LEFT JOIN usuarios u ON u.id_usuario = f.id_usuario WHERE f.id_factura = %s""", (id_factura,))
    f = cur.fetchone()
    if not f:
        raise ErrorNegocio('La factura no existe', 404)
    cur.execute("SELECT SKU, nombre_producto, color, cantidad, precio_unitario, subtotal FROM pedido_detalles WHERE id_pedido = %s",
                (f['id_pedido'],))
    f['conceptos'] = cur.fetchall()
    f['uso_cfdi_descripcion'] = USOS_CFDI.get(f['uso_cfdi'], f['uso_cfdi'])
    return f


@bp.get('')
@requiere_modulo('facturacion')
def lista():
    condiciones, parametros = ['1=1'], []
    filtro_fechas(request.args, 'f.fecha_emision', condiciones, parametros)
    if request.args.get('q'):
        condiciones.append('(f.folio LIKE %s OR f.rfc LIKE %s OR f.razon_social LIKE %s)')
        parametros += ['%' + request.args['q'] + '%'] * 3
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(f"""SELECT f.*, p.numero_pedido FROM facturas f JOIN ventas v ON v.id_venta = f.id_venta
                        JOIN pedidos p ON p.id_pedido = v.id_pedido
                        WHERE {' AND '.join(condiciones)} ORDER BY f.fecha_emision DESC""", parametros)
        facturas = cur.fetchall()
    return jsonify({'exito': True, 'facturas': facturas, 'usos_cfdi': USOS_CFDI})


@bp.get('/<int:id_factura>')
@requiere_modulo('facturacion')
def detalle(id_factura):
    with conexion() as conn:
        return jsonify({'exito': True, 'factura': _factura(conn.cursor(dictionary=True), id_factura)})


@bp.post('')
@requiere_modulo('facturacion')
def emitir():
    d = datos_json(request, ('id_venta', 'rfc', 'razon_social', 'codigo_postal'))
    rfc = d['rfc'].strip().upper()
    if not re.fullmatch(r'[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3}', rfc):
        raise ErrorNegocio('El RFC no es válido (12 caracteres para empresa, 13 para persona física)')
    cp = d['codigo_postal'].strip()
    if not re.fullmatch(r'\d{5}', cp):
        raise ErrorNegocio('El código postal debe tener 5 dígitos')
    uso = d.get('uso_cfdi') or 'G03'
    if uso not in USOS_CFDI:
        raise ErrorNegocio('Uso de CFDI no válido')
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM ventas WHERE id_venta = %s FOR UPDATE", (d['id_venta'],))
        v = cur.fetchone()
        if not v:
            raise ErrorNegocio('La venta no existe', 404)
        if v['estado_pago'] == 'Cancelada':
            raise ErrorNegocio('No se puede facturar una venta cancelada', 409)
        cur.execute("SELECT folio, estado_factura, id_factura FROM facturas WHERE id_venta = %s", (d['id_venta'],))
        previa = cur.fetchone()
        if previa and previa['estado_factura'] == 'Emitida':
            raise ErrorNegocio(f"Esta venta ya tiene la factura {previa['folio']}", 409)
        total = float(v['total_venta'])
        subtotal = round(total / (1 + Config.IVA), 2)
        valores = (rfc, texto(d['razon_social'], 'razón social', 150).upper(), cp, uso,
                   correo(d['correo_envio']) if d.get('correo_envio') else None, subtotal, round(total - subtotal, 2), total,
                   g.usuario['id_usuario'])
        if previa:   # se re-emite la que estaba cancelada (una factura por venta)
            folio = previa['folio']
            cur.execute("""UPDATE facturas SET rfc=%s, razon_social=%s, codigo_postal=%s, uso_cfdi=%s, correo_envio=%s,
                                  subtotal=%s, impuestos=%s, total=%s, id_usuario=%s, estado_factura='Emitida',
                                  fecha_emision=NOW() WHERE id_factura=%s""", valores + (previa['id_factura'],))
            id_factura = previa['id_factura']
        else:
            folio = siguiente_folio(cur, 'facturas', 'folio', 'FAC')
            cur.execute("""INSERT INTO facturas (folio, id_venta, rfc, razon_social, codigo_postal, uso_cfdi, correo_envio,
                                                 subtotal, impuestos, total, id_usuario)
                           VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""", (folio, d['id_venta']) + valores)
            id_factura = cur.lastrowid
        conn.commit()
        factura = _factura(cur, id_factura)
    return jsonify({'exito': True, 'mensaje': f'Factura {folio} emitida', 'factura': factura}), 201


@bp.post('/<int:id_factura>/cancelar')
@requiere_modulo('facturacion')
def cancelar(id_factura):
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("UPDATE facturas SET estado_factura = 'Cancelada' WHERE id_factura = %s AND estado_factura = 'Emitida'",
                    (id_factura,))
        if not cur.rowcount:
            raise ErrorNegocio('La factura no existe o ya estaba cancelada', 409)
        conn.commit()
    return jsonify({'exito': True, 'mensaje': 'Factura cancelada. Puedes volver a emitirla con datos corregidos.'})
