import { Component, computed, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ApiService } from '../core/api.service';
import { AuthService } from '../core/auth.service';
import { AvisosService } from '../core/avisos.service';
import { FechaPipe, PesosPipe } from '../core/pipes';
import { Estado } from '../shared/estado';
import { Grafica } from '../shared/grafica';
import { Icono } from '../shared/icono';
import { Modal } from '../shared/modal';
import { DetallePedido } from './detalle-pedido';
import { Encabezado } from './encabezado';
import { Kpi, dinero, graficaBarras } from './kpi';

/** Módulo 6: control de ventas. */
@Component({
  selector: 'app-ventas',
  imports: [FormsModule, Encabezado, Kpi, Grafica, Estado, Icono, Modal, DetallePedido, PesosPipe, FechaPipe],
  templateUrl: './ventas.html',
})
export class Ventas {
  private api = inject(ApiService);
  private avisos = inject(AvisosService);
  auth = inject(AuthService);
  private pesos = new PesosPipe();

  filtro = { desde: this.inicioMes(), hasta: '', metodo_pago: '' };
  ventas = signal<any[]>([]);
  resumen = signal<any>(null);
  listos = signal<any[]>([]);

  detalle = signal<any>(null);
  verDetalle = signal(false);
  entregar = signal<any>(null);
  metodoPago = 'Efectivo';
  ocupado = signal(false);

  puedeEntregar = computed(() => ['Administrador', 'Ventas'].includes(this.auth.usuario()?.tipo_usuario ?? ''));

  graficaDias = computed(() => {
    const d = this.resumen()?.por_dia ?? [];
    return graficaBarras(d.map((x: any) => new Date(x.fecha + 'T12:00').toLocaleDateString('es-MX', { day: 'numeric', month: 'short' })),
      d.map((x: any) => Number(x.total)), 'Ventas', { dinero: true, alto: 250 });
  });
  graficaProductos = computed(() => {
    const d = this.resumen()?.por_producto ?? [];
    return graficaBarras(d.map((x: any) => x.nombre_producto), d.map((x: any) => Number(x.total)), 'Importe', { dinero: true, horizontal: true, alto: 250 });
  });

  constructor() { this.cargar(); }

  async cargar() {
    try {
      const [r, p] = await Promise.all([this.api.get('/ventas', this.filtro), this.api.get('/pedidos', { estado: 'Terminado' })]);
      this.ventas.set(r.ventas);
      this.resumen.set(r.resumen);
      this.listos.set(p.pedidos);
    } catch (e) { this.avisos.error(e); }
  }

  fmt(v: any) { return this.pesos.transform(v); }
  metodo(m: string) { return this.resumen()?.por_metodo.find((x: any) => x.metodo_pago === m); }

  async verPedido(id: number) {
    try { this.detalle.set((await this.api.get(`/pedidos/${id}`)).pedido); this.verDetalle.set(true); } catch (e) { this.avisos.error(e); }
  }

  abrirEntrega(p: any) { this.metodoPago = 'Efectivo'; this.entregar.set(p); }

  async confirmarEntrega() {
    this.ocupado.set(true);
    try {
      const r = await this.api.post('/ventas', { id_pedido: this.entregar().id_pedido, metodo_pago: this.metodoPago });
      this.avisos.exito(r.mensaje);
      this.entregar.set(null);
      await this.cargar();
    } catch (e) { this.avisos.error(e); } finally { this.ocupado.set(false); }
  }

  exportar() {
    const filas = [['Fecha', 'Pedido', 'Cliente', 'Piezas', 'Método de pago', 'Total', 'Factura', 'Vendedor']];
    for (const v of this.ventas()) {
      filas.push([v.fecha_venta.slice(0, 16).replace('T', ' '), v.numero_pedido, v.cliente, v.piezas, v.metodo_pago, v.total_venta, v.folio_factura || '', v.vendedor || '']);
    }
    const csv = '﻿' + filas.map((f) => f.map((c: any) => `"${String(c).replace(/"/g, '""')}"`).join(',')).join('\n');
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8' }));
    a.download = `ventas-vera-atelier.csv`;
    a.click();
  }

  private inicioMes() {
    const d = new Date();
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-01`;
  }
}
