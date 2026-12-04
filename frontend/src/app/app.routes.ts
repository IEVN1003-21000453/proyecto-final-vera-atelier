import { Routes } from '@angular/router';
import { clienteGuard, invitadoGuard, personalGuard } from './core/guards';

const erp = (ruta: string, modulo: string, cargar: () => Promise<any>, titulo: string) =>
  ({ path: ruta, loadComponent: cargar, canActivate: [personalGuard], data: { modulo }, title: `${titulo} · Vera Atelier ERP` });

export const routes: Routes = [
  // ---------------- Sitio web (clientes)
  {
    path: '',
    loadComponent: () => import('./sitio/layout-sitio').then((m) => m.LayoutSitio),
    children: [
      { path: '', loadComponent: () => import('./sitio/inicio').then((m) => m.Inicio), title: 'Vera Atelier · Flores eternas hechas a mano en León' },
      { path: 'producto/:id', loadComponent: () => import('./sitio/producto-detalle').then((m) => m.ProductoDetalle) },
      { path: 'carrito', canActivate: [clienteGuard], loadComponent: () => import('./sitio/carrito').then((m) => m.Carrito), title: 'Tu carrito · Vera Atelier' },
      { path: 'mi-cuenta', canActivate: [clienteGuard], loadComponent: () => import('./sitio/cuenta').then((m) => m.Cuenta), title: 'Mi cuenta · Vera Atelier' },
      { path: 'mi-cuenta/pedidos/:id', canActivate: [clienteGuard], loadComponent: () => import('./sitio/pedido-cliente').then((m) => m.PedidoCliente), title: 'Mi pedido · Vera Atelier' },
      { path: 'politicas', loadComponent: () => import('./sitio/politicas').then((m) => m.Politicas), title: 'Políticas y aviso de privacidad · Vera Atelier' },
    ],
  },
  { path: 'login', canActivate: [invitadoGuard], loadComponent: () => import('./sitio/acceso').then((m) => m.Acceso), data: { modo: 'login' }, title: 'Iniciar sesión · Vera Atelier' },
  { path: 'registro', canActivate: [invitadoGuard], loadComponent: () => import('./sitio/acceso').then((m) => m.Acceso), data: { modo: 'registro' }, title: 'Crear cuenta · Vera Atelier' },

  // ---------------- ERP (personal interno)
  {
    path: 'erp',
    canActivate: [personalGuard],
    loadComponent: () => import('./erp/layout-erp').then((m) => m.LayoutErp),
    children: [
      { path: '', pathMatch: 'full', loadComponent: () => import('./erp/inicio-erp').then((m) => m.InicioErp) },
      erp('dashboard', 'dashboard', () => import('./erp/dashboard').then((m) => m.Dashboard), 'Dashboard'),
      erp('usuarios', 'usuarios', () => import('./erp/usuarios').then((m) => m.Usuarios), 'Usuarios y permisos'),
      erp('ventas', 'ventas', () => import('./erp/ventas').then((m) => m.Ventas), 'Control de ventas'),
      erp('compras', 'compras', () => import('./erp/compras').then((m) => m.Compras), 'Control de compras'),
      erp('materia-prima', 'materia_prima', () => import('./erp/materia-prima').then((m) => m.MateriaPrima), 'Materia prima'),
      erp('movimientos', 'movimientos', () => import('./erp/movimientos').then((m) => m.Movimientos), 'Entradas y salidas'),
      erp('articulos', 'articulos', () => import('./erp/articulos').then((m) => m.Articulos), 'Registro de artículos'),
      erp('produccion', 'produccion', () => import('./erp/produccion').then((m) => m.Produccion), 'Pedidos y producción'),
      erp('producto-terminado', 'inventario_pt', () => import('./erp/producto-terminado').then((m) => m.ProductoTerminado), 'Producto terminado'),
      erp('pedidos', 'pedidos', () => import('./erp/pedidos').then((m) => m.Pedidos), 'Control de pedidos'),
      erp('facturacion', 'facturacion', () => import('./erp/facturacion').then((m) => m.Facturacion), 'Facturación'),
      erp('soporte', 'soporte', () => import('./erp/soporte').then((m) => m.Soporte), 'Soporte'),
    ],
  },
  { path: '**', redirectTo: '' },
];
