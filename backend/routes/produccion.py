"""Estatus de pedidos y producción + traspaso de materia prima (perfil Producción)."""
from flask import Blueprint, g, jsonify, request

from db import ErrorNegocio, conexion, datos_json
from inventario import mover_mp
from routes._comun import ETAPAS, actualizar_estado_pedido, pt_disponible, solo_perfiles, texto
from seguridad import requiere_modulo

bp = Blueprint('produccion', __name__, url_prefix='/api/produccion')

SQL_ORDEN = """SELECT pr.*, p.numero_pedido, p.fecha_entrega, p.estado_pedido, d.id_producto, d.nombre_producto, d.color,
                      d.SKU, d.dedicatoria, prod.imagen, prod.tiempo_elaboracion_horas,
                      CONCAT(c.nombre,' ',c.apellidos) AS cliente, CONCAT(u.nombre,' ',u.apellidos) AS responsable
               FROM produccion pr
               JOIN pedidos p ON p.id_pedido = pr.id_pedido
               JOIN pedido_detalles d ON d.id_detalle_pedido = pr.id_detalle_pedido
               JOIN productos prod ON prod.id_producto = d.id_producto
               JOIN clientes c ON c.id_cliente = p.id_cliente
               LEFT JOIN usuarios u ON u.id_usuario = pr.id_usuario"""


def _requerimientos(cur, id_producto, cantidad):
    """Materia prima que necesita la orden (receta × piezas) contra lo que hay en almacén."""
    cur.execute("""SELECT m.id_material, m.nombre_material, m.unidad, m.existencias, rm.cantidad AS por_pieza,
                          rm.cantidad * %s AS necesaria
                   FROM recetas r JOIN receta_materiales rm ON rm.id_receta = r.id_receta
                   JOIN materias_primas m ON m.id_material = rm.id_material
                   WHERE r.id_producto = %s ORDER BY m.nombre_material""", (cantidad, id_producto))
    filas = cur.fetchall()
    for f in filas:
        f['alcanza'] = float(f['existencias']) >= float(f['necesaria'])
    return filas


def _orden(cur, id_produccion, bloquear=False):
    cur.execute(SQL_ORDEN + " WHERE pr.id_produccion = %s" + (" FOR UPDATE" if bloquear else ""), (id_produccion,))
    orden = cur.fetchone()
    if not orden:
        raise ErrorNegocio('La orden de producción no existe', 404)
    return orden


@bp.get('')
@requiere_modulo('produccion')
def lista():
    condiciones, parametros = ['1=1'], []
    estado = request.args.get('estado', 'activas')
    if estado == 'activas':
        condiciones.append("pr.estado IN ('Pendiente','En proceso')")
    elif estado != 'todas':
        condiciones.append('pr.estado = %s'); parametros.append(estado)
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(SQL_ORDEN + f" WHERE {' AND '.join(condiciones)} ORDER BY p.fecha_entrega IS NULL, p.fecha_entrega, pr.id_produccion",
                    parametros)
        ordenes = cur.fetchall()
        for o in ordenes:
            o['etapa_numero'] = ETAPAS.index(o['departamento_actual']) + 1
        cur.execute("""SELECT departamento_actual AS etapa, COUNT(*) AS n FROM produccion
                       WHERE estado = 'En proceso' GROUP BY departamento_actual""")
        por_etapa = {f['etapa']: f['n'] for f in cur.fetchall()}
        cur.execute("SELECT estado, COUNT(*) AS n FROM produccion GROUP BY estado")
        por_estado = {f['estado']: f['n'] for f in cur.fetchall()}
    return jsonify({'exito': True, 'ordenes': ordenes, 'etapas': ETAPAS,
                    'tablero': {'por_etapa': {e: por_etapa.get(e, 0) for e in ETAPAS}, 'por_estado': por_estado}})


@bp.get('/<int:id_produccion>')
@requiere_modulo('produccion')
def detalle(id_produccion):
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        orden = _orden(cur, id_produccion)
        orden['requerimientos'] = _requerimientos(cur, orden['id_producto'], orden['cantidad'])
        orden['puede_surtir'] = all(r['alcanza'] for r in orden['requerimientos']) and bool(orden['requerimientos'])
        orden['pt_disponible'] = pt_disponible(cur, orden['id_producto'])
        cur.execute("SELECT instrucciones FROM recetas WHERE id_producto = %s", (orden['id_producto'],))
        receta = cur.fetchone()
        orden['instrucciones'] = receta['instrucciones'] if receta else None
        cur.execute("""SELECT m.fecha, m.tipo, m.motivo, m.cantidad, mp.nombre_material, mp.unidad
                       FROM movimientos_mp m JOIN materias_primas mp ON mp.id_material = m.id_material
                       WHERE m.id_produccion = %s ORDER BY m.fecha""", (id_produccion,))
        orden['movimientos'] = cur.fetchall()
        orden['etapas'] = ETAPAS
    return jsonify({'exito': True, 'orden': orden})


