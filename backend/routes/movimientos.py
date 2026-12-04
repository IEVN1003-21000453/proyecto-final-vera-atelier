"""Control de entradas y salidas de materia prima (Kardex) — perfil Almacenista."""
from flask import Blueprint, g, jsonify, request

from db import ErrorNegocio, conexion, datos_json
from inventario import mover_mp
from routes._comun import filtro_fechas, numero, solo_perfiles, texto
from seguridad import requiere_modulo

bp = Blueprint('movimientos', __name__, url_prefix='/api/movimientos')

# Las compras y los traspasos a producción se registran solos desde sus módulos.
MOTIVOS_MANUALES = {'Entrada': ('Inventario inicial', 'Devolución', 'Ajuste'), 'Salida': ('Merma', 'Ajuste', 'Devolución')}


@bp.get('')
@requiere_modulo('movimientos', 'materia_prima')
def lista():
    condiciones, parametros = ['1=1'], []
    for campo, columna in (('id_material', 'm.id_material'), ('tipo', 'm.tipo'), ('motivo', 'm.motivo')):
        if request.args.get(campo):
            condiciones.append(f'{columna} = %s'); parametros.append(request.args[campo])
    filtro_fechas(request.args, 'm.fecha', condiciones, parametros)
    limite = min(int(request.args.get('limite', 300)), 1000)
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(f"""SELECT m.*, mp.nombre_material, mp.unidad, CONCAT(u.nombre,' ',u.apellidos) AS usuario,
                               o.folio AS folio_compra, p.numero_pedido
                        FROM movimientos_mp m
                        JOIN materias_primas mp ON mp.id_material = m.id_material
                        LEFT JOIN usuarios u ON u.id_usuario = m.id_usuario
                        LEFT JOIN ordenes_compra o ON o.id_orden = m.id_orden
                        LEFT JOIN produccion pr ON pr.id_produccion = m.id_produccion
                        LEFT JOIN pedidos p ON p.id_pedido = pr.id_pedido
                        WHERE {' AND '.join(condiciones)} ORDER BY m.fecha DESC, m.id_movimiento DESC LIMIT {limite}""",
                    parametros)
        movimientos = cur.fetchall()
        cur.execute(f"""SELECT m.tipo, m.motivo, COUNT(*) AS n FROM movimientos_mp m
                        WHERE {' AND '.join(condiciones)} GROUP BY m.tipo, m.motivo""", parametros)
        resumen = cur.fetchall()
    return jsonify({'exito': True, 'movimientos': movimientos, 'resumen': resumen, 'motivos': MOTIVOS_MANUALES})


@bp.post('')
@requiere_modulo('movimientos')
def registrar():
    solo_perfiles('Almacenista')
    d = datos_json(request, ('id_material', 'tipo', 'motivo', 'cantidad'))
    if d['tipo'] not in MOTIVOS_MANUALES or d['motivo'] not in MOTIVOS_MANUALES[d['tipo']]:
        raise ErrorNegocio('Combinación de tipo y motivo no válida. Las compras y traspasos se registran desde su módulo.')
    cantidad = numero(d['cantidad'], 'cantidad', 0.01)
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        nueva = mover_mp(cur, d['id_material'], d['tipo'], d['motivo'], cantidad, g.usuario['id_usuario'],
                         observaciones=texto(d.get('observaciones'), 'observaciones', 255, d['motivo'] in ('Merma', 'Ajuste')))
        conn.commit()
    return jsonify({'exito': True, 'mensaje': f"{d['tipo']} registrada. Existencia actual: {nueva:g}", 'existencia': nueva}), 201
