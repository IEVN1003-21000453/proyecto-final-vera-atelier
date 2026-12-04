import { Component, computed, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { ApiService } from '../core/api.service';
import { AvisosService } from '../core/avisos.service';
import { CarritoService } from '../core/carrito.service';
import { NEGOCIO } from '../core/negocio';
import { ImagenPipe, PesosPipe } from '../core/pipes';
import { Icono } from '../shared/icono';

/** Carrito de compras + confirmación del pedido (checkout). */
@Component({
  selector: 'app-carrito',
  imports: [FormsModule, RouterLink, ImagenPipe, PesosPipe, Icono],
  templateUrl: './carrito.html',
})
export class Carrito {
  private api = inject(ApiService);
  private avisos = inject(AvisosService);
  private router = inject(Router);
  carrito = inject(CarritoService);

  metodo = signal<'Recoger en taller' | 'Envío local'>('Recoger en taller');
  envio = computed(() => (this.metodo() === 'Envío local' ? NEGOCIO.costoEnvio : 0));
  total = computed(() => this.carrito.subtotal() + this.envio());
  minimaFecha = this.fechaISO(1);
  entrega = { fecha_entrega: this.fechaISO(2), direccion_entrega: '', observaciones: '' };
  confirmando = signal(false);
  negocio = NEGOCIO;

  constructor() {
    this.carrito.cargar();
    this.api.get('/cliente/perfil').then((r) => {
      const c = r.cliente;
      if (c.direccion) this.entrega.direccion_entrega = [c.direccion, c.codigo_postal && `C.P. ${c.codigo_postal}`, c.ciudad].filter(Boolean).join(', ');
    }).catch(() => {});
  }

  cambiarCantidad(a: any, d: number) {
    const nueva = a.cantidad + d;
    if (nueva >= 1 && nueva <= 20) this.carrito.cambiar(a.id_carrito, { cantidad: nueva });
  }

  guardarDedicatoria(a: any, texto: string) {
    if ((a.dedicatoria || '') !== texto) this.carrito.cambiar(a.id_carrito, { dedicatoria: texto });
  }

  async confirmar() {
    this.confirmando.set(true);
    try {
      const r = await this.api.post('/cliente/checkout', { metodo_entrega: this.metodo(), ...this.entrega });
      this.avisos.exito(r.mensaje);
      await this.carrito.cargar();
      this.router.navigate(['/mi-cuenta/pedidos', r.pedido.id_pedido], { queryParams: { nuevo: 1 } });
    } catch (e) {
      this.avisos.error(e);
    } finally {
      this.confirmando.set(false);
    }
  }

  private fechaISO(dias: number) {
    const d = new Date();
    d.setDate(d.getDate() + dias);
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  }
}
