"""Inventario de materia prima (Admin, Almacenista; Producción solo consulta) y proveedores."""
from flask import Blueprint, g, jsonify, request

from db import ErrorNegocio, conexion, datos_json
from inventario import mover_mp
from routes._comun import correo, numero, solo_perfiles, texto
from seguridad import requiere_modulo

bp = Blueprint('materias', __name__, url_prefix='/api')


def _campos_mp(d):
    return {
        'nombre_material': texto(d.get('nombre_material'), 'nombre', 120),
        'categoria': texto(d.get('categoria'), 'categoría', 80),
        'unidad': texto(d.get('unidad'), 'unidad', 30),
        'precio_unitario': numero(d.get('precio_unitario', 0), 'precio unitario', 0),
        'stock_minimo': numero(d.get('stock_minimo', 0), 'stock mínimo', 0),
        'id_proveedor': d.get('id_proveedor') or None,
    }


@bp.get('/materias')
@requiere_modulo('materia_prima', 'compras', 'movimientos', 'articulos')
def lista_mp():
    condiciones, parametros = ['1=1'], []
    if request.args.get('estado', '1') != 'todos':
        condiciones.append('m.estado = 1')
    if request.args.get('categoria'):
        condiciones.append('m.categoria = %s'); parametros.append(request.args['categoria'])
    if request.args.get('alerta') == '1':
        condiciones.append('m.existencias <= m.stock_minimo')
    if request.args.get('q'):
        condiciones.append('m.nombre_material LIKE %s'); parametros.append('%' + request.args['q'] + '%')
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(f"""SELECT m.*, pr.nombre_empresa AS proveedor, (m.existencias <= m.stock_minimo) AS en_alerta,
                               ROUND(m.existencias * m.precio_unitario, 2) AS valor
                        FROM materias_primas m LEFT JOIN proveedores pr ON pr.id_proveedor = m.id_proveedor
                        WHERE {' AND '.join(condiciones)} ORDER BY en_alerta DESC, m.categoria, m.nombre_material""",
                    parametros)
        materias = cur.fetchall()
        cur.execute("SELECT DISTINCT categoria FROM materias_primas ORDER BY categoria")
        categorias = [f['categoria'] for f in cur.fetchall()]
        cur.execute("""SELECT COUNT(*) AS materiales, SUM(existencias <= stock_minimo) AS alertas,
                              ROUND(SUM(existencias * precio_unitario),2) AS valor_total
                       FROM materias_primas WHERE estado = 1""")
        resumen = cur.fetchone()
    return jsonify({'exito': True, 'materias': materias, 'categorias': categorias, 'resumen': resumen})


@bp.post('/materias')
@requiere_modulo('materia_prima')
def crear_mp():
    solo_perfiles('Almacenista')
    d = datos_json(request, ('nombre_material', 'categoria', 'unidad'))
    c = _campos_mp(d)
    inicial = numero(d.get('existencias', 0), 'existencias iniciales', 0)
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("""INSERT INTO materias_primas (nombre_material, categoria, unidad, precio_unitario, stock_minimo,
                                                    id_proveedor, existencias)
                       VALUES (%(nombre_material)s,%(categoria)s,%(unidad)s,%(precio_unitario)s,%(stock_minimo)s,
                               %(id_proveedor)s, 0)""", c)
        id_material = cur.lastrowid
        if inicial > 0:
            mover_mp(cur, id_material, 'Entrada', 'Inventario inicial', inicial, g.usuario['id_usuario'],
                     observaciones='Alta del material')
        conn.commit()
    return jsonify({'exito': True, 'mensaje': f"{c['nombre_material']} se dio de alta", 'id_material': id_material}), 201


@bp.put('/materias/<int:id_material>')
@requiere_modulo('materia_prima')
def editar_mp(id_material):
    """Edita datos del material. Las existencias NO se editan aquí: se mueven en Entradas y salidas."""
    solo_perfiles('Almacenista')
    c = _campos_mp(datos_json(request, ('nombre_material', 'categoria', 'unidad')))
    c['id'] = id_material
    with conexion() as conn:
        cur = conn.cursor()
        cur.execute("""UPDATE materias_primas SET nombre_material=%(nombre_material)s, categoria=%(categoria)s,
                              unidad=%(unidad)s, precio_unitario=%(precio_unitario)s, stock_minimo=%(stock_minimo)s,
                              id_proveedor=%(id_proveedor)s WHERE id_material=%(id)s""", c)
        if not cur.rowcount:
            cur.execute("SELECT 1 FROM materias_primas WHERE id_material = %s", (id_material,))
            if not cur.fetchone():
                raise ErrorNegocio('El material no existe', 404)
        conn.commit()
    return jsonify({'exito': True, 'mensaje': 'Material actualizado'})


