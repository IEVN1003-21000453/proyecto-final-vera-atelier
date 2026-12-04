"""Portal del cliente: perfil, carrito, checkout, historial de pedidos y soporte."""
from flask import Blueprint, g, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from config import Config
from db import ErrorNegocio, conexion, datos_json, siguiente_folio
from routes._comun import contrasena, detalle_pedido, fecha, hoy, numero, texto
from seguridad import requiere_cliente

bp = Blueprint('cliente', __name__, url_prefix='/api/cliente')


# ---------------------------------------------------------------- perfil
@bp.get('/perfil')
@requiere_cliente
def perfil():
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("""SELECT c.*, u.fecha_registro FROM clientes c JOIN usuarios u ON u.id_usuario = c.id_usuario
                       WHERE c.id_cliente = %s""", (g.usuario['id_cliente'],))
        cliente = cur.fetchone()
        cur.execute("""SELECT COUNT(*) AS pedidos, COALESCE(SUM(CASE WHEN estado_pedido = 'Entregado' THEN total END),0) AS gastado,
                              SUM(estado_pedido IN ('Pendiente','En producción','Terminado')) AS activos
                       FROM pedidos WHERE id_cliente = %s""", (g.usuario['id_cliente'],))
        cliente['resumen'] = cur.fetchone()
    return jsonify({'exito': True, 'cliente': cliente})


@bp.put('/perfil')
@requiere_cliente
def actualizar_perfil():
    d = datos_json(request, ('nombre', 'apellidos'))
    valores = (texto(d['nombre'], 'nombre', 100), texto(d['apellidos'], 'apellidos', 100),
               texto(d.get('telefono'), 'teléfono', 20, False), texto(d.get('direccion'), 'dirección', 255, False),
               texto(d.get('ciudad'), 'ciudad', 100, False) or 'León', texto(d.get('codigo_postal'), 'código postal', 10, False))
    with conexion() as conn:
        cur = conn.cursor()
        cur.execute("""UPDATE clientes SET nombre=%s, apellidos=%s, telefono=%s, direccion=%s, ciudad=%s, codigo_postal=%s
                       WHERE id_cliente = %s""", valores + (g.usuario['id_cliente'],))
        cur.execute("UPDATE usuarios SET nombre=%s, apellidos=%s, telefono=%s WHERE id_usuario=%s",
                    valores[:3] + (g.usuario['id_usuario'],))
        conn.commit()
    return jsonify({'exito': True, 'mensaje': 'Tus datos se guardaron'})


@bp.put('/password')
@requiere_cliente
def cambiar_password():
    d = datos_json(request, ('actual', 'nueva'))
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT password_hash FROM usuarios WHERE id_usuario = %s", (g.usuario['id_usuario'],))
        if not check_password_hash(cur.fetchone()['password_hash'], d['actual']):
            raise ErrorNegocio('La contraseña actual no es correcta')
        cur.execute("UPDATE usuarios SET password_hash = %s WHERE id_usuario = %s",
                    (generate_password_hash(contrasena(d['nueva'])), g.usuario['id_usuario']))
        conn.commit()
    return jsonify({'exito': True, 'mensaje': 'Tu contraseña se actualizó'})


# ---------------------------------------------------------------- carrito
def _carrito(cur, id_cliente):
    cur.execute("""SELECT ca.id_carrito, ca.id_producto, ca.cantidad, ca.dedicatoria, p.nombre_producto, p.color,
                          p.precio, p.imagen, p.SKU, p.estado, (ca.cantidad * p.precio) AS subtotal
                   FROM carrito ca JOIN productos p ON p.id_producto = ca.id_producto
                   WHERE ca.id_cliente = %s ORDER BY ca.fecha_agregado""", (id_cliente,))
    articulos = cur.fetchall()
    subtotal = sum(float(a['subtotal']) for a in articulos if a['estado'])
    return {'articulos': articulos, 'subtotal': subtotal, 'piezas': sum(a['cantidad'] for a in articulos),
            'costo_envio_local': Config.COSTO_ENVIO_LOCAL}


