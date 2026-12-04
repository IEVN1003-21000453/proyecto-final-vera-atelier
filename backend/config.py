"""Configuración leída del archivo .env (ver .env.example)."""
import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    DB = {
        'host': os.getenv('DB_HOST', '127.0.0.1'),
        'port': int(os.getenv('DB_PORT', 3306)),
        'user': os.getenv('DB_USER', 'root'),
        'password': os.getenv('DB_PASSWORD', ''),
        'database': os.getenv('DB_NAME', 'vera_atelier'),
        'charset': 'utf8mb4',
        'collation': 'utf8mb4_unicode_ci',
    }
    SECRET_KEY = os.getenv('SECRET_KEY', 'vera-atelier-desarrollo')
    HORAS_SESION = 12                       # el token del login dura 12 horas
    COSTO_ENVIO_LOCAL = 60.00               # envío dentro de León
    IVA = 0.16                              # los precios ya incluyen IVA
    CARPETA_UPLOADS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
    EXTENSIONES_IMAGEN = {'jpg', 'jpeg', 'png', 'webp'}

    # ---- Red local y PWA
    PUERTO = int(os.getenv('PUERTO', 5000))                 # https://IP-DE-LA-PC:5000  (sitio, ERP y API)
    PUERTO_INSTALACION = int(os.getenv('PUERTO_INSTALACION', 5001))   # http://IP-DE-LA-PC:5001 (certificado y pasos)
    HTTPS = os.getenv('HTTPS', '1') == '1'                  # 0 = solo HTTP (la app ya no se podrá instalar)
    EN_RED = os.getenv('EN_RED', '1') == '1'                # 1 = otros dispositivos de la red pueden entrar
    CARPETA_FRONTEND = os.getenv('CARPETA_FRONTEND') or os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'frontend', 'dist', 'vera-frontend', 'browser')
