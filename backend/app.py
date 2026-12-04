"""Vera Atelier · API REST (Flask) + servidor de la app (PWA)

Ejecutar:  python app.py
  https://IP-DE-LA-PC:5000        sitio web, ERP y API (/api), listo para instalarse como app
  http://IP-DE-LA-PC:5001         página para descargar el certificado e instalar la app en cada dispositivo
Cada módulo de la API vive en routes/<modulo>.py como un Blueprint.
La app de Angular se compila con 4-compilar-cambios.bat (ng build) y Flask la sirve desde frontend/dist.
"""
import mimetypes
import os
from datetime import date, datetime
from decimal import Decimal

from flask import Flask, jsonify, request, send_from_directory
from flask.json.provider import DefaultJSONProvider
from flask_cors import CORS
from mysql.connector import Error as ErrorMySQL

from config import Config
from db import ErrorNegocio, conexion
import red
from routes import BLUEPRINTS


class JSONVera(DefaultJSONProvider):
    """Decimal → número y fechas → texto ISO (2026-11-27T10:30:00) para que Angular las entienda."""

    def default(self, o):
        if isinstance(o, Decimal):
            return float(o)
        if isinstance(o, (datetime, date)):
            return o.isoformat()
        return super().default(o)


app = Flask(__name__)
app.json = JSONVera(app)
app.config.from_object(Config)
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024          # fotos de hasta 5 MB
CORS(app, resources={r'/api/*': {'origins': '*'}, r'/uploads/*': {'origins': '*'}})

for bp in BLUEPRINTS:
    app.register_blueprint(bp)

# Windows a veces registra .js como text/plain y el navegador se niega a ejecutarlo: lo fijamos aquí.
for tipo, extension in (('application/javascript', '.js'), ('application/javascript', '.mjs'), ('text/css', '.css'),
                        ('application/manifest+json', '.webmanifest'), ('application/json', '.json'),
                        ('image/svg+xml', '.svg'), ('image/webp', '.webp'), ('font/woff2', '.woff2')):
    mimetypes.add_type(tipo, extension)


@app.get('/api/health')
def salud():
    with conexion() as conn:
        cur = conn.cursor()
        cur.execute('SELECT DATABASE()')
        base = cur.fetchone()[0]
    return jsonify({'exito': True, 'mensaje': 'API de Vera Atelier funcionando', 'base_de_datos': base})


@app.get('/uploads/<path:archivo>')
def archivo_subido(archivo):
    return send_from_directory(Config.CARPETA_UPLOADS, archivo)


# ---------------------------------------------------------------- la app de Angular (PWA)
SIN_CACHE = {'index.html', 'ngsw.json', 'ngsw-worker.js', 'safety-worker.js', 'worker-basic.min.js',
             'manifest.webmanifest'}


@app.get('/', defaults={'ruta': ''})
@app.get('/<path:ruta>')
def app_angular(ruta):
    """Archivos del build de Angular. Cualquier otra ruta (/erp/pedidos, /mi-cuenta…) regresa index.html."""
    if ruta.startswith(('api/', 'uploads/')):
        return jsonify({'exito': False, 'mensaje': 'Ruta no encontrada'}), 404
    carpeta = Config.CARPETA_FRONTEND
    if not os.path.isfile(os.path.join(carpeta, 'index.html')):
        return ('<h1 style="font-family:sans-serif">Falta compilar la app</h1><p style="font-family:sans-serif">'
                'Ejecuta <b>4-compilar-cambios.bat</b> (o <code>npx ng build</code> dentro de frontend) '
                'y recarga esta página.</p>'), 503
    archivo = ruta if ruta and os.path.isfile(os.path.join(carpeta, ruta)) else 'index.html'
    respuesta = send_from_directory(carpeta, archivo)
    nombre = os.path.basename(archivo)
    if nombre in SIN_CACHE:
        respuesta.headers['Cache-Control'] = 'no-cache'
    elif '-' in nombre and nombre.rsplit('.', 1)[-1] in ('js', 'css'):
        respuesta.headers['Cache-Control'] = 'public, max-age=31536000, immutable'   # llevan hash en el nombre
    return respuesta


@app.errorhandler(ErrorNegocio)
def error_negocio(e):
    return jsonify({'exito': False, 'mensaje': e.mensaje}), e.status


@app.errorhandler(ErrorMySQL)
def error_mysql(e):
    print('Error de MySQL:', e)
    if getattr(e, 'errno', None) in (1045, 1049, 2003, 2005):
        return jsonify({'exito': False, 'mensaje': 'No hay conexión con la base de datos. Revisa que MySQL esté encendido y el archivo .env'}), 500
    if getattr(e, 'errno', None) == 1062:
        return jsonify({'exito': False, 'mensaje': 'Ese registro ya existe (dato duplicado)'}), 409
    if getattr(e, 'errno', None) in (1451, 1452):
        return jsonify({'exito': False, 'mensaje': 'No se puede completar: el registro está relacionado con otros datos'}), 409
    return jsonify({'exito': False, 'mensaje': 'Error en la base de datos'}), 500


@app.errorhandler(404)
def no_encontrado(_e):
    return jsonify({'exito': False, 'mensaje': 'Ruta no encontrada'}), 404


@app.errorhandler(Exception)
def error_general(e):
    if hasattr(e, 'code') and isinstance(getattr(e, 'code'), int):
        return jsonify({'exito': False, 'mensaje': str(e)}), e.code
    print('Error inesperado:', repr(e))
    return jsonify({'exito': False, 'mensaje': 'Ocurrió un error inesperado en el servidor'}), 500


def arrancar():
    os.makedirs(Config.CARPETA_UPLOADS, exist_ok=True)
    anfitrion = '0.0.0.0' if Config.EN_RED else '127.0.0.1'
    ips = red.ips_locales() if Config.EN_RED else []
    certificado = red.asegurar_certificados(ips) if Config.HTTPS else None
    esquema = 'https' if certificado else 'http'

    print('\n  ===============================================================')
    print('   VERA ATELIER funcionando. No cierres esta ventana.')
    print('  ===============================================================')
    print(f'   En esta computadora:   {esquema}://localhost:{Config.PUERTO}')
    for ip in ips:
        print(f'   En la red (wifi):      {esquema}://{ip}:{Config.PUERTO}')
    if certificado and ips:
        if red.iniciar_pagina_instalacion(Config.PUERTO, Config.PUERTO_INSTALACION):
            print(f'   Instalar en celulares: http://{ips[0]}:{Config.PUERTO_INSTALACION}  (certificado y pasos)')
    if not os.path.isfile(os.path.join(Config.CARPETA_FRONTEND, 'index.html')):
        print('   [aviso] Falta compilar la app: ejecuta 4-compilar-cambios.bat')
    print('  ===============================================================\n')

    # debug=False: con la app abierta a la red, el modo debug permitiría ejecutar código desde el navegador.
    app.run(host=anfitrion, port=Config.PUERTO, debug=os.getenv('MODO') == 'desarrollo' and not Config.EN_RED,
            threaded=True, ssl_context=certificado)


if __name__ == '__main__':
    arrancar()
