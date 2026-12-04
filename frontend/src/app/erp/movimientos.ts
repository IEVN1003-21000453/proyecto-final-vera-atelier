import { Component, computed, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ApiService } from '../core/api.service';
import { AuthService } from '../core/auth.service';
import { AvisosService } from '../core/avisos.service';
import { FechaPipe } from '../core/pipes';
import { Estado } from '../shared/estado';
import { Icono } from '../shared/icono';
import { Encabezado } from './encabezado';

/** Módulo: control de entradas y salidas de materia prima (Kardex) — Almacenista. */
@Component({
  selector: 'app-movimientos',
  imports: [FormsModule, Encabezado, Estado, Icono, FechaPipe],
  templateUrl: './movimientos.html',
})
export class Movimientos {
  private api = inject(ApiService);
  private avisos = inject(AvisosService);
  auth = inject(AuthService);
  materias = signal<any[]>([]);
  movimientos = signal<any[]>([]);
  motivos = signal<Record<string, string[]>>({ Entrada: [], Salida: [] });
  filtro = { id_material: '', tipo: '', motivo: '', desde: '', hasta: '' };
  form = { id_material: '', tipo: 'Entrada', motivo: 'Ajuste', cantidad: null as number | null, observaciones: '' };
  ocupado = signal(false);
  puedeRegistrar = computed(() => ['Administrador', 'Almacenista'].includes(this.auth.usuario()?.tipo_usuario ?? ''));
  material = signal<any>(null);

  constructor() {
    this.cargar();
    this.api.get('/materias').then((r) => this.materias.set(r.materias)).catch(() => {});
  }

  async cargar() {
    try {
      const r = await this.api.get('/movimientos', this.filtro);
      this.movimientos.set(r.movimientos);
      this.motivos.set(r.motivos);
    } catch (e) { this.avisos.error(e); }
  }

  elegirMaterial(id: string) { this.material.set(this.materias().find((m) => m.id_material == id) ?? null); }
  cambiarTipo(t: string) { this.form.tipo = t; this.form.motivo = this.motivos()[t]?.[0] ?? 'Ajuste'; }

  async registrar() {
    this.ocupado.set(true);
    try {
      const r = await this.api.post('/movimientos', this.form);
      this.avisos.exito(r.mensaje);
      this.form = { ...this.form, cantidad: null, observaciones: '' };
      const m = await this.api.get('/materias');
      this.materias.set(m.materias);
      this.elegirMaterial(this.form.id_material);
      await this.cargar();
    } catch (e) { this.avisos.error(e); } finally { this.ocupado.set(false); }
  }
}
