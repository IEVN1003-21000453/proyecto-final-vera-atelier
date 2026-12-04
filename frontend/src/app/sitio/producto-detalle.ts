import { Component, effect, inject, input, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Title } from '@angular/platform-browser';
import { RouterLink } from '@angular/router';
import { ApiService } from '../core/api.service';
import { CarritoService } from '../core/carrito.service';
import { ImagenPipe, PesosPipe } from '../core/pipes';
import { Icono } from '../shared/icono';
import { TarjetaProducto } from '../shared/tarjeta-producto';

@Component({
  selector: 'app-producto-detalle',
  imports: [FormsModule, RouterLink, ImagenPipe, PesosPipe, Icono, TarjetaProducto],
  templateUrl: './producto-detalle.html',
})
export class ProductoDetalle {
  id = input.required<string>();     // viene de la ruta /producto/:id
  private api = inject(ApiService);
  private titulo = inject(Title);
  carrito = inject(CarritoService);

  producto = signal<any>(null);
  relacionados = signal<any[]>([]);
  error = signal('');
  cantidad = signal(1);
  dedicatoria = '';

  constructor() {
    effect(() => this.cargar(Number(this.id())));
  }

  async cargar(id: number) {
    this.error.set('');
    this.producto.set(null);
    this.cantidad.set(1);
    try {
      const r = await this.api.get(`/catalogo/${id}`);
      this.producto.set(r.producto);
      this.relacionados.set(r.relacionados);
      this.titulo.setTitle(`${r.producto.nombre_producto} · Vera Atelier`);
    } catch (e: any) {
      this.error.set(e.message);
    }
  }

  cambiarCantidad(d: number) {
    this.cantidad.update((c) => Math.min(20, Math.max(1, c + d)));
  }

  async agregar() {
    if (await this.carrito.agregar(this.producto().id_producto, this.cantidad(), this.dedicatoria)) {
      this.dedicatoria = '';
      this.cantidad.set(1);
    }
  }

  contenido(): string[] {
    return (this.producto()?.contenido || '').split(/,|·/).map((s: string) => s.trim()).filter(Boolean);
  }
}
