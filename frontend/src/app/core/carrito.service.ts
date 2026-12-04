import { Injectable, computed, effect, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import { ApiService } from './api.service';
import { AuthService } from './auth.service';
import { AvisosService } from './avisos.service';

export interface ArticuloCarrito {
  id_carrito: number; id_producto: number; cantidad: number; dedicatoria: string | null;
  nombre_producto: string; color: string; precio: number; imagen: string; SKU: string; estado: number; subtotal: number;
}

/** Carrito del cliente. Vive en la base de datos; aquí solo se guarda la copia que se muestra. */
@Injectable({ providedIn: 'root' })
export class CarritoService {
  private api = inject(ApiService);
  private auth = inject(AuthService);
  private avisos = inject(AvisosService);
  private router = inject(Router);

  readonly articulos = signal<ArticuloCarrito[]>([]);
  readonly subtotal = signal(0);
  readonly piezas = computed(() => this.articulos().reduce((s, a) => s + a.cantidad, 0));
  readonly ocupado = signal(false);

  constructor() {
    effect(() => {
      if (this.auth.esCliente()) this.cargar();
      else { this.articulos.set([]); this.subtotal.set(0); }
    });
  }

  async cargar() {
    try { this.aplicar(await this.api.get('/cliente/carrito')); } catch { /* sin sesión */ }
  }

  async agregar(id_producto: number, cantidad = 1, dedicatoria = '') {
    if (!this.auth.esCliente()) {
      this.avisos.info('Inicia sesión o crea tu cuenta para armar tu pedido');
      this.router.navigate(['/login'], { queryParams: { volver: this.router.url } });
      return false;
    }
    this.ocupado.set(true);
    try {
      const r = await this.api.post('/cliente/carrito', { id_producto, cantidad, dedicatoria: dedicatoria || null });
      this.aplicar(r);
      this.avisos.exito(r.mensaje);
      return true;
    } catch (e) {
      this.avisos.error(e);
      return false;
    } finally {
      this.ocupado.set(false);
    }
  }

  async cambiar(id: number, cambios: { cantidad?: number; dedicatoria?: string }) {
    try { this.aplicar(await this.api.put(`/cliente/carrito/${id}`, cambios)); } catch (e) { this.avisos.error(e); }
  }

  async quitar(id: number) {
    try { this.aplicar(await this.api.delete(`/cliente/carrito/${id}`)); } catch (e) { this.avisos.error(e); }
  }

  aplicar(r: any) {
    if (r?.articulos) { this.articulos.set(r.articulos); this.subtotal.set(r.subtotal); }
  }
}
