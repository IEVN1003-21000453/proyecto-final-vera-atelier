import { Component, inject, signal } from '@angular/core';
import { NavigationEnd, Router, RouterLink, RouterOutlet } from '@angular/router';
import { filter } from 'rxjs';
import { AuthService } from '../core/auth.service';
import { CarritoService } from '../core/carrito.service';
import { NEGOCIO } from '../core/negocio';
import { Icono } from '../shared/icono';
import { InstalarApp } from '../shared/instalar-app';

@Component({
  selector: 'app-layout-sitio',
  imports: [RouterOutlet, RouterLink, Icono, InstalarApp],
  host: { '(document:click)': 'menuCuenta.set(false)' },
  templateUrl: './layout-sitio.html',
})
export class LayoutSitio {
  auth = inject(AuthService);
  carrito = inject(CarritoService);
  negocio = NEGOCIO;
  menuMovil = signal(false);
  menuCuenta = signal(false);
  anio = new Date().getFullYear();
  enlaces = [
    { texto: 'Inicio', ancla: 'inicio' },
    { texto: 'Nosotros', ancla: 'nosotros' },
    { texto: 'Catálogo', ancla: 'catalogo' },
    { texto: 'Cómo pedir', ancla: 'como-pedir' },
    { texto: 'Contacto', ancla: 'contacto' },
  ];

  constructor() {
    inject(Router).events.pipe(filter((e) => e instanceof NavigationEnd)).subscribe(() => this.menuMovil.set(false));
  }
}
