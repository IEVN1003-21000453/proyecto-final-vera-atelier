import { Component, computed, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ApiService } from '../core/api.service';
import { AuthService } from '../core/auth.service';
import { AvisosService } from '../core/avisos.service';
import { FechaPipe, ImagenPipe } from '../core/pipes';
import { Estado } from '../shared/estado';
import { ETAPAS, FlorProgreso, etapasListas } from '../shared/flor-progreso';
import { Icono } from '../shared/icono';
import { Modal } from '../shared/modal';
import { Encabezado } from './encabezado';

/** Módulo 9: estatus de pedidos y producción + traspaso de materia prima (perfil Producción). */
@Component({
  selector: 'app-produccion',
  imports: [FormsModule, Encabezado, Estado, FlorProgreso, Icono, Modal, ImagenPipe, FechaPipe],
  templateUrl: './produccion.html',
})
export class Produccion {
  private api = inject(ApiService);
  private avisos = inject(AvisosService);
  auth = inject(AuthService);
  etapas = ETAPAS;
  listas = etapasListas;

  vista = signal<'activas' | 'Terminado'>('activas');
  ordenes = signal<any[]>([]);
  tablero = signal<any>(null);
  columnas = computed(() => {
    const o = this.ordenes();
    return [
      { titulo: 'Por surtir', nota: 'Esperan su materia prima', items: o.filter((x) => x.estado === 'Pendiente') },
      ...ETAPAS.map((e) => ({ titulo: e, nota: '', items: o.filter((x) => x.estado === 'En proceso' && x.departamento_actual === e) })),
    ];
  });
  puedeOperar = computed(() => ['Administrador', 'Produccion'].includes(this.auth.usuario()?.tipo_usuario ?? ''));

  detalle = signal<any>(null);
  ocupado = signal(false);
  hoy = new Date().toISOString().slice(0, 10);

  constructor() { this.cargar(); }

  async cargar() {
    try {
      const r = await this.api.get('/produccion', { estado: this.vista() });
      this.ordenes.set(r.ordenes);
      this.tablero.set(r.tablero);
    } catch (e) { this.avisos.error(e); }
  }

  cambiarVista(v: 'activas' | 'Terminado') { this.vista.set(v); this.cargar(); }

  async abrir(o: any) {
    try { this.detalle.set((await this.api.get(`/produccion/${o.id_produccion}`)).orden); } catch (e) { this.avisos.error(e); }
  }

  siguiente(o: any) {
    const i = ETAPAS.indexOf(o.departamento_actual);
    return i === ETAPAS.length - 1 ? 'Terminar' : `Pasar a ${ETAPAS[i + 1]}`;
  }

  urgencia(o: any) {
    if (!o.fecha_entrega) return '';
    if (o.fecha_entrega < this.hoy) return 'Atrasado';
    if (o.fecha_entrega === this.hoy) return 'Se entrega hoy';
    return '';
  }

  async accion(o: any, tipo: 'surtir' | 'avanzar' | 'desde-inventario') {
    this.ocupado.set(true);
    try {
      const r = await this.api.post(`/produccion/${o.id_produccion}/${tipo}`);
      this.avisos.exito(r.mensaje);
      await this.cargar();
      if (this.detalle()) {
        const sigue = this.ordenes().find((x) => x.id_produccion === o.id_produccion);
        if (sigue) await this.abrir(sigue); else this.detalle.set(null);
      }
    } catch (e) { this.avisos.error(e); } finally { this.ocupado.set(false); }
  }

  async guardarNotas(o: any, texto: string) {
    try { await this.api.put(`/produccion/${o.id_produccion}/observaciones`, { observaciones: texto }); this.avisos.exito('Notas guardadas'); } catch (e) { this.avisos.error(e); }
  }
}
