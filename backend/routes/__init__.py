"""Registro de Blueprints: un archivo por módulo del sistema."""
from routes import (articulos, auth, catalogo, cliente, clientes, compras, dashboard, facturas, inventario_pt, materias,
                    movimientos, pedidos, produccion, soporte, usuarios, ventas)

BLUEPRINTS = [auth.bp, catalogo.bp, cliente.bp, clientes.bp, dashboard.bp, usuarios.bp, ventas.bp, compras.bp, materias.bp,
              movimientos.bp, articulos.bp, produccion.bp, inventario_pt.bp, pedidos.bp, facturas.bp, soporte.bp]
