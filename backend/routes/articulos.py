"""Registro de artículos: productos del catálogo, su receta (materia prima por pieza) y su foto."""
import os
import uuid

from flask import Blueprint, jsonify, request
from werkzeug.utils import secure_filename

from config import Config
from db import ErrorNegocio, conexion, datos_json
from routes._comun import numero, texto
from seguridad import requiere_modulo

bp = Blueprint('articulos', __name__, url_prefix='/api/articulos')


def _campos(d):
    return {
        'SKU': texto(d.get('SKU'), 'SKU', 50).upper(),
        'nombre_producto': texto(d.get('nombre_producto'), 'nombre', 120),
        'descripcion': texto(d.get('descripcion'), 'descripción', 2000, False),
        'categoria': texto(d.get('categoria'), 'categoría', 80),
        'color': texto(d.get('color'), 'color', 50, False),
        'precio': numero(d.get('precio'), 'precio', 1),
        'imagen': texto(d.get('imagen'), 'imagen', 255, False),
        'contenido': texto(d.get('contenido'), 'contenido', 255, False),
        'tiempo_elaboracion_horas': numero(d.get('tiempo_elaboracion_horas', 24), 'tiempo de elaboración', 1, entero=True),
        'destacado': 1 if d.get('destacado') else 0,
    }


def _guardar_receta(cur, id_producto, d):
    if 'materiales' not in d and 'instrucciones' not in d:
        return
    cur.execute("""INSERT INTO recetas (id_producto, instrucciones) VALUES (%s,%s)
                   ON DUPLICATE KEY UPDATE instrucciones = VALUES(instrucciones)""",
                (id_producto, texto(d.get('instrucciones'), 'instrucciones', 4000, False)))
    cur.execute("SELECT id_receta FROM recetas WHERE id_producto = %s", (id_producto,))
    id_receta = cur.fetchone()['id_receta']
    if 'materiales' in d:
        vistos = set()
        cur.execute("DELETE FROM receta_materiales WHERE id_receta = %s", (id_receta,))
        for m in d['materiales'] or []:
            if not m.get('id_material') or m['id_material'] in vistos:
                continue
            vistos.add(m['id_material'])
            cur.execute("INSERT INTO receta_materiales (id_receta, id_material, cantidad) VALUES (%s,%s,%s)",
                        (id_receta, m['id_material'], numero(m.get('cantidad'), 'cantidad de material', 0.01)))


@bp.get('')
@requiere_modulo('articulos', 'inventario_pt')
def lista():
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("""SELECT p.*, COALESCE(i.existencias,0) AS existencias_pt,
                              (SELECT COUNT(*) FROM recetas r JOIN receta_materiales rm ON rm.id_receta = r.id_receta
                                WHERE r.id_producto = p.id_producto) AS materiales_receta,
                              (SELECT COALESCE(SUM(d.cantidad),0) FROM pedido_detalles d JOIN pedidos pe ON pe.id_pedido = d.id_pedido
                                WHERE d.id_producto = p.id_producto AND pe.estado_pedido = 'Entregado') AS vendidos
                       FROM productos p LEFT JOIN inventario_pt i ON i.id_producto = p.id_producto
                       ORDER BY p.estado DESC, p.categoria, p.nombre_producto, p.color""")
        productos = cur.fetchall()
        cur.execute("SELECT DISTINCT categoria FROM productos ORDER BY categoria")
        categorias = [f['categoria'] for f in cur.fetchall()]
    return jsonify({'exito': True, 'productos': productos, 'categorias': categorias})


@bp.get('/<int:id_producto>')
@requiere_modulo('articulos')
def detalle(id_producto):
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM productos WHERE id_producto = %s", (id_producto,))
        producto = cur.fetchone()
        if not producto:
            raise ErrorNegocio('El producto no existe', 404)
        cur.execute("SELECT instrucciones FROM recetas WHERE id_producto = %s", (id_producto,))
        r = cur.fetchone()
        producto['instrucciones'] = r['instrucciones'] if r else None
        cur.execute("""SELECT rm.id_material, rm.cantidad, m.nombre_material, m.unidad, m.precio_unitario,
                              ROUND(rm.cantidad * m.precio_unitario, 2) AS costo
                       FROM recetas re JOIN receta_materiales rm ON rm.id_receta = re.id_receta
                       JOIN materias_primas m ON m.id_material = rm.id_material
                       WHERE re.id_producto = %s ORDER BY m.nombre_material""", (id_producto,))
        producto['materiales'] = cur.fetchall()
        producto['costo_materiales'] = round(sum(float(m['costo']) for m in producto['materiales']), 2)
    return jsonify({'exito': True, 'producto': producto})