@bp.post('/<int:id_produccion>/surtir')
@requiere_modulo('produccion')
def surtir(id_produccion):
    """Traspaso de materia prima: descuenta del almacén lo que pide la receta y arranca en Corte."""
    solo_perfiles('Produccion')
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        orden = _orden(cur, id_produccion, bloquear=True)
        if orden['estado'] != 'Pendiente' or orden['materia_prima_surtida']:
            raise ErrorNegocio('Esta orden ya recibió su materia prima', 409)
        requerimientos = _requerimientos(cur, orden['id_producto'], orden['cantidad'])
        if not requerimientos:
            raise ErrorNegocio('El producto no tiene receta. Regístrala en Registro de artículos.', 409)
        faltan = [f"{r['nombre_material']} (hay {float(r['existencias']):g}, se necesitan {float(r['necesaria']):g} {r['unidad']})"
                  for r in requerimientos if not r['alcanza']]
        if faltan:
            raise ErrorNegocio('No alcanza la materia prima: ' + '; '.join(faltan) + '. Pide al almacén una compra.', 409)
        for r in requerimientos:
            mover_mp(cur, r['id_material'], 'Salida', 'Traspaso a producción', r['necesaria'], g.usuario['id_usuario'],
                     id_produccion=id_produccion, observaciones=f"{orden['numero_pedido']} · {orden['nombre_producto']}")
        cur.execute("""UPDATE produccion SET materia_prima_surtida = 1, estado = 'En proceso', departamento_actual = 'Corte',
                              id_usuario = %s, fecha_inicio = NOW() WHERE id_produccion = %s""",
                    (g.usuario['id_usuario'], id_produccion))
        actualizar_estado_pedido(cur, orden['id_pedido'])
        conn.commit()
    return jsonify({'exito': True, 'mensaje': f"Materia prima surtida. {orden['nombre_producto']} pasa a Corte."})


@bp.post('/<int:id_produccion>/avanzar')
@requiere_modulo('produccion')
def avanzar(id_produccion):
    """Corte → Moldeado → Ensamblado → Montaje → Empacado → Terminado (entra al inventario de PT)."""
    solo_perfiles('Produccion')
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        orden = _orden(cur, id_produccion, bloquear=True)
        if orden['estado'] != 'En proceso':
            raise ErrorNegocio('Primero surte la materia prima de esta orden' if orden['estado'] == 'Pendiente'
                               else f"La orden está {orden['estado'].lower()}", 409)
        i = ETAPAS.index(orden['departamento_actual'])
        if i < len(ETAPAS) - 1:
            siguiente = ETAPAS[i + 1]
            cur.execute("UPDATE produccion SET departamento_actual = %s, id_usuario = %s WHERE id_produccion = %s",
                        (siguiente, g.usuario['id_usuario'], id_produccion))
            mensaje = f"{orden['nombre_producto']} pasó a {siguiente}"
        else:
            from inventario import mover_pt
            mover_pt(cur, orden['id_producto'], 'Entrada', 'Producción terminada', orden['cantidad'],
                     g.usuario['id_usuario'], id_produccion=id_produccion, id_pedido=orden['id_pedido'])
            cur.execute("""UPDATE produccion SET estado = 'Terminado', producto_terminado_ingresado = 1, fecha_fin = NOW(),
                                  id_usuario = %s WHERE id_produccion = %s""", (g.usuario['id_usuario'], id_produccion))
            mensaje = f"{orden['nombre_producto']} terminado: {orden['cantidad']} pz entraron al inventario de producto terminado"
        estado_pedido = actualizar_estado_pedido(cur, orden['id_pedido'])
        conn.commit()
    if estado_pedido == 'Terminado':
        mensaje += f". El pedido {orden['numero_pedido']} está listo para entrega."
    return jsonify({'exito': True, 'mensaje': mensaje, 'estado_pedido': estado_pedido})


@bp.post('/<int:id_produccion>/desde-inventario')
@requiere_modulo('produccion')
def desde_inventario(id_produccion):
    """Si ya hay piezas libres en producto terminado, se apartan para el pedido sin volver a fabricarlas."""
    solo_perfiles('Produccion')
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        orden = _orden(cur, id_produccion, bloquear=True)
        if orden['estado'] != 'Pendiente':
            raise ErrorNegocio('Solo las órdenes pendientes pueden tomarse del inventario', 409)
        libres = pt_disponible(cur, orden['id_producto'])
        if libres < orden['cantidad']:
            raise ErrorNegocio(f"Solo hay {libres} pz libres en producto terminado", 409)
        cur.execute("""UPDATE produccion SET estado = 'Terminado', departamento_actual = 'Empacado', fecha_fin = NOW(),
                              producto_terminado_ingresado = 1, id_usuario = %s,
                              observaciones = CONCAT(COALESCE(observaciones,''), 'Tomado del inventario de producto terminado')
                       WHERE id_produccion = %s""", (g.usuario['id_usuario'], id_produccion))
        estado_pedido = actualizar_estado_pedido(cur, orden['id_pedido'])
        conn.commit()
    return jsonify({'exito': True, 'estado_pedido': estado_pedido,
                    'mensaje': f"Se apartaron {orden['cantidad']} pz de {orden['nombre_producto']} del inventario"})


@bp.put('/<int:id_produccion>/observaciones')
@requiere_modulo('produccion')
def observaciones(id_produccion):
    d = datos_json(request)
    with conexion() as conn:
        cur = conn.cursor()
        cur.execute("UPDATE produccion SET observaciones = %s WHERE id_produccion = %s",
                    (texto(d.get('observaciones'), 'observaciones', 1000, False), id_produccion))
        conn.commit()
    return jsonify({'exito': True, 'mensaje': 'Observaciones guardadas'})
