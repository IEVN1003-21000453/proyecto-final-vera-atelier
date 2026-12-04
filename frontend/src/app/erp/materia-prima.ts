import { Component, computed, inject, input, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { ApiService } from '../core/api.service';
import { AuthService } from '../core/auth.service';
import { AvisosService } from '../core/avisos.service';
import { PesosPipe } from '../core/pipes';
import { Icono } from '../shared/icono';
import { Modal } from '../shared/modal';
import { Encabezado } from './encabezado';
import { Kpi } from './kpi';

/** Módulo 7: inventario único de materia prima (Admin y Almacenista editan; Producción consulta). */
@Component({
  selector: 'app-materia-prima',
  imports: [FormsModule, RouterLink, Encabezado, Kpi, Icono, Modal, PesosPipe],
  templateUrl: './materia-prima.html',
})
export class MateriaPrima {
  alerta = input<string>();
  private api = inject(ApiService);
  private avisos = inject(AvisosService);
  auth = inject(AuthService);
  private pesos = new PesosPipe();

  materias = signal<any[]>([]);
  categorias = signal<string[]>([]);
  proveedores = signal<any[]>([]);
  resumen = signal<any>(null);
  filtro = { q: '', categoria: '', alerta: '', estado: '1' };
  puedeEditar = computed(() => ['Administrador', 'Almacenista'].includes(this.auth.usuario()?.tipo_usuario ?? ''));

  modal = signal(false);
  form: any = {};
  ocupado = signal(false);

  constructor() {
    queueMicrotask(() => { if (this.alerta()) this.filtro.alerta = '1'; this.cargar(); });
    this.api.get('/proveedores').then((r) => this.proveedores.set(r.proveedores)).catch(() => {});
  }

  async cargar() {
    try {
      const r = await this.api.get('/materias', { ...this.filtro, estado: this.filtro.estado === '1' ? '' : 'todos' });
      this.materias.set(r.materias);
      this.categorias.set(r.categorias);
      this.resumen.set(r.resumen);
    } catch (e) { this.avisos.error(e); }
  }

  fmt(v: any) { return this.pesos.transform(v); }
  porcentaje(m: any) {
    const tope = Math.max(Number(m.stock_minimo) * 3, Number(m.existencias), 1);
    return Math.min(100, (Number(m.existencias) / tope) * 100);
  }
  marcaMinimo(m: any) {
    const tope = Math.max(Number(m.stock_minimo) * 3, Number(m.existencias), 1);
    return (Number(m.stock_minimo) / tope) * 100;
  }

  nuevo() {
    this.form = { nombre_material: '', categoria: this.categorias()[0] ?? '', unidad: 'pza', precio_unitario: 0, stock_minimo: 0, existencias: 0, id_proveedor: '' };
    this.modal.set(true);
  }
  editar(m: any) { this.form = { ...m, id_proveedor: m.id_proveedor ?? '' }; this.modal.set(true); }

  async guardar() {
    this.ocupado.set(true);
    try {
      const r = this.form.id_material ? await this.api.put(`/materias/${this.form.id_material}`, this.form) : await this.api.post('/materias', this.form);
      this.avisos.exito(r.mensaje);
      this.modal.set(false);
      await this.cargar();
    } catch (e) { this.avisos.error(e); } finally { this.ocupado.set(false); }
  }

  async alternar(m: any) {
    try { const r = await this.api.put(`/materias/${m.id_material}/estado`, { estado: !m.estado }); this.avisos.exito(r.mensaje); await this.cargar(); } catch (e) { this.avisos.error(e); }
  }
}