@bp.post('')
@requiere_modulo('articulos')
def crear():
    d = datos_json(request, ('SKU', 'nombre_producto', 'categoria', 'precio'))
    c = _campos(d)
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT 1 FROM productos WHERE SKU = %s", (c['SKU'],))
        if cur.fetchone():
            raise ErrorNegocio(f"Ya existe un producto con el SKU {c['SKU']}", 409)
        cur.execute("""INSERT INTO productos (SKU, nombre_producto, descripcion, categoria, color, precio, imagen, contenido,
                                              tiempo_elaboracion_horas, destacado)
                       VALUES (%(SKU)s,%(nombre_producto)s,%(descripcion)s,%(categoria)s,%(color)s,%(precio)s,%(imagen)s,
                               %(contenido)s,%(tiempo_elaboracion_horas)s,%(destacado)s)""", c)
        id_producto = cur.lastrowid
        cur.execute("INSERT INTO inventario_pt (id_producto, existencias, stock_minimo) VALUES (%s, 0, %s)",
                    (id_producto, numero(d.get('stock_minimo_pt', 0), 'stock mínimo', 0, entero=True)))
        _guardar_receta(cur, id_producto, d)
        conn.commit()
    return jsonify({'exito': True, 'mensaje': f"{c['nombre_producto']} se registró en el catálogo",
                    'id_producto': id_producto}), 201


@bp.put('/<int:id_producto>')
@requiere_modulo('articulos')
def editar(id_producto):
    d = datos_json(request, ('SKU', 'nombre_producto', 'categoria', 'precio'))
    c = _campos(d)
    c['id'] = id_producto
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT 1 FROM productos WHERE SKU = %s AND id_producto <> %s", (c['SKU'], id_producto))
        if cur.fetchone():
            raise ErrorNegocio(f"Otro producto ya usa el SKU {c['SKU']}", 409)
        cur.execute("""UPDATE productos SET SKU=%(SKU)s, nombre_producto=%(nombre_producto)s, descripcion=%(descripcion)s,
                              categoria=%(categoria)s, color=%(color)s, precio=%(precio)s, imagen=%(imagen)s,
                              contenido=%(contenido)s, tiempo_elaboracion_horas=%(tiempo_elaboracion_horas)s,
                              destacado=%(destacado)s WHERE id_producto=%(id)s""", c)
        _guardar_receta(cur, id_producto, d)
        conn.commit()
    return jsonify({'exito': True, 'mensaje': 'Producto actualizado'})


@bp.put('/<int:id_producto>/estado')
@requiere_modulo('articulos')
def estado(id_producto):
    activo = 1 if datos_json(request).get('estado') else 0
    with conexion() as conn:
        cur = conn.cursor()
        cur.execute("UPDATE productos SET estado = %s WHERE id_producto = %s", (activo, id_producto))
        conn.commit()
    return jsonify({'exito': True, 'mensaje': 'Producto visible en el catálogo' if activo else 'Producto oculto del catálogo'})


@bp.post('/imagen')
@requiere_modulo('articulos')
def subir_imagen():
    archivo = request.files.get('imagen')
    if not archivo or not archivo.filename:
        raise ErrorNegocio('Selecciona una imagen')
    extension = archivo.filename.rsplit('.', 1)[-1].lower()
    if extension not in Config.EXTENSIONES_IMAGEN:
        raise ErrorNegocio('La imagen debe ser JPG, PNG o WEBP')
    os.makedirs(Config.CARPETA_UPLOADS, exist_ok=True)
    nombre = f"{uuid.uuid4().hex[:10]}-{secure_filename(archivo.filename)}"
    archivo.save(os.path.join(Config.CARPETA_UPLOADS, nombre))
    return jsonify({'exito': True, 'mensaje': 'Imagen subida', 'imagen': f'uploads/{nombre}'}), 201
