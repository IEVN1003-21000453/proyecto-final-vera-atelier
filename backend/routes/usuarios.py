"""Dashboard → Administración de usuarios y permisos por perfil (solo Administrador)."""
from flask import Blueprint, g, jsonify, request
from werkzeug.security import generate_password_hash

from db import ErrorNegocio, conexion, datos_json
from routes._comun import contrasena, correo, texto
from seguridad import MODULOS, requiere_modulo

bp = Blueprint('usuarios', __name__, url_prefix='/api')

PERFILES_INTERNOS = ['Administrador', 'Almacenista', 'Produccion', 'Ventas', 'Atencion']
NOMBRES_MODULOS = {
    'dashboard': 'Dashboard', 'usuarios': 'Usuarios y permisos', 'ventas': 'Control de ventas',
    'compras': 'Control de compras', 'materia_prima': 'Inventario de materia prima',
    'movimientos': 'Entradas y salidas', 'articulos': 'Registro de artículos', 'produccion': 'Pedidos y producción',
    'inventario_pt': 'Inventario de producto terminado', 'pedidos': 'Control de pedidos',
    'facturacion': 'Facturación', 'soporte': 'Soporte',
}


@bp.get('/usuarios')
@requiere_modulo('usuarios')
def lista():
    tipo = request.args.get('tipo', 'internos')
    condicion = "u.tipo_usuario <> 'Cliente'" if tipo == 'internos' else (
        "u.tipo_usuario = 'Cliente'" if tipo == 'clientes' else '1=1')
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(f"""SELECT u.id_usuario, u.nombre, u.apellidos, u.correo, u.telefono, u.tipo_usuario, u.estado,
                               u.fecha_registro, c.id_cliente,
                               (SELECT COUNT(*) FROM pedidos p WHERE p.id_cliente = c.id_cliente) AS pedidos
                        FROM usuarios u LEFT JOIN clientes c ON c.id_usuario = u.id_usuario
                        WHERE {condicion} ORDER BY u.estado DESC, FIELD(u.tipo_usuario,'Administrador','Almacenista',
                              'Produccion','Ventas','Atencion','Cliente'), u.nombre""")
        usuarios = cur.fetchall()
        cur.execute("SELECT tipo_usuario, COUNT(*) AS n FROM usuarios WHERE estado = 1 GROUP BY tipo_usuario")
        conteo = {f['tipo_usuario']: f['n'] for f in cur.fetchall()}
    return jsonify({'exito': True, 'usuarios': usuarios, 'conteo': conteo, 'perfiles': PERFILES_INTERNOS})


@bp.post('/usuarios')
@requiere_modulo('usuarios')
def crear():
    d = datos_json(request, ('nombre', 'apellidos', 'correo', 'password', 'tipo_usuario'))
    if d['tipo_usuario'] not in PERFILES_INTERNOS:
        raise ErrorNegocio('Perfil no válido. Los clientes se registran desde el sitio web.')
    mail = correo(d['correo'])
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT 1 FROM usuarios WHERE correo = %s", (mail,))
        if cur.fetchone():
            raise ErrorNegocio('Ya existe un usuario con ese correo', 409)
        cur.execute("""INSERT INTO usuarios (nombre, apellidos, correo, password_hash, telefono, tipo_usuario)
                       VALUES (%s,%s,%s,%s,%s,%s)""",
                    (texto(d['nombre'], 'nombre', 100), texto(d['apellidos'], 'apellidos', 100), mail,
                     generate_password_hash(contrasena(d['password'])), texto(d.get('telefono'), 'teléfono', 20, False),
                     d['tipo_usuario']))
        conn.commit()
    return jsonify({'exito': True, 'mensaje': 'Usuario creado', 'id_usuario': cur.lastrowid}), 201


