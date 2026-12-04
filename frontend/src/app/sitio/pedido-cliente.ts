import { LowerCasePipe } from '@angular/common';
import { Component, computed, effect, inject, input, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { ApiService } from '../core/api.service';
import { AvisosService } from '../core/avisos.service';
import { FechaPipe, ImagenPipe, PesosPipe } from '../core/pipes';
import { Estado } from '../shared/estado';
import { ETAPAS, FlorProgreso, etapasListas } from '../shared/flor-progreso';
import { Icono } from '../shared/icono';
import { Modal } from '../shared/modal';

/** Seguimiento de un pedido: cada arreglo muestra su flor de avance por etapas. */
@Component({
  selector: 'app-pedido-cliente',
  imports: [RouterLink, LowerCasePipe, Estado, FlorProgreso, Icono, Modal, ImagenPipe, PesosPipe, FechaPipe],
  templateUrl: './pedido-cliente.html',
})
export class PedidoCliente {
  id = input.required<string>();
  nuevo = input<string>();
  private api = inject(ApiService);
  private avisos = inject(AvisosService);
  etapas = ETAPAS;
  etapasListas = etapasListas;
  pedido = signal<any>(null);
  error = signal('');
  confirmarCancelar = signal(false);
  cancelando = signal(false);

  pasos = computed(() => {
    const p = this.pedido();
    if (!p) return [];
    const orden = ['Pendiente', 'En producción', 'Terminado', 'Entregado'];
    const i = orden.indexOf(p.estado_pedido);
    return [
      { titulo: 'Pedido recibido', texto: 'Lo revisamos y apartamos el material.', hecho: i >= 0 },
      { titulo: 'En el taller', texto: 'Tus arreglos pasan por corte, moldeado, ensamblado, montaje y empacado.', hecho: i >= 1 },
      { titulo: 'Listo', texto: p.metodo_entrega === 'Envío local' ? 'Sale a entrega en la fecha acordada.' : 'Te esperamos en el taller.', hecho: i >= 2 },
      { titulo: 'Entregado', texto: 'Esperamos que le encante.', hecho: i >= 3 },
    ];
  });

  constructor() {
    effect(() => this.cargar(Number(this.id())));
  }

  async cargar(id: number) {
    try { this.pedido.set((await this.api.get(`/cliente/pedidos/${id}`)).pedido); } catch (e: any) { this.error.set(e.message); }
  }

  async cancelar() {
    this.cancelando.set(true);
    try {
      const r = await this.api.post(`/cliente/pedidos/${this.pedido().id_pedido}/cancelar`);
      this.avisos.exito(r.mensaje);
      this.confirmarCancelar.set(false);
      await this.cargar(this.pedido().id_pedido);
    } catch (e) { this.avisos.error(e); } finally { this.cancelando.set(false); }
  }
}
