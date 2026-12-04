"""Dashboard del Administrador: indicadores del día y del mes."""
from datetime import date, timedelta

from flask import Blueprint, jsonify

from db import conexion
from routes._comun import ETAPAS
from seguridad import requiere_modulo

bp = Blueprint('dashboard', __name__, url_prefix='/api/dashboard')


@bp.get('')
@requiere_modulo('dashboard')
def resumen():
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        uno = lambda sql, p=(): (cur.execute(sql, p), cur.fetchone())[1]
        todos = lambda sql, p=(): (cur.execute(sql, p), cur.fetchall())[1]
        hoy = date.today()
        inicio_mes = hoy.replace(day=1)
        mes_pasado = (inicio_mes - timedelta(days=1)).replace(day=1)
        ventas_hoy = uno("""SELECT COUNT(*) AS n, COALESCE(SUM(total_venta),0) AS total FROM ventas
                            WHERE DATE(fecha_venta) = CURDATE() AND estado_pago <> 'Cancelada'""")
        ventas_mes = uno("""SELECT COUNT(*) AS n, COALESCE(SUM(total_venta),0) AS total FROM ventas
                            WHERE fecha_venta >= %s AND estado_pago <> 'Cancelada'""", (inicio_mes,))
        ventas_mes_pasado = uno("""SELECT COALESCE(SUM(total_venta),0) AS total FROM ventas
                                   WHERE fecha_venta >= %s AND fecha_venta < %s AND estado_pago <> 'Cancelada'""",
                                (mes_pasado, inicio_mes))
        compras_mes = uno("""SELECT COALESCE(SUM(total),0) AS total FROM ordenes_compra
                             WHERE estado = 'Recibida' AND fecha_emision >= %s""", (inicio_mes,))
        pedidos = {f['estado_pedido']: f['n'] for f in todos("SELECT estado_pedido, COUNT(*) AS n FROM pedidos GROUP BY estado_pedido")}
        etapas = {f['e']: f['n'] for f in todos("""SELECT departamento_actual AS e, COUNT(*) AS n FROM produccion
                                                  WHERE estado = 'En proceso' GROUP BY departamento_actual""")}
        dias = todos("""SELECT DATE(fecha_venta) AS fecha, COUNT(*) AS ventas, SUM(total_venta) AS total FROM ventas
                        WHERE fecha_venta >= %s AND estado_pago <> 'Cancelada' GROUP BY DATE(fecha_venta)""",
                     (hoy - timedelta(days=29),))
        por_fecha = {str(f['fecha']): f for f in dias}
        serie = [{'fecha': str(hoy - timedelta(days=i)),
                  'total': float(por_fecha.get(str(hoy - timedelta(days=i)), {}).get('total') or 0),
                  'ventas': int(por_fecha.get(str(hoy - timedelta(days=i)), {}).get('ventas') or 0)}
                 for i in range(29, -1, -1)]
        datos = {
            'ventas_hoy': ventas_hoy, 'ventas_mes': ventas_mes,
            'ventas_mes_pasado': float(ventas_mes_pasado['total']),
            'ticket_promedio': round(float(ventas_mes['total']) / ventas_mes['n'], 2) if ventas_mes['n'] else 0,
            'compras_mes': float(compras_mes['total']),
            'pedidos': pedidos,
            'pedidos_activos': sum(pedidos.get(e, 0) for e in ('Pendiente', 'En producción', 'Terminado')),
            'produccion_por_etapa': [{'etapa': e, 'n': etapas.get(e, 0)} for e in ETAPAS],
            'serie_ventas': serie,
            'top_productos': todos("""SELECT d.nombre_producto, SUM(d.cantidad) AS piezas, SUM(d.subtotal) AS total
                                      FROM pedido_detalles d JOIN pedidos p ON p.id_pedido = d.id_pedido
                                      WHERE p.estado_pedido = 'Entregado' GROUP BY d.nombre_producto
                                      ORDER BY piezas DESC, total DESC LIMIT 5"""),
            'alertas_mp': todos("SELECT * FROM vw_mp_alertas ORDER BY existencias - stock_minimo"),
            'pt_bajo_minimo': todos("""SELECT p.nombre_producto, p.color, i.existencias, i.stock_minimo FROM inventario_pt i
                                       JOIN productos p ON p.id_producto = i.id_producto
                                       WHERE p.estado = 1 AND i.stock_minimo > 0 AND i.existencias <= i.stock_minimo"""),
            'tickets_abiertos': uno("SELECT COUNT(*) AS n FROM tickets_soporte WHERE estado <> 'Resuelto'")['n'],
            'clientes': uno("SELECT COUNT(*) AS n FROM clientes")['n'],
            'proximas_entregas': todos("""SELECT p.id_pedido, p.numero_pedido, p.fecha_entrega, p.estado_pedido, p.metodo_entrega,
                                                 CONCAT(c.nombre,' ',c.apellidos) AS cliente, p.total
                                          FROM pedidos p JOIN clientes c ON c.id_cliente = p.id_cliente
                                          WHERE p.estado_pedido IN ('Pendiente','En producción','Terminado')
                                          ORDER BY p.fecha_entrega IS NULL, p.fecha_entrega LIMIT 6"""),
        }
    return jsonify({'exito': True, **datos})
