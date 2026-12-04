import { Component, computed, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { ApiService } from '../core/api.service';
import { AuthService } from '../core/auth.service';
import { AvisosService } from '../core/avisos.service';
import { NEGOCIO } from '../core/negocio';
import { PesosPipe } from '../core/pipes';
import { ETAPAS, FlorProgreso } from '../shared/flor-progreso';
import { Icono } from '../shared/icono';
import { TarjetaProducto } from '../shared/tarjeta-producto';
import { POLITICAS } from './politicas-texto';

@Component({
  selector: 'app-inicio',
  imports: [FormsModule, RouterLink, Icono, TarjetaProducto, FlorProgreso, PesosPipe],
  templateUrl: './inicio.html',
})
export class Inicio {
  private api = inject(ApiService);
  private avisos = inject(AvisosService);
  auth = inject(AuthService);
  negocio = NEGOCIO;
  etapas = ETAPAS;
  politicas = POLITICAS.slice(0, 5);

  productos = signal<any[]>([]);
  categorias = signal<string[]>([]);
  cargando = signal(true);
  error = signal('');
  categoria = signal('');
  busqueda = signal('');
  politicaAbierta = signal(0);
  etapaDemo = signal(3);

  visibles = computed(() => {
    const q = this.busqueda().trim().toLowerCase();
    return this.productos().filter((p) =>
      (!this.categoria() || p.categoria === this.categoria()) &&
      (!q || `${p.nombre_producto} ${p.color} ${p.descripcion}`.toLowerCase().includes(q)));
  });
  precioMinimo = computed(() => Math.min(...this.productos().map((p) => Number(p.precio)), Infinity));

  contacto = { nombre: '', correo: '', asunto: 'Personalización', mensaje: '' };
  enviando = signal(false);
  enviado = signal('');

  constructor() {
    this.cargar();
    const u = this.auth.usuario();
    if (u) { this.contacto.nombre = `${u.nombre} ${u.apellidos}`; this.contacto.correo = u.correo; }
  }

  async cargar() {
    this.cargando.set(true);
    this.error.set('');
    try {
      const r = await this.api.get('/catalogo');
      this.productos.set(r.productos);
      this.categorias.set(r.categorias);
    } catch (e: any) {
      this.error.set(e.message);
    } finally {
      this.cargando.set(false);
    }
  }

  async enviarContacto() {
    this.enviando.set(true);
    try {
      const r = await this.api.post('/soporte/contacto', this.contacto);
      this.enviado.set(r.mensaje);
      this.contacto.mensaje = '';
    } catch (e) {
      this.avisos.error(e);
    } finally {
      this.enviando.set(false);
    }
  }
}
