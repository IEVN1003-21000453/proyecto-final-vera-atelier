"""Soporte: formulario de contacto del sitio (público) y bandeja de Atención al Cliente."""
from flask import Blueprint, g, jsonify, request

from db import ErrorNegocio, conexion, datos_json, siguiente_folio
from routes._comun import correo, texto
from seguridad import requiere_modulo

bp = Blueprint('soporte', __name__, url_prefix='/api/soporte')
ASUNTOS = ('Pedido', 'Personalización', 'Entrega', 'Facturación', 'Otro')


@bp.post('/contacto')
def contacto():
    d = datos_json(request, ('nombre', 'correo', 'mensaje'))
    asunto = d.get('asunto') or 'Otro'
    if asunto not in ASUNTOS:
        raise ErrorNegocio('Asunto no válido')
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        folio = siguiente_folio(cur, 'tickets_soporte', 'folio', 'SOP')
        cur.execute("INSERT INTO tickets_soporte (folio, nombre, correo, asunto, mensaje) VALUES (%s,%s,%s,%s,%s)",
                    (folio, texto(d['nombre'], 'nombre', 120), correo(d['correo']), asunto, texto(d['mensaje'], 'mensaje', 2000)))
        conn.commit()
    return jsonify({'exito': True, 'folio': folio,
                    'mensaje': f'¡Gracias! Recibimos tu mensaje (folio {folio}) y te escribiremos pronto.'}), 201


@bp.get('')
@requiere_modulo('soporte')
def bandeja():
    condiciones, parametros = ['1=1'], []
    if request.args.get('estado'):
        condiciones.append('t.estado = %s'); parametros.append(request.args['estado'])
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(f"""SELECT t.*, p.numero_pedido, p.estado_pedido, CONCAT(u.nombre,' ',u.apellidos) AS atendio
                        FROM tickets_soporte t LEFT JOIN pedidos p ON p.id_pedido = t.id_pedido
                        LEFT JOIN usuarios u ON u.id_usuario = t.id_usuario_atiende
                        WHERE {' AND '.join(condiciones)}
                        ORDER BY FIELD(t.estado,'Abierto','En atención','Resuelto'), t.fecha_creacion DESC""", parametros)
        tickets = cur.fetchall()
        cur.execute("SELECT estado, COUNT(*) AS n FROM tickets_soporte GROUP BY estado")
        conteo = {f['estado']: f['n'] for f in cur.fetchall()}
    return jsonify({'exito': True, 'tickets': tickets, 'conteo': conteo})


@bp.put('/<int:id_ticket>')
@requiere_modulo('soporte')
def responder(id_ticket):
    d = datos_json(request, ('estado',))
    if d['estado'] not in ('Abierto', 'En atención', 'Resuelto'):
        raise ErrorNegocio('Estado no válido')
    respuesta = texto(d.get('respuesta'), 'respuesta', 2000, d['estado'] == 'Resuelto')
    with conexion() as conn:
        cur = conn.cursor()
        cur.execute("""UPDATE tickets_soporte SET estado = %s, respuesta = COALESCE(%s, respuesta), id_usuario_atiende = %s,
                              fecha_respuesta = IF(%s IS NULL, fecha_respuesta, NOW())
                       WHERE id_ticket = %s""", (d['estado'], respuesta, g.usuario['id_usuario'], respuesta, id_ticket))
        if not cur.rowcount:
            raise ErrorNegocio('El ticket no existe', 404)
        conn.commit()
    return jsonify({'exito': True, 'mensaje': 'Ticket actualizado'})
