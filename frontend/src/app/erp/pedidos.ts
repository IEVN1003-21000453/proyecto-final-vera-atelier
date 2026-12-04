import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { ApiService } from '../core/api.service';
import { AuthService } from '../core/auth.service';
import { AvisosService } from '../core/avisos.service';
import { FechaPipe, PesosPipe } from '../core/pipes';
import { Estado } from '../shared/estado';
import { Icono } from '../shared/icono';
import { Modal } from '../shared/modal';
import { DetallePedido } from './detalle-pedido';
import { Encabezado } from './encabezado';

/** Módulo 12: control de pedidos (Ventas y Atención al cliente). */
@Component({
  selector: 'app-pedidos',
  imports: [FormsModule, RouterLink, Encabezado, Estado, Icono, Modal, DetallePedido, PesosPipe, FechaPipe],
  templateUrl: './pedidos.html',
})
export class Pedidos {
  private api = inject(ApiService);
  private avisos = inject(AvisosService);
  auth = inject(AuthService);
  estados = ['', 'Pendiente', 'En producción', 'Terminado', 'Entregado', 'Cancelado'];
  filtro = { estado: '', q: '', desde: '', hasta: '' };
  pedidos = signal<any[]>([]);
  conteo = signal<Record<string, number>>({});
  cargando = signal(true);

  detalle = signal<any>(null);
  verDetalle = signal(false);
  modo = signal<'ver' | 'editar' | 'cancelar' | 'entregar'>('ver');
  edicion: any = {};
  motivo = '';
  metodoPago = 'Efectivo';
  ocupado = signal(false);

  constructor() { this.cargar(); }

  get puedeEntregar() { return ['Administrador', 'Ventas'].includes(this.auth.usuario()?.tipo_usuario ?? ''); }

  async cargar() {
    this.cargando.set(true);
    try {
      const r = await this.api.get('/pedidos', this.filtro);
      this.pedidos.set(r.pedidos);
      this.conteo.set(r.conteo);
    } catch (e) { this.avisos.error(e); } finally { this.cargando.set(false); }
  }

  porEstado(e: string) { this.filtro.estado = e; this.cargar(); }

  total() { return Object.values(this.conteo()).reduce((a, b) => a + b, 0); }

  async abrir(id: number, modo: 'ver' | 'editar' | 'cancelar' | 'entregar' = 'ver') {
    try {
      const r = await this.api.get(`/pedidos/${id}`);
      this.detalle.set(r.pedido);
      this.edicion = { fecha_entrega: r.pedido.fecha_entrega, direccion_entrega: r.pedido.direccion_entrega, observaciones: r.pedido.observaciones };
      this.motivo = '';
      this.metodoPago = 'Efectivo';
      this.modo.set(modo);
      this.verDetalle.set(true);
    } catch (e) { this.avisos.error(e); }
  }

  async ejecutar(fn: () => Promise<any>) {
    this.ocupado.set(true);
    try {
      const r = await fn();
      this.avisos.exito(r.mensaje);
      this.verDetalle.set(false);
      await this.cargar();
    } catch (e) { this.avisos.error(e); } finally { this.ocupado.set(false); }
  }

  guardarEdicion() { this.ejecutar(() => this.api.put(`/pedidos/${this.detalle().id_pedido}`, this.edicion)); }
  cancelar() { this.ejecutar(() => this.api.post(`/pedidos/${this.detalle().id_pedido}/cancelar`, { motivo: this.motivo })); }
  entregar() { this.ejecutar(() => this.api.post('/ventas', { id_pedido: this.detalle().id_pedido, metodo_pago: this.metodoPago })); }
}
