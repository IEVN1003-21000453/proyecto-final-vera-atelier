import { Injectable, computed, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import { ApiService } from './api.service';

export interface Usuario {
  id_usuario: number;
  nombre: string;
  apellidos: string;
  correo: string;
  telefono?: string;
  tipo_usuario: 'Administrador' | 'Almacenista' | 'Produccion' | 'Ventas' | 'Atencion' | 'Cliente';
  id_cliente: number | null;
  modulos: string[];
}

const CLAVE = 'vera_sesion';

/** Sesión del usuario guardada en el navegador (token + datos básicos). */
@Injectable({ providedIn: 'root' })
export class AuthService {
  private api = inject(ApiService);
  private router = inject(Router);

  readonly usuario = signal<Usuario | null>(null);
  readonly token = signal<string | null>(null);
  readonly esCliente = computed(() => this.usuario()?.tipo_usuario === 'Cliente');
  readonly esPersonal = computed(() => !!this.usuario() && !this.esCliente());

  constructor() {
    try {
      const guardada = JSON.parse(localStorage.getItem(CLAVE) || 'null');
      if (guardada?.token) {
        this.token.set(guardada.token);
        this.usuario.set(guardada.usuario);
        setTimeout(() => this.refrescar());
      }
    } catch {
      localStorage.removeItem(CLAVE);
    }
  }

  tiene(modulo: string): boolean {
    return !!this.usuario()?.modulos?.includes(modulo);
  }

  async login(correo: string, password: string) {
    const r = await this.api.post('/auth/login', { correo, password });
    this.guardar(r.token, r.usuario);
    return r;
  }

  async registro(datos: any) {
    const r = await this.api.post('/auth/registro', datos);
    this.guardar(r.token, r.usuario);
    return r;
  }

  /** Vuelve a pedir los datos del usuario (por si el administrador cambió sus permisos). */
  async refrescar() {
    try {
      const r = await this.api.get('/auth/yo');
      this.guardar(this.token()!, r.usuario);
    } catch {
      /* si el token expiró, el interceptor cierra la sesión */
    }
  }

  cerrarSesion(irA = '/') {
    localStorage.removeItem(CLAVE);
    this.token.set(null);
    this.usuario.set(null);
    this.router.navigateByUrl(irA);
  }

  /** Primera pantalla del ERP según los módulos del perfil. */
  inicioPersonal(): string {
    const orden = ['dashboard', 'produccion', 'materia_prima', 'pedidos', 'ventas', 'soporte', 'compras',
      'movimientos', 'articulos', 'inventario_pt', 'facturacion', 'usuarios'];
    const m = orden.find((x) => this.tiene(x));
    return m ? '/erp/' + RUTAS_MODULO[m] : '/';
  }

  private guardar(token: string, usuario: Usuario) {
    this.token.set(token);
    this.usuario.set(usuario);
    localStorage.setItem(CLAVE, JSON.stringify({ token, usuario }));
  }
}

export const RUTAS_MODULO: Record<string, string> = {
  dashboard: 'dashboard', usuarios: 'usuarios', ventas: 'ventas', compras: 'compras', materia_prima: 'materia-prima',
  movimientos: 'movimientos', articulos: 'articulos', produccion: 'produccion', inventario_pt: 'producto-terminado',
  pedidos: 'pedidos', facturacion: 'facturacion', soporte: 'soporte',
};
