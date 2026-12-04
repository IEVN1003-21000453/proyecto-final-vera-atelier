import { Component, computed, inject, signal } from '@angular/core';
import { NavigationEnd, Router, RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { filter } from 'rxjs';
import { AuthService, RUTAS_MODULO } from '../core/auth.service';
import { Icono } from '../shared/icono';
import { InstalarApp } from '../shared/instalar-app';

const MENU = [
  { grupo: 'General', items: [
    { modulo: 'dashboard', texto: 'Dashboard' },
    { modulo: 'usuarios', texto: 'Usuarios y permisos' },
  ] },
  { grupo: 'Ventas', items: [
    { modulo: 'pedidos', texto: 'Control de pedidos' },
    { modulo: 'ventas', texto: 'Control de ventas' },
    { modulo: 'facturacion', texto: 'Facturación' },
    { modulo: 'soporte', texto: 'Soporte' },
  ] },
  { grupo: 'Taller', items: [
    { modulo: 'produccion', texto: 'Pedidos y producción' },
    { modulo: 'inventario_pt', texto: 'Producto terminado' },
    { modulo: 'articulos', texto: 'Registro de artículos' },
  ] },
  { grupo: 'Almacén', items: [
    { modulo: 'materia_prima', texto: 'Materia prima' },
    { modulo: 'movimientos', texto: 'Entradas y salidas' },
    { modulo: 'compras', texto: 'Compras y proveedores' },
  ] },
];

const PERFIL: Record<string, string> = {
  Administrador: 'Administrador general', Almacenista: 'Almacenista', Produccion: 'Producción', Ventas: 'Ventas', Atencion: 'Atención al cliente',
};

/** Estructura del ERP: Sidebar de Flowbite con los módulos que permite el perfil. */
@Component({
  selector: 'app-layout-erp',
  imports: [RouterOutlet, RouterLink, RouterLinkActive, Icono, InstalarApp],
  templateUrl: './layout-erp.html',
})
export class LayoutErp {
  auth = inject(AuthService);
  abierto = signal(false);
  perfil = computed(() => PERFIL[this.auth.usuario()?.tipo_usuario ?? ''] ?? '');
  menu = computed(() => MENU
    .map((g) => ({ ...g, items: g.items.filter((i) => this.auth.tiene(i.modulo)).map((i) => ({ ...i, ruta: '/erp/' + RUTAS_MODULO[i.modulo] })) }))
    .filter((g) => g.items.length));

  constructor() {
    inject(Router).events.pipe(filter((e) => e instanceof NavigationEnd)).subscribe(() => {
      this.abierto.set(false);
      this.auth.refrescar();       // si el administrador cambió los permisos, el menú se actualiza
    });
  }
}
