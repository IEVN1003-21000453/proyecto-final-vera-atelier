"""Pequeñas utilidades compartidas por los Blueprints."""
import re
from datetime import date, datetime

from flask import g

from db import ErrorNegocio


def solo_perfiles(*tipos):
    """Para acciones de escritura dentro de un módulo que otros perfiles solo consultan."""
    if g.usuario['tipo_usuario'] != 'Administrador' and g.usuario['tipo_usuario'] not in tipos:
        raise ErrorNegocio('Tu perfil solo puede consultar esta información', 403)


def texto(valor, campo, maximo=255, obligatorio=True):
    valor = (valor or '').strip() if isinstance(valor, str) or valor is None else str(valor).strip()
    if obligatorio and not valor:
        raise ErrorNegocio(f'El campo {campo} es obligatorio')
    if len(valor) > maximo:
        raise ErrorNegocio(f'El campo {campo} admite máximo {maximo} caracteres')
    return valor or None


def numero(valor, campo, minimo=None, entero=False):
    try:
        n = int(valor) if entero else float(valor)
    except (TypeError, ValueError):
        raise ErrorNegocio(f'El campo {campo} debe ser un número')
    if entero and float(valor) != int(valor):
        raise ErrorNegocio(f'El campo {campo} debe ser un número entero')
    if minimo is not None and n < minimo:
        raise ErrorNegocio(f'El campo {campo} debe ser mayor o igual a {minimo}')
    return n


def fecha(valor, campo, obligatorio=False):
    if not valor:
        if obligatorio:
            raise ErrorNegocio(f'El campo {campo} es obligatorio')
        return None
    try:
        return datetime.strptime(str(valor)[:10], '%Y-%m-%d').date()
    except ValueError:
        raise ErrorNegocio(f'La fecha de {campo} no es válida (usa AAAA-MM-DD)')


def correo(valor):
    valor = texto(valor, 'correo', 120).lower()
    if not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', valor):
        raise ErrorNegocio('El correo no tiene un formato válido')
    return valor


def contrasena(valor):
    if not valor or len(valor) < 8:
        raise ErrorNegocio('La contraseña debe tener al menos 8 caracteres')
    if not re.search(r'[A-Za-z]', valor) or not re.search(r'\d', valor):
        raise ErrorNegocio('La contraseña debe combinar letras y números')
    return valor


def hoy():
    return date.today()


def filtro_fechas(args, columna, condiciones, parametros):
    """Agrega ?desde=AAAA-MM-DD&hasta=AAAA-MM-DD a una consulta."""
    desde, hasta = fecha(args.get('desde'), 'desde'), fecha(args.get('hasta'), 'hasta')
    if desde:
        condiciones.append(f'DATE({columna}) >= %s')
        parametros.append(desde)
    if hasta:
        condiciones.append(f'DATE({columna}) <= %s')
        parametros.append(hasta)


ETAPAS = ['Corte', 'Moldeado', 'Ensamblado', 'Montaje', 'Empacado']


def pt_disponible(cur, id_producto):
    """Existencias de producto terminado que NO están apartadas para un pedido aún sin entregar."""
    cur.execute("SELECT COALESCE(MAX(existencias),0) AS e FROM inventario_pt WHERE id_producto = %s", (id_producto,))
    existencias = int(cur.fetchone()['e'])
    cur.execute("""SELECT COALESCE(SUM(pr.cantidad),0) AS r FROM produccion pr
                   JOIN pedido_detalles d ON d.id_detalle_pedido = pr.id_detalle_pedido
                   JOIN pedidos p ON p.id_pedido = pr.id_pedido
                   WHERE d.id_producto = %s AND pr.estado = 'Terminado'
                     AND p.estado_pedido IN ('Pendiente','En producción','Terminado')""", (id_producto,))
    return max(existencias - int(cur.fetchone()['r']), 0)


def actualizar_estado_pedido(cur, id_pedido):
    """Recalcula el estatus del pedido según sus órdenes de producción."""
    cur.execute("SELECT estado_pedido FROM pedidos WHERE id_pedido = %s", (id_pedido,))
    actual = cur.fetchone()['estado_pedido']
    if actual in ('Entregado', 'Cancelado'):
        return actual
    cur.execute("""SELECT COUNT(*) AS total, SUM(estado = 'Terminado') AS terminadas,
                          SUM(materia_prima_surtida = 1 OR estado <> 'Pendiente') AS iniciadas
                   FROM produccion WHERE id_pedido = %s AND estado <> 'Cancelado'""", (id_pedido,))
    r = cur.fetchone()
    if r['total'] and int(r['terminadas'] or 0) == int(r['total']):
        nuevo = 'Terminado'
    elif int(r['iniciadas'] or 0) > 0:
        nuevo = 'En producción'
    else:
        nuevo = 'Pendiente'
    if nuevo != actual:
        cur.execute("UPDATE pedidos SET estado_pedido = %s WHERE id_pedido = %s", (nuevo, id_pedido))
    return nuevo


def detalle_pedido(cur, id_pedido):
    """Pedido completo: cliente, renglones con su avance de producción, venta y factura."""
    cur.execute("""SELECT p.*, c.nombre, c.apellidos, c.correo_electronico, c.telefono
                   FROM pedidos p JOIN clientes c ON c.id_cliente = p.id_cliente
                   WHERE p.id_pedido = %s""", (id_pedido,))
    pedido = cur.fetchone()
    if not pedido:
        raise ErrorNegocio('El pedido no existe', 404)
    cur.execute("""SELECT d.*, pr.id_produccion, pr.departamento_actual, pr.estado AS estado_produccion,
                          pr.materia_prima_surtida, pr.fecha_inicio, pr.fecha_fin, prod.imagen
                   FROM pedido_detalles d
                   JOIN productos prod ON prod.id_producto = d.id_producto
                   LEFT JOIN produccion pr ON pr.id_detalle_pedido = d.id_detalle_pedido
                   WHERE d.id_pedido = %s ORDER BY d.id_detalle_pedido""", (id_pedido,))
    pedido['detalles'] = cur.fetchall()
    cur.execute("""SELECT v.id_venta, v.fecha_venta, v.total_venta, v.metodo_pago, v.estado_pago,
                          CONCAT(u.nombre,' ',u.apellidos) AS vendedor
                   FROM ventas v LEFT JOIN usuarios u ON u.id_usuario = v.id_usuario
                   WHERE v.id_pedido = %s""", (id_pedido,))
    pedido['venta'] = cur.fetchone()
    pedido['factura'] = None
    if pedido['venta']:
        cur.execute("SELECT * FROM facturas WHERE id_venta = %s", (pedido['venta']['id_venta'],))
        pedido['factura'] = cur.fetchone()
    return pedido
