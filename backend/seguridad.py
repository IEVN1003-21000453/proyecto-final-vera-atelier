"""Inicio de sesión con token firmado y permisos por perfil.

- El login regresa un token (itsdangerous, viene con Flask) que Angular manda en cada
  petición como encabezado  Authorization: Bearer <token>.
- @requiere_modulo('produccion') deja pasar solo a usuarios internos con ese módulo en la
  tabla permisos (el Administrador siempre pasa).
- @requiere_cliente deja pasar solo a clientes.
En la ruta, g.usuario tiene {id_usuario, nombre, tipo_usuario, id_cliente}.
"""
from functools import wraps

from flask import g, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from config import Config
from db import ErrorNegocio, conexion

_firma = URLSafeTimedSerializer(Config.SECRET_KEY, salt='vera-sesion')

MODULOS = ['dashboard', 'usuarios', 'ventas', 'compras', 'materia_prima', 'movimientos', 'articulos',
           'produccion', 'inventario_pt', 'pedidos', 'facturacion', 'soporte']


def crear_token(id_usuario):
    return _firma.dumps({'id': id_usuario})


def _usuario_del_token():
    encabezado = request.headers.get('Authorization', '')
    if not encabezado.startswith('Bearer '):
        raise ErrorNegocio('Inicia sesión para continuar', 401)
    try:
        datos = _firma.loads(encabezado[7:], max_age=Config.HORAS_SESION * 3600)
    except SignatureExpired:
        raise ErrorNegocio('Tu sesión expiró, vuelve a iniciar sesión', 401)
    except BadSignature:
        raise ErrorNegocio('Sesión no válida', 401)
    with conexion() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("""SELECT u.id_usuario, u.nombre, u.apellidos, u.tipo_usuario, u.estado, c.id_cliente
                       FROM usuarios u LEFT JOIN clientes c ON c.id_usuario = u.id_usuario
                       WHERE u.id_usuario = %s""", (datos['id'],))
        usuario = cur.fetchone()
        if not usuario or not usuario['estado']:
            raise ErrorNegocio('Tu cuenta está inactiva', 401)
        usuario['modulos'] = modulos_de(cur, usuario['tipo_usuario'])
    return usuario


def modulos_de(cur, tipo_usuario):
    if tipo_usuario == 'Administrador':
        return list(MODULOS)
    if tipo_usuario == 'Cliente':
        return []
    cur.execute("SELECT modulo FROM permisos WHERE tipo_usuario = %s", (tipo_usuario,))
    tiene = {f['modulo'] for f in cur.fetchall()}
    return [m for m in MODULOS if m in tiene]


def requiere_modulo(*modulos):
    """Permite el acceso si el usuario tiene AL MENOS uno de los módulos indicados."""
    def decorador(funcion):
        @wraps(funcion)
        def envoltura(*args, **kwargs):
            g.usuario = _usuario_del_token()
            if g.usuario['tipo_usuario'] == 'Cliente':
                raise ErrorNegocio('Esta sección es solo para el personal de Vera Atelier', 403)
            if modulos and not set(modulos) & set(g.usuario['modulos']):
                raise ErrorNegocio('Tu perfil no tiene permiso para este módulo', 403)
            return funcion(*args, **kwargs)
        return envoltura
    return decorador


def requiere_cliente(funcion):
    @wraps(funcion)
    def envoltura(*args, **kwargs):
        g.usuario = _usuario_del_token()
        if not g.usuario['id_cliente']:
            raise ErrorNegocio('Inicia sesión con una cuenta de cliente', 403)
        return funcion(*args, **kwargs)
    return envoltura


def requiere_sesion(funcion):
    """Cualquier usuario con sesión (cliente o personal)."""
    @wraps(funcion)
    def envoltura(*args, **kwargs):
        g.usuario = _usuario_del_token()
        return funcion(*args, **kwargs)
    return envoltura