@bp.get('/carrito')
@requiere_cliente
def ver_carrito():
    with conexion() as conn:
        return jsonify({'exito': True, **_carrito(conn.cursor(dictionary=True), g.usuario['id_cliente'])})


@bp.post('/carrito')
@requiere_cliente
def agregar_carrito():
    d = datos_json(request, ('id_producto',))
    cantidad = numero(d.get('cantidad', 1), 'cantidad', 1, entero=True)
    dedicatoria = texto(d.get('dedicatoria'), 'dedicatoria', 200, False)
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT nombre_producto FROM productos WHERE id_producto = %s AND estado = 1", (d['id_producto'],))
        producto = cur.fetchone()
        if not producto:
            raise ErrorNegocio('El producto ya no está disponible', 404)
        cur.execute("SELECT cantidad FROM carrito WHERE id_cliente = %s AND id_producto = %s",
                    (g.usuario['id_cliente'], d['id_producto']))
        previo = cur.fetchone()
        total = cantidad + (previo['cantidad'] if previo else 0)
        if total > 20:
            raise ErrorNegocio('Puedes pedir hasta 20 piezas del mismo producto. Para más, escríbenos.')
        if previo:
            cur.execute("""UPDATE carrito SET cantidad = %s, dedicatoria = COALESCE(%s, dedicatoria)
                           WHERE id_cliente = %s AND id_producto = %s""",
                        (total, dedicatoria, g.usuario['id_cliente'], d['id_producto']))
        else:
            cur.execute("INSERT INTO carrito (id_cliente, id_producto, cantidad, dedicatoria) VALUES (%s,%s,%s,%s)",
                        (g.usuario['id_cliente'], d['id_producto'], cantidad, dedicatoria))
        conn.commit()
        carrito = _carrito(cur, g.usuario['id_cliente'])
    return jsonify({'exito': True, 'mensaje': f"{producto['nombre_producto']} se agregó a tu carrito", **carrito})


@bp.put('/carrito/<int:id_carrito>')
@requiere_cliente
def cambiar_carrito(id_carrito):
    d = datos_json(request)
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cambios, valores = [], []
        if 'cantidad' in d:
            c = numero(d['cantidad'], 'cantidad', 1, entero=True)
            if c > 20:
                raise ErrorNegocio('Máximo 20 piezas por producto')
            cambios.append('cantidad = %s'); valores.append(c)
        if 'dedicatoria' in d:
            cambios.append('dedicatoria = %s'); valores.append(texto(d['dedicatoria'], 'dedicatoria', 200, False))
        if not cambios:
            raise ErrorNegocio('No hay cambios que guardar')
        cur.execute(f"UPDATE carrito SET {', '.join(cambios)} WHERE id_carrito = %s AND id_cliente = %s",
                    valores + [id_carrito, g.usuario['id_cliente']])
        conn.commit()
        carrito = _carrito(cur, g.usuario['id_cliente'])
    return jsonify({'exito': True, **carrito})


@bp.delete('/carrito/<int:id_carrito>')
@requiere_cliente
def quitar_carrito(id_carrito):
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("DELETE FROM carrito WHERE id_carrito = %s AND id_cliente = %s", (id_carrito, g.usuario['id_cliente']))
        conn.commit()
        carrito = _carrito(cur, g.usuario['id_cliente'])
    return jsonify({'exito': True, 'mensaje': 'Artículo eliminado del carrito', **carrito})


