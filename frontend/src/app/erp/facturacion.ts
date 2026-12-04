import { Component, inject, input, signal } from '@angular/core';
import { KeyValuePipe, LowerCasePipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ApiService } from '../core/api.service';
import { AvisosService } from '../core/avisos.service';
import { FechaPipe, PesosPipe } from '../core/pipes';
import { Estado } from '../shared/estado';
import { Icono } from '../shared/icono';
import { Modal } from '../shared/modal';
import { Encabezado } from './encabezado';

/** Módulo 12: facturación de ventas (Ventas y Atención al cliente). */
@Component({
  selector: 'app-facturacion',
  imports: [FormsModule, KeyValuePipe, LowerCasePipe, Encabezado, Estado, Icono, Modal, PesosPipe, FechaPipe],
  templateUrl: './facturacion.html',
})
export class Facturacion {
  venta = input<string>();      // ?venta=ID abre directamente el formulario
  private api = inject(ApiService);
  private avisos = inject(AvisosService);

  vista = signal<'pendientes' | 'emitidas'>('pendientes');
  pendientes = signal<any[]>([]);
  facturas = signal<any[]>([]);
  usos = signal<Record<string, string>>({});
  q = '';

  emitir = signal<any>(null);
  datos: any = {};
  ver = signal<any>(null);
  cancelar = signal<any>(null);
  ocupado = signal(false);

  constructor() { this.cargar(); }

  async cargar() {
    try {
      const [p, f] = await Promise.all([this.api.get('/ventas', { sin_factura: 1 }), this.api.get('/facturas', { q: this.q })]);
      this.pendientes.set(p.ventas.filter((v: any) => v.estado_pago !== 'Cancelada'));
      this.facturas.set(f.facturas);
      this.usos.set(f.usos_cfdi);
      const id = Number(this.venta());
      if (id) {
        const v = this.pendientes().find((x) => x.id_venta === id);
        if (v) this.abrirEmision(v);
      }
    } catch (e) { this.avisos.error(e); }
  }

  abrirEmision(v: any) {
    this.datos = { id_venta: v.id_venta, rfc: '', razon_social: v.cliente, codigo_postal: '', uso_cfdi: 'G03', correo_envio: '' };
    this.emitir.set(v);
  }

  async confirmarEmision() {
    this.ocupado.set(true);
    try {
      const r = await this.api.post('/facturas', this.datos);
      this.avisos.exito(r.mensaje);
      this.emitir.set(null);
      this.ver.set(r.factura);
      await this.cargar();
    } catch (e) { this.avisos.error(e); } finally { this.ocupado.set(false); }
  }

  async abrir(f: any) {
    try { this.ver.set((await this.api.get(`/facturas/${f.id_factura}`)).factura); } catch (e) { this.avisos.error(e); }
  }

  async confirmarCancelacion() {
    this.ocupado.set(true);
    try {
      const r = await this.api.post(`/facturas/${this.cancelar().id_factura}/cancelar`);
      this.avisos.exito(r.mensaje);
      this.cancelar.set(null);
      this.ver.set(null);
      await this.cargar();
    } catch (e) { this.avisos.error(e); } finally { this.ocupado.set(false); }
  }

  imprimir() { window.print(); }
}
