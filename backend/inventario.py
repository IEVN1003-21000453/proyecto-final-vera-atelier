"""Movimientos de inventario: cada cambio de existencias deja su renglón en el Kardex.

Se llaman con el MISMO cursor de la ruta, dentro de su transacción: si algo falla,
la ruta hace rollback y no queda nada a medias.
"""
from db import ErrorNegocio


def mover_mp(cur, id_material, tipo, motivo, cantidad, id_usuario=None, id_orden=None,
             id_produccion=None, observaciones=None):
    """tipo 'Entrada' suma, 'Salida' resta. Regresa la nueva existencia."""
    cantidad = float(cantidad)
    if cantidad <= 0:
        raise ErrorNegocio('La cantidad debe ser mayor a cero')
    cur.execute("SELECT nombre_material, existencias, unidad FROM materias_primas WHERE id_material = %s FOR UPDATE",
                (id_material,))
    mp = cur.fetchone()
    if not mp:
        raise ErrorNegocio('La materia prima no existe', 404)
    nueva = float(mp['existencias']) + (cantidad if tipo == 'Entrada' else -cantidad)
    if nueva < 0:
        raise ErrorNegocio(f"No hay suficiente {mp['nombre_material']}: hay {float(mp['existencias']):g} "
                           f"{mp['unidad']} y se necesitan {cantidad:g}", 409)
    cur.execute("UPDATE materias_primas SET existencias = %s WHERE id_material = %s", (nueva, id_material))
    cur.execute("""INSERT INTO movimientos_mp (id_material, tipo, motivo, cantidad, existencia_resultante, id_usuario,
                                               id_orden, id_produccion, observaciones)
                   VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                (id_material, tipo, motivo, cantidad, nueva, id_usuario, id_orden, id_produccion, observaciones))
    return nueva


def mover_pt(cur, id_producto, tipo, motivo, cantidad, id_usuario=None, id_produccion=None, id_pedido=None):
    cantidad = int(cantidad)
    if cantidad <= 0:
        raise ErrorNegocio('La cantidad debe ser mayor a cero')
    cur.execute("INSERT IGNORE INTO inventario_pt (id_producto, existencias) VALUES (%s, 0)", (id_producto,))
    cur.execute("""SELECT i.existencias, p.nombre_producto, p.color FROM inventario_pt i
                   JOIN productos p ON p.id_producto = i.id_producto
                   WHERE i.id_producto = %s FOR UPDATE""", (id_producto,))
    pt = cur.fetchone()
    nueva = int(pt['existencias']) + (cantidad if tipo == 'Entrada' else -cantidad)
    if nueva < 0:
        raise ErrorNegocio(f"No hay suficiente producto terminado de {pt['nombre_producto']} ({pt['color']}): "
                           f"hay {pt['existencias']}", 409)
    cur.execute("UPDATE inventario_pt SET existencias = %s WHERE id_producto = %s", (nueva, id_producto))
    cur.execute("""INSERT INTO movimientos_pt (id_producto, tipo, motivo, cantidad, existencia_resultante, id_usuario,
                                               id_produccion, id_pedido)
                   VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""",
                (id_producto, tipo, motivo, cantidad, nueva, id_usuario, id_produccion, id_pedido))
    return nueva
