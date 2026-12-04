import { Component, computed, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ApiService } from '../core/api.service';
import { AuthService } from '../core/auth.service';
import { AvisosService } from '../core/avisos.service';
import { FechaPipe } from '../core/pipes';
import { Estado } from '../shared/estado';
import { Icono } from '../shared/icono';
import { Modal } from '../shared/modal';
import { Encabezado } from './encabezado';

const NOMBRE_PERFIL: Record<string, string> = {
  Administrador: 'Administrador', Almacenista: 'Almacenista', Produccion: 'Producción', Ventas: 'Ventas', Atencion: 'Atención al cliente', Cliente: 'Cliente',
};

/** Módulo 5: administración de usuarios y permisos por perfil. */
@Component({
  selector: 'app-usuarios',
  imports: [FormsModule, Encabezado, Estado, Icono, Modal, FechaPipe],
  templateUrl: './usuarios.html',
})
export class Usuarios {
  private api = inject(ApiService);
  private avisos = inject(AvisosService);
  auth = inject(AuthService);
  nombrePerfil = NOMBRE_PERFIL;

  vista = signal<'internos' | 'clientes' | 'permisos'>('internos');
  usuarios = signal<any[]>([]);
  conteo = signal<Record<string, number>>({});
  busqueda = signal('');
  filtrados = computed(() => {
    const q = this.busqueda().toLowerCase();
    return this.usuarios().filter((u) => `${u.nombre} ${u.apellidos} ${u.correo}`.toLowerCase().includes(q));
  });

  modal = signal(false);
  form: any = {};
  guardando = signal(false);

  matriz = signal<Record<string, string[]>>({});
  modulos = signal<{ clave: string; nombre: string }[]>([]);
  perfiles = ['Almacenista', 'Produccion', 'Ventas', 'Atencion'];
  cambiados = signal<Set<string>>(new Set());

  constructor() { this.cargar(); this.cargarPermisos(); }

  async cambiarVista(v: 'internos' | 'clientes' | 'permisos') {
    this.vista.set(v);
    if (v !== 'permisos') await this.cargar();
  }

  async cargar() {
    try {
      const r = await this.api.get('/usuarios', { tipo: this.vista() === 'clientes' ? 'clientes' : 'internos' });
      this.usuarios.set(r.usuarios);
      this.conteo.set(r.conteo);
    } catch (e) { this.avisos.error(e); }
  }

  async cargarPermisos() {
    try {
      const r = await this.api.get('/permisos');
      this.matriz.set(r.matriz);
      this.modulos.set(r.modulos);
    } catch (e) { this.avisos.error(e); }
  }

  nuevo() {
    this.form = { nombre: '', apellidos: '', correo: '', telefono: '', tipo_usuario: 'Ventas', password: '' };
    this.modal.set(true);
  }

  editar(u: any) {
    this.form = { ...u, password: '' };
    this.modal.set(true);
  }

  async guardar() {
    this.guardando.set(true);
    try {
      const r = this.form.id_usuario
        ? await this.api.put(`/usuarios/${this.form.id_usuario}`, this.form)
        : await this.api.post('/usuarios', this.form);
      this.avisos.exito(r.mensaje);
      this.modal.set(false);
      await this.cargar();
    } catch (e) { this.avisos.error(e); } finally { this.guardando.set(false); }
  }

  async alternarEstado(u: any) {
    try {
      const r = await this.api.put(`/usuarios/${u.id_usuario}/estado`, { estado: !u.estado });
      this.avisos.exito(r.mensaje);
      await this.cargar();
    } catch (e) { this.avisos.error(e); }
  }

  tiene(perfil: string, modulo: string) { return this.matriz()[perfil]?.includes(modulo); }

  alternarPermiso(perfil: string, modulo: string) {
    this.matriz.update((m) => {
      const lista = m[perfil] ?? [];
      return { ...m, [perfil]: lista.includes(modulo) ? lista.filter((x) => x !== modulo) : [...lista, modulo] };
    });
    this.cambiados.update((s) => new Set(s).add(perfil));
  }

  async guardarPermisos() {
    try {
      for (const perfil of this.cambiados()) {
        await this.api.put('/permisos', { tipo_usuario: perfil, modulos: this.matriz()[perfil] });
      }
      this.avisos.exito('Permisos guardados. Cada perfil verá su menú actualizado al cambiar de pantalla.');
      this.cambiados.set(new Set());
    } catch (e) { this.avisos.error(e); }
  }
}
