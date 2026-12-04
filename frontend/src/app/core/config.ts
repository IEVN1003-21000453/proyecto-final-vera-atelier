/**
 * La app y la API viven en el mismo servidor (Flask), así que basta con rutas relativas:
 * funciona igual en https://localhost:5000, en https://192.168.x.x:5000 desde un celular
 * o en modo desarrollo (ng serve usa proxy.conf.json para mandar /api a Flask).
 */
export const SERVIDOR = '';
export const API = '/api';