# ---------------------------------------------------------------- checkout
@bp.post('/checkout')
@requiere_cliente
def checkout():
    """Convierte el carrito en un pedido y genera una orden de producción por renglón."""
    d = datos_json(request, ('metodo_entrega',))
    metodo = d['metodo_entrega']
    if metodo not in ('Recoger en taller', 'Envío local'):
        raise ErrorNegocio('Método de entrega no válido')
    direccion = texto(d.get('direccion_entrega'), 'dirección de entrega', 255, metodo == 'Envío local')
    entrega = fecha(d.get('fecha_entrega'), 'entrega', True)
    if entrega <= hoy():
        raise ErrorNegocio('Elige una fecha de entrega a partir de mañana: cada arreglo se hace a mano')
    observaciones = texto(d.get('observaciones'), 'observaciones', 1000, False)
    id_cliente = g.usuario['id_cliente']
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        carrito = _carrito(cur, id_cliente)['articulos']
        ids = d.get('ids_carrito')
        if ids:
            carrito = [a for a in carrito if a['id_carrito'] in set(ids)]
        if not carrito:
            raise ErrorNegocio('Tu carrito está vacío')
        inactivos = [a['nombre_producto'] for a in carrito if not a['estado']]
        if inactivos:
            raise ErrorNegocio('Ya no están disponibles: ' + ', '.join(inactivos) + '. Quítalos del carrito.')
        subtotal = round(sum(float(a['subtotal']) for a in carrito), 2)
        envio = Config.COSTO_ENVIO_LOCAL if metodo == 'Envío local' else 0
        folio = siguiente_folio(cur, 'pedidos', 'numero_pedido', 'VA')
        cur.execute("""INSERT INTO pedidos (numero_pedido, id_cliente, fecha_entrega, metodo_entrega, direccion_entrega,
                                            subtotal, costo_envio, total, observaciones)
                       VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                    (folio, id_cliente, entrega, metodo, direccion if metodo == 'Envío local' else None,
                     subtotal, envio, subtotal + envio, observaciones))
        id_pedido = cur.lastrowid
        for a in carrito:
            cur.execute("""INSERT INTO pedido_detalles (id_pedido, id_producto, SKU, nombre_producto, color, dedicatoria,
                                                        cantidad, precio_unitario, subtotal)
                           VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                        (id_pedido, a['id_producto'], a['SKU'], a['nombre_producto'], a['color'], a['dedicatoria'],
                         a['cantidad'], a['precio'], a['subtotal']))
            cur.execute("INSERT INTO produccion (id_pedido, id_detalle_pedido, cantidad) VALUES (%s,%s,%s)",
                        (id_pedido, cur.lastrowid, a['cantidad']))
            cur.execute("DELETE FROM carrito WHERE id_carrito = %s", (a['id_carrito'],))
        conn.commit()
        pedido = detalle_pedido(cur, id_pedido)
    return jsonify({'exito': True, 'mensaje': f'¡Gracias! Tu pedido {folio} fue recibido', 'pedido': pedido}), 201


# ---------------------------------------------------------------- pedidos
@bp.get('/pedidos')
@requiere_cliente
def mis_pedidos():
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("""SELECT p.id_pedido, p.numero_pedido, p.fecha_pedido, p.fecha_entrega, p.metodo_entrega, p.total,
                              p.estado_pedido, COUNT(d.id_detalle_pedido) AS renglones, SUM(d.cantidad) AS piezas,
                              GROUP_CONCAT(d.nombre_producto ORDER BY d.id_detalle_pedido SEPARATOR ', ') AS productos,
                              (SELECT pr.imagen FROM pedido_detalles d2 JOIN productos pr ON pr.id_producto = d2.id_producto
                                WHERE d2.id_pedido = p.id_pedido ORDER BY d2.id_detalle_pedido LIMIT 1) AS imagen
                       FROM pedidos p JOIN pedido_detalles d ON d.id_pedido = p.id_pedido
                       WHERE p.id_cliente = %s GROUP BY p.id_pedido ORDER BY p.fecha_pedido DESC""",
                    (g.usuario['id_cliente'],))
        pedidos = cur.fetchall()
    return jsonify({'exito': True, 'pedidos': pedidos})


@bp.get('/pedidos/<int:id_pedido>')
@requiere_cliente
def mi_pedido(id_pedido):
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        pedido = detalle_pedido(cur, id_pedido)
        if pedido['id_cliente'] != g.usuario['id_cliente']:
            raise ErrorNegocio('El pedido no existe', 404)
    return jsonify({'exito': True, 'pedido': pedido})


