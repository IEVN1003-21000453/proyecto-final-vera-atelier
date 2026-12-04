"""Inicio de sesión y registro de clientes."""
from flask import Blueprint, g, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from db import ErrorNegocio, conexion, datos_json
from routes._comun import contrasena, correo, texto
from seguridad import crear_token, modulos_de, requiere_sesion

bp = Blueprint('auth', __name__, url_prefix='/api/auth')


def _sesion(cur, id_usuario):
    cur.execute("""SELECT u.id_usuario, u.nombre, u.apellidos, u.correo, u.telefono, u.tipo_usuario, c.id_cliente
                   FROM usuarios u LEFT JOIN clientes c ON c.id_usuario = u.id_usuario
                   WHERE u.id_usuario = %s""", (id_usuario,))
    usuario = cur.fetchone()
    usuario['modulos'] = modulos_de(cur, usuario['tipo_usuario'])
    return {'token': crear_token(id_usuario), 'usuario': usuario}


@bp.post('/login')
def login():
    datos = datos_json(request, ('correo', 'password'))
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT id_usuario, password_hash, estado FROM usuarios WHERE correo = %s",
                    (datos['correo'].strip().lower(),))
        u = cur.fetchone()
        if not u or not check_password_hash(u['password_hash'], datos['password']):
            raise ErrorNegocio('Correo o contraseña incorrectos', 401)
        if not u['estado']:
            raise ErrorNegocio('Tu cuenta está inactiva. Contacta al administrador.', 403)
        sesion = _sesion(cur, u['id_usuario'])
    return jsonify({'exito': True, 'mensaje': f"¡Hola, {sesion['usuario']['nombre']}!", **sesion})


@bp.post('/registro')
def registro():
    datos = datos_json(request, ('nombre', 'apellidos', 'correo', 'password'))
    if not datos.get('acepta_terminos'):
        raise ErrorNegocio('Debes aceptar los términos y el aviso de privacidad')
    nombre, apellidos = texto(datos['nombre'], 'nombre', 100), texto(datos['apellidos'], 'apellidos', 100)
    mail, telefono = correo(datos['correo']), texto(datos.get('telefono'), 'teléfono', 20, False)
    clave = contrasena(datos['password'])
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT 1 FROM usuarios WHERE correo = %s", (mail,))
        if cur.fetchone():
            raise ErrorNegocio('Ya existe una cuenta con ese correo', 409)
        cur.execute("""INSERT INTO usuarios (nombre, apellidos, correo, password_hash, telefono, tipo_usuario)
                       VALUES (%s,%s,%s,%s,%s,'Cliente')""",
                    (nombre, apellidos, mail, generate_password_hash(clave), telefono))
        id_usuario = cur.lastrowid
        cur.execute("""INSERT INTO clientes (id_usuario, nombre, apellidos, correo_electronico, telefono,
                                             direccion, codigo_postal)
                       VALUES (%s,%s,%s,%s,%s,%s,%s)""",
                    (id_usuario, nombre, apellidos, mail, telefono,
                     texto(datos.get('direccion'), 'dirección', 255, False),
                     texto(datos.get('codigo_postal'), 'código postal', 10, False)))
        conn.commit()
        sesion = _sesion(cur, id_usuario)
    return jsonify({'exito': True, 'mensaje': 'Tu cuenta fue creada. ¡Bienvenida a Vera Atelier!', **sesion}), 201


@bp.get('/yo')
@requiere_sesion
def yo():
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        sesion = _sesion(cur, g.usuario['id_usuario'])
    return jsonify({'exito': True, 'usuario': sesion['usuario']})
