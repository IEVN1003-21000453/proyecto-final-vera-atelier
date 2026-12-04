import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ApiService } from '../core/api.service';
import { AuthService } from '../core/auth.service';
import { AvisosService } from '../core/avisos.service';
import { FechaPipe } from '../core/pipes';
import { Estado } from '../shared/estado';
import { Icono } from '../shared/icono';
import { Modal } from '../shared/modal';
import { DetallePedido } from './detalle-pedido';
import { Encabezado } from './encabezado';

/** Módulo 13: soporte (Atención al cliente). Mensajes del sitio y del portal del cliente. */
@Component({
  selector: 'app-soporte',
  imports: [FormsModule, Encabezado, Estado, Icono, Modal, DetallePedido, FechaPipe],
  templateUrl: './soporte.html',
})
export class Soporte {
  private api = inject(ApiService);
  private avisos = inject(AvisosService);
  auth = inject(AuthService);
  estado = signal('');
  tickets = signal<any[]>([]);
  conteo = signal<Record<string, number>>({});
  actual = signal<any>(null);
  respuesta = '';
  ocupado = signal(false);
  pedido = signal<any>(null);
  verPedido = signal(false);

  constructor() { this.cargar(); }

  async cargar() {
    try {
      const r = await this.api.get('/soporte', { estado: this.estado() });
      this.tickets.set(r.tickets);
      this.conteo.set(r.conteo);
      const a = this.actual();
      if (a) this.seleccionar(r.tickets.find((t: any) => t.id_ticket === a.id_ticket) ?? null);
    } catch (e) { this.avisos.error(e); }
  }

  filtrar(e: string) { this.estado.set(e); this.actual.set(null); this.cargar(); }

  seleccionar(t: any) { this.actual.set(t); this.respuesta = t?.respuesta ?? ''; }

  async guardar(estado: string) {
    this.ocupado.set(true);
    try {
      const r = await this.api.put(`/soporte/${this.actual().id_ticket}`, { estado, respuesta: this.respuesta || null });
      this.avisos.exito(estado === 'Resuelto' ? 'Respuesta enviada y mensaje resuelto' : r.mensaje);
      await this.cargar();
    } catch (e) { this.avisos.error(e); } finally { this.ocupado.set(false); }
  }

  async abrirPedido(id: number) {
    try { this.pedido.set((await this.api.get(`/pedidos/${id}`)).pedido); this.verPedido.set(true); } catch (e) { this.avisos.error(e); }
  }
}