@bp.post('/pedidos/<int:id_pedido>/cancelar')
@requiere_cliente
def cancelar_mi_pedido(id_pedido):
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT estado_pedido, numero_pedido FROM pedidos WHERE id_pedido = %s AND id_cliente = %s FOR UPDATE",
                    (id_pedido, g.usuario['id_cliente']))
        p = cur.fetchone()
        if not p:
            raise ErrorNegocio('El pedido no existe', 404)
        if p['estado_pedido'] != 'Pendiente':
            raise ErrorNegocio('Tu pedido ya entró a producción. Para cancelarlo escríbenos en Soporte.', 409)
        cur.execute("UPDATE pedidos SET estado_pedido = 'Cancelado' WHERE id_pedido = %s", (id_pedido,))
        cur.execute("UPDATE produccion SET estado = 'Cancelado' WHERE id_pedido = %s", (id_pedido,))
        conn.commit()
    return jsonify({'exito': True, 'mensaje': f"El pedido {p['numero_pedido']} fue cancelado"})


@bp.post('/pedidos/<int:id_pedido>/repetir')
@requiere_cliente
def repetir_pedido(id_pedido):
    """Vuelve a poner en el carrito los productos de un pedido anterior."""
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("""SELECT d.id_producto, d.cantidad FROM pedido_detalles d JOIN pedidos p ON p.id_pedido = d.id_pedido
                       JOIN productos pr ON pr.id_producto = d.id_producto
                       WHERE p.id_pedido = %s AND p.id_cliente = %s AND pr.estado = 1""",
                    (id_pedido, g.usuario['id_cliente']))
        renglones = cur.fetchall()
        if not renglones:
            raise ErrorNegocio('Los productos de ese pedido ya no están disponibles', 404)
        for r in renglones:
            cur.execute("""INSERT INTO carrito (id_cliente, id_producto, cantidad) VALUES (%s,%s,%s)
                           ON DUPLICATE KEY UPDATE cantidad = LEAST(cantidad + VALUES(cantidad), 20)""",
                        (g.usuario['id_cliente'], r['id_producto'], min(r['cantidad'], 20)))
        conn.commit()
        carrito = _carrito(cur, g.usuario['id_cliente'])
    return jsonify({'exito': True, 'mensaje': 'Los productos se agregaron a tu carrito', **carrito})


# ---------------------------------------------------------------- soporte
@bp.get('/tickets')
@requiere_cliente
def mis_tickets():
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("""SELECT t.*, p.numero_pedido FROM tickets_soporte t LEFT JOIN pedidos p ON p.id_pedido = t.id_pedido
                       WHERE t.id_cliente = %s ORDER BY t.fecha_creacion DESC""", (g.usuario['id_cliente'],))
        return jsonify({'exito': True, 'tickets': cur.fetchall()})


@bp.post('/tickets')
@requiere_cliente
def nuevo_ticket():
    d = datos_json(request, ('asunto', 'mensaje'))
    if d['asunto'] not in ('Pedido', 'Personalización', 'Entrega', 'Facturación', 'Otro'):
        raise ErrorNegocio('Asunto no válido')
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        id_pedido = d.get('id_pedido') or None
        if id_pedido:
            cur.execute("SELECT 1 FROM pedidos WHERE id_pedido = %s AND id_cliente = %s", (id_pedido, g.usuario['id_cliente']))
            if not cur.fetchone():
                raise ErrorNegocio('Ese pedido no es tuyo')
        cur.execute("SELECT nombre, apellidos, correo_electronico FROM clientes WHERE id_cliente = %s", (g.usuario['id_cliente'],))
        c = cur.fetchone()
        folio = siguiente_folio(cur, 'tickets_soporte', 'folio', 'SOP')
        cur.execute("""INSERT INTO tickets_soporte (folio, id_cliente, nombre, correo, id_pedido, asunto, mensaje)
                       VALUES (%s,%s,%s,%s,%s,%s,%s)""",
                    (folio, g.usuario['id_cliente'], f"{c['nombre']} {c['apellidos']}", c['correo_electronico'],
                     id_pedido, d['asunto'], texto(d['mensaje'], 'mensaje', 2000)))
        conn.commit()
    return jsonify({'exito': True, 'mensaje': f'Recibimos tu mensaje (folio {folio}). Te respondemos en menos de 24 h.',
                    'folio': folio}), 201
