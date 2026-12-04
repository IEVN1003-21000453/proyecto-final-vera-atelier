import { Component, computed, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ApiService } from '../core/api.service';
import { AuthService } from '../core/auth.service';
import { AvisosService } from '../core/avisos.service';
import { FechaPipe, ImagenPipe, PesosPipe } from '../core/pipes';
import { Estado } from '../shared/estado';
import { Modal } from '../shared/modal';
import { Encabezado } from './encabezado';
import { Kpi } from './kpi';

/** Módulo 10: inventario único de producto terminado (Producción y Ventas). */
@Component({
  selector: 'app-producto-terminado',
  imports: [FormsModule, Encabezado, Kpi, Estado, Modal, ImagenPipe, FechaPipe],
  templateUrl: './producto-terminado.html',
})
export class ProductoTerminado {
  private api = inject(ApiService);
  private avisos = inject(AvisosService);
  auth = inject(AuthService);
  private pesos = new PesosPipe();
  vista = signal<'existencias' | 'movimientos'>('existencias');
  productos = signal<any[]>([]);
  resumen = signal<any>(null);
  movimientos = signal<any[]>([]);
  ajuste = signal<any>(null);
  datos: any = {};
  ocupado = signal(false);

  constructor() { this.cargar(); }

  fmt(v: any) { return this.pesos.transform(v); }

  async cargar() {
    try {
      const [r, m] = await Promise.all([this.api.get('/inventario-pt'), this.api.get('/inventario-pt/movimientos')]);
      this.productos.set(r.productos.filter((p: any) => p.estado || p.existencias > 0));
      this.resumen.set(r.resumen);
      this.movimientos.set(m.movimientos);
    } catch (e) { this.avisos.error(e); }
  }

  async guardarMinimo(p: any, valor: string) {
    if (Number(valor) === Number(p.stock_minimo)) return;
    try { const r = await this.api.put(`/inventario-pt/${p.id_producto}/minimo`, { stock_minimo: Number(valor) }); this.avisos.exito(r.mensaje); await this.cargar(); } catch (e) { this.avisos.error(e); }
  }

  abrirAjuste(p: any) { this.datos = { id_producto: p.id_producto, tipo: 'Entrada', motivo: 'Ajuste', cantidad: 1 }; this.ajuste.set(p); }

  async guardarAjuste() {
    this.ocupado.set(true);
    try { const r = await this.api.post('/inventario-pt/ajuste', this.datos); this.avisos.exito(r.mensaje); this.ajuste.set(null); await this.cargar(); } catch (e) { this.avisos.error(e); } finally { this.ocupado.set(false); }
  }
}
