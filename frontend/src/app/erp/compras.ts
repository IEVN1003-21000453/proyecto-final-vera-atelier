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
import { Encabezado } from './encabezado';
import { Kpi, graficaBarras } from './kpi';

/** Módulo: control de compras. Resumen (Administrador), registro de órdenes y proveedores (Almacenista). */
@Component({
  selector: 'app-compras',
  imports: [FormsModule, Encabezado, Kpi, Grafica, Estado, Icono, Modal, PesosPipe, FechaPipe],
  templateUrl: './compras.html',
})
export class Compras {
  private api = inject(ApiService);
  private avisos = inject(AvisosService);
  auth = inject(AuthService);
  private pesos = new PesosPipe();

  puedeRegistrar = computed(() => ['Administrador', 'Almacenista'].includes(this.auth.usuario()?.tipo_usuario ?? ''));
  vista = signal<'resumen' | 'ordenes' | 'proveedores'>(this.auth.usuario()?.tipo_usuario === 'Administrador' ? 'resumen' : 'ordenes');

  ordenes = signal<any[]>([]);
  resumen = signal<any>(null);
  proveedores = signal<any[]>([]);
  materias = signal<any[]>([]);
  filtro = { estado: '', id_proveedor: '', desde: '', hasta: '' };

  detalle = signal<any>(null);
  nueva = signal(false);
  orden: any = { id_proveedor: '', fecha_entrega_estimada: '', observaciones: '', detalles: [] };
  totalOrden = signal(0);
  proveedorModal = signal(false);
  prov: any = {};
  ocupado = signal(false);

  graficaProveedor = computed(() => {
    const d = this.resumen()?.por_proveedor ?? [];
    return graficaBarras(d.map((x: any) => x.proveedor), d.map((x: any) => Number(x.total)), 'Comprado', { dinero: true, horizontal: true, alto: 240 });
  });
  graficaMes = computed(() => {
    const d = this.resumen()?.por_mes ?? [];
    const meses = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'];
    return graficaBarras(d.map((x: any) => `${meses[+x.mes.slice(5) - 1]} ${x.mes.slice(2, 4)}`), d.map((x: any) => Number(x.total)), 'Comprado', { dinero: true, alto: 240 });
  });

  constructor() {
    this.cargar();
    this.cargarProveedores();
    this.api.get('/materias').then((r) => this.materias.set(r.materias)).catch(() => {});
  }

  fmt(v: any) { return this.pesos.transform(v); }

  async cargar() {
    try { const r = await this.api.get('/compras', this.filtro); this.ordenes.set(r.ordenes); this.resumen.set(r.resumen); } catch (e) { this.avisos.error(e); }
  }
  async cargarProveedores() {
    try { this.proveedores.set((await this.api.get('/proveedores', { estado: 'todos' })).proveedores); } catch (e) { this.avisos.error(e); }
  }

  async abrir(o: any) {
    try { this.detalle.set((await this.api.get(`/compras/${o.id_orden}`)).orden); } catch (e) { this.avisos.error(e); }
  }

  // ---- nueva orden
  abrirNueva(idMaterial?: number) {
    this.orden = { id_proveedor: '', fecha_entrega_estimada: '', observaciones: '', detalles: [] };
    this.agregarRenglon(idMaterial);
    this.nueva.set(true);
  }
  agregarRenglon(idMaterial?: number) {
    const m = this.materias().find((x) => x.id_material === idMaterial);
    this.orden.detalles.push({ id_material: m?.id_material ?? '', cantidad: m ? Math.max(Number(m.stock_minimo) * 2 - Number(m.existencias), 1) : 1, precio_unitario: m ? Number(m.precio_unitario) : 0 });
    if (m?.id_proveedor) this.orden.id_proveedor = m.id_proveedor;
    this.recalcular();
  }
  quitarRenglon(i: number) { this.orden.detalles.splice(i, 1); this.recalcular(); }
  elegirMaterial(r: any) {
    const m = this.materias().find((x) => x.id_material == r.id_material);
    if (m) { r.precio_unitario = Number(m.precio_unitario); if (!this.orden.id_proveedor && m.id_proveedor) this.orden.id_proveedor = m.id_proveedor; }
    this.recalcular();
  }
  recalcular() { this.totalOrden.set(this.orden.detalles.reduce((s: number, r: any) => s + (Number(r.cantidad) || 0) * (Number(r.precio_unitario) || 0), 0)); }
  unidad(id: any) { return this.materias().find((x) => x.id_material == id)?.unidad ?? ''; }
  alerta = computed(() => this.materias().filter((m) => m.en_alerta));

  async guardarOrden() {
    await this.ejecutar(() => this.api.post('/compras', this.orden), () => this.nueva.set(false));
  }
  async recibir(o: any) { await this.ejecutar(() => this.api.post(`/compras/${o.id_orden}/recibir`), () => this.detalle.set(null)); }
  async cancelar(o: any) { await this.ejecutar(() => this.api.post(`/compras/${o.id_orden}/cancelar`), () => this.detalle.set(null)); }

  // ---- proveedores
  editarProveedor(p?: any) {
    this.prov = p ? { ...p } : { nombre_empresa: '', contacto: '', telefono: '', correo: '', direccion: '', categoria_insumos: '', condiciones_pago: 'Contado', notas: '' };
    this.proveedorModal.set(true);
  }
  async guardarProveedor() {
    await this.ejecutar(() => this.prov.id_proveedor ? this.api.put(`/proveedores/${this.prov.id_proveedor}`, this.prov) : this.api.post('/proveedores', this.prov),
      () => this.proveedorModal.set(false));
  }
  async alternarProveedor(p: any) { await this.ejecutar(() => this.api.put(`/proveedores/${p.id_proveedor}/estado`, { estado: !p.estado })); }

  private async ejecutar(fn: () => Promise<any>, despues?: () => void) {
    this.ocupado.set(true);
    try {
      const r = await fn();
      this.avisos.exito(r.mensaje);
      despues?.();
      await Promise.all([this.cargar(), this.cargarProveedores()]);
      this.materias.set((await this.api.get('/materias')).materias);
    } catch (e) { this.avisos.error(e); } finally { this.ocupado.set(false); }
  }
}
