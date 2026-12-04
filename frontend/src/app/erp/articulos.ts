import { Component, computed, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ApiService } from '../core/api.service';
import { AvisosService } from '../core/avisos.service';
import { ImagenPipe, PesosPipe } from '../core/pipes';
import { Estado } from '../shared/estado';
import { Icono } from '../shared/icono';
import { Modal } from '../shared/modal';
import { Encabezado } from './encabezado';

/** Módulo 8: registro de artículos (productos del catálogo, foto y receta de materia prima). */
@Component({
  selector: 'app-articulos',
  imports: [FormsModule, Encabezado, Estado, Icono, Modal, ImagenPipe, PesosPipe],
  templateUrl: './articulos.html',
})
export class Articulos {
  private api = inject(ApiService);
  private avisos = inject(AvisosService);
  productos = signal<any[]>([]);
  categorias = signal<string[]>([]);
  materias = signal<any[]>([]);
  busqueda = signal('');
  filtrados = computed(() => {
    const q = this.busqueda().toLowerCase();
    return this.productos().filter((p) => `${p.SKU} ${p.nombre_producto} ${p.color} ${p.categoria}`.toLowerCase().includes(q));
  });

  modal = signal(false);
  form: any = {};
  costo = signal(0);
  subiendo = signal(false);
  ocupado = signal(false);

  constructor() {
    this.cargar();
    this.api.get('/materias').then((r) => this.materias.set(r.materias)).catch(() => {});
  }

  async cargar() {
    try { const r = await this.api.get('/articulos'); this.productos.set(r.productos); this.categorias.set(r.categorias); } catch (e) { this.avisos.error(e); }
  }

  nuevo() {
    this.form = { SKU: 'VA-', nombre_producto: '', categoria: 'Ramos', color: '', precio: null, descripcion: '', contenido: '', imagen: '',
      tiempo_elaboracion_horas: 24, destacado: false, stock_minimo_pt: 0, instrucciones: '', materiales: [{ id_material: '', cantidad: 1 }] };
    this.recalcular();
    this.modal.set(true);
  }

  async editar(p: any) {
    try {
      const r = await this.api.get(`/articulos/${p.id_producto}`);
      this.form = { ...r.producto, destacado: !!r.producto.destacado, materiales: r.producto.materiales.map((m: any) => ({ id_material: m.id_material, cantidad: +m.cantidad })) };
      if (!this.form.materiales.length) this.form.materiales.push({ id_material: '', cantidad: 1 });
      this.recalcular();
      this.modal.set(true);
    } catch (e) { this.avisos.error(e); }
  }

  recalcular() {
    this.costo.set((this.form.materiales ?? []).reduce((s: number, r: any) => {
      const m = this.materias().find((x) => x.id_material == r.id_material);
      return s + (m ? Number(m.precio_unitario) * (Number(r.cantidad) || 0) : 0);
    }, 0));
  }
  margen() { return this.form.precio ? Math.round(((this.form.precio - this.costo()) / this.form.precio) * 100) : 0; }
  unidad(id: any) { return this.materias().find((x) => x.id_material == id)?.unidad ?? ''; }

  async subir(ev: Event) {
    const archivo = (ev.target as HTMLInputElement).files?.[0];
    if (!archivo) return;
    this.subiendo.set(true);
    try { const r = await this.api.subirImagen(archivo); this.form.imagen = r.imagen; this.avisos.exito(r.mensaje); } catch (e) { this.avisos.error(e); } finally { this.subiendo.set(false); }
  }

  async guardar() {
    this.ocupado.set(true);
    try {
      const datos = { ...this.form, materiales: this.form.materiales.filter((m: any) => m.id_material) };
      const r = this.form.id_producto ? await this.api.put(`/articulos/${this.form.id_producto}`, datos) : await this.api.post('/articulos', datos);
      this.avisos.exito(r.mensaje);
      this.modal.set(false);
      await this.cargar();
    } catch (e) { this.avisos.error(e); } finally { this.ocupado.set(false); }
  }

  async alternar(p: any) {
    try { const r = await this.api.put(`/articulos/${p.id_producto}/estado`, { estado: !p.estado }); this.avisos.exito(r.mensaje); await this.cargar(); } catch (e) { this.avisos.error(e); }
  }
}