@bp.put('/usuarios/<int:id_usuario>')
@requiere_modulo('usuarios')
def editar(id_usuario):
    d = datos_json(request, ('nombre', 'apellidos', 'correo'))
    mail = correo(d['correo'])
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT tipo_usuario FROM usuarios WHERE id_usuario = %s", (id_usuario,))
        u = cur.fetchone()
        if not u:
            raise ErrorNegocio('El usuario no existe', 404)
        tipo = d.get('tipo_usuario') or u['tipo_usuario']
        if u['tipo_usuario'] == 'Cliente' and tipo != 'Cliente' or u['tipo_usuario'] != 'Cliente' and tipo not in PERFILES_INTERNOS:
            raise ErrorNegocio('No se puede convertir un cliente en personal (ni al revés)')
        if id_usuario == g.usuario['id_usuario'] and tipo != 'Administrador':
            raise ErrorNegocio('No puedes quitarte a ti mismo el perfil de Administrador')
        cur.execute("SELECT 1 FROM usuarios WHERE correo = %s AND id_usuario <> %s", (mail, id_usuario))
        if cur.fetchone():
            raise ErrorNegocio('Otro usuario ya usa ese correo', 409)
        cur.execute("UPDATE usuarios SET nombre=%s, apellidos=%s, correo=%s, telefono=%s, tipo_usuario=%s WHERE id_usuario=%s",
                    (texto(d['nombre'], 'nombre', 100), texto(d['apellidos'], 'apellidos', 100), mail,
                     texto(d.get('telefono'), 'teléfono', 20, False), tipo, id_usuario))
        if tipo == 'Cliente':
            cur.execute("UPDATE clientes SET nombre=%s, apellidos=%s, correo_electronico=%s, telefono=%s WHERE id_usuario=%s",
                        (d['nombre'].strip(), d['apellidos'].strip(), mail, d.get('telefono'), id_usuario))
        if d.get('password'):
            cur.execute("UPDATE usuarios SET password_hash = %s WHERE id_usuario = %s",
                        (generate_password_hash(contrasena(d['password'])), id_usuario))
        conn.commit()
    return jsonify({'exito': True, 'mensaje': 'Usuario actualizado'})


@bp.put('/usuarios/<int:id_usuario>/estado')
@requiere_modulo('usuarios')
def estado(id_usuario):
    activo = 1 if datos_json(request).get('estado') else 0
    if id_usuario == g.usuario['id_usuario'] and not activo:
        raise ErrorNegocio('No puedes darte de baja a ti mismo')
    with conexion() as conn:
        cur = conn.cursor()
        cur.execute("UPDATE usuarios SET estado = %s WHERE id_usuario = %s", (activo, id_usuario))
        conn.commit()
    return jsonify({'exito': True, 'mensaje': 'Usuario reactivado' if activo else 'Usuario dado de baja (ya no puede entrar)'})


@bp.get('/permisos')
@requiere_modulo('usuarios')
def permisos():
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT tipo_usuario, modulo FROM permisos")
        matriz = {p: [] for p in PERFILES_INTERNOS}
        for f in cur.fetchall():
            matriz[f['tipo_usuario']].append(f['modulo'])
    matriz['Administrador'] = list(MODULOS)
    return jsonify({'exito': True, 'matriz': matriz, 'modulos': [{'clave': m, 'nombre': NOMBRES_MODULOS[m]} for m in MODULOS],
                    'perfiles': PERFILES_INTERNOS})


@bp.put('/permisos')
@requiere_modulo('usuarios')
def guardar_permisos():
    d = datos_json(request, ('tipo_usuario',))
    perfil = d['tipo_usuario']
    if perfil not in PERFILES_INTERNOS[1:]:
        raise ErrorNegocio('El Administrador siempre tiene todos los módulos' if perfil == 'Administrador' else 'Perfil no válido')
    modulos = [m for m in d.get('modulos') or [] if m in MODULOS and m != 'usuarios']
    with conexion() as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM permisos WHERE tipo_usuario = %s", (perfil,))
        cur.executemany("INSERT INTO permisos (tipo_usuario, modulo) VALUES (%s,%s)", [(perfil, m) for m in modulos])
        conn.commit()
    return jsonify({'exito': True, 'mensaje': f'Permisos de {perfil} guardados. Aplican desde su siguiente acción.'})