@bp.put('/materias/<int:id_material>/estado')
@requiere_modulo('materia_prima')
def estado_mp(id_material):
    solo_perfiles('Almacenista')
    activo = 1 if datos_json(request).get('estado') else 0
    with conexion() as conn:
        cur = conn.cursor()
        cur.execute("UPDATE materias_primas SET estado = %s WHERE id_material = %s", (activo, id_material))
        conn.commit()
    return jsonify({'exito': True, 'mensaje': 'Material reactivado' if activo else 'Material dado de baja'})


# ---------------------------------------------------------------- proveedores
def _campos_proveedor(d):
    return {
        'nombre_empresa': texto(d.get('nombre_empresa'), 'empresa', 120),
        'contacto': texto(d.get('contacto'), 'contacto', 100, False),
        'telefono': texto(d.get('telefono'), 'teléfono', 30, False),
        'correo': correo(d['correo']) if d.get('correo') else None,
        'direccion': texto(d.get('direccion'), 'dirección', 255, False),
        'categoria_insumos': texto(d.get('categoria_insumos'), 'categoría de insumos', 100, False),
        'condiciones_pago': texto(d.get('condiciones_pago'), 'condiciones de pago', 100, False) or 'Contado',
        'notas': texto(d.get('notas'), 'notas', 1000, False),
    }


@bp.get('/proveedores')
@requiere_modulo('compras', 'materia_prima')
def lista_proveedores():
    todos = request.args.get('estado') == 'todos'
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(f"""SELECT pr.*, COUNT(DISTINCT m.id_material) AS materiales,
                               (SELECT COUNT(*) FROM ordenes_compra o WHERE o.id_proveedor = pr.id_proveedor) AS ordenes,
                               (SELECT COALESCE(SUM(total),0) FROM ordenes_compra o WHERE o.id_proveedor = pr.id_proveedor
                                  AND o.estado = 'Recibida') AS comprado
                        FROM proveedores pr LEFT JOIN materias_primas m ON m.id_proveedor = pr.id_proveedor AND m.estado = 1
                        {'' if todos else 'WHERE pr.estado = 1'}
                        GROUP BY pr.id_proveedor ORDER BY pr.nombre_empresa""")
        return jsonify({'exito': True, 'proveedores': cur.fetchall()})


@bp.post('/proveedores')
@requiere_modulo('compras')
def crear_proveedor():
    solo_perfiles('Almacenista')
    c = _campos_proveedor(datos_json(request, ('nombre_empresa',)))
    with conexion() as conn:
        cur = conn.cursor()
        cur.execute("""INSERT INTO proveedores (nombre_empresa, contacto, telefono, correo, direccion, categoria_insumos,
                                                condiciones_pago, notas)
                       VALUES (%(nombre_empresa)s,%(contacto)s,%(telefono)s,%(correo)s,%(direccion)s,%(categoria_insumos)s,
                               %(condiciones_pago)s,%(notas)s)""", c)
        conn.commit()
    return jsonify({'exito': True, 'mensaje': 'Proveedor registrado', 'id_proveedor': cur.lastrowid}), 201


@bp.put('/proveedores/<int:id_proveedor>')
@requiere_modulo('compras')
def editar_proveedor(id_proveedor):
    solo_perfiles('Almacenista')
    c = _campos_proveedor(datos_json(request, ('nombre_empresa',)))
    c['id'] = id_proveedor
    with conexion() as conn:
        cur = conn.cursor()
        cur.execute("""UPDATE proveedores SET nombre_empresa=%(nombre_empresa)s, contacto=%(contacto)s, telefono=%(telefono)s,
                              correo=%(correo)s, direccion=%(direccion)s, categoria_insumos=%(categoria_insumos)s,
                              condiciones_pago=%(condiciones_pago)s, notas=%(notas)s WHERE id_proveedor=%(id)s""", c)
        conn.commit()
    return jsonify({'exito': True, 'mensaje': 'Proveedor actualizado'})


@bp.put('/proveedores/<int:id_proveedor>/estado')
@requiere_modulo('compras')
def estado_proveedor(id_proveedor):
    solo_perfiles('Almacenista')
    activo = 1 if datos_json(request).get('estado') else 0
    with conexion() as conn:
        cur = conn.cursor()
        cur.execute("UPDATE proveedores SET estado = %s WHERE id_proveedor = %s", (activo, id_proveedor))
        conn.commit()
    return jsonify({'exito': True, 'mensaje': 'Proveedor reactivado' if activo else 'Proveedor dado de baja'})
