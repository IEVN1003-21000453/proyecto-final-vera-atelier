import { Component, effect, inject, input, signal } from '@angular/core';
import { LowerCasePipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { ApiService } from '../core/api.service';
import { AuthService } from '../core/auth.service';
import { AvisosService } from '../core/avisos.service';
import { CarritoService } from '../core/carrito.service';
import { FechaPipe, ImagenPipe, PesosPipe } from '../core/pipes';
import { Estado } from '../shared/estado';
import { Icono } from '../shared/icono';

/** Portal del cliente: perfil, historial de pedidos y soporte. */
@Component({
  selector: 'app-cuenta',
  imports: [FormsModule, RouterLink, LowerCasePipe, Estado, Icono, ImagenPipe, PesosPipe, FechaPipe],
  templateUrl: './cuenta.html',
})
export class Cuenta {
  tab = input<string>();          // ?tab=pedidos | soporte
  private api = inject(ApiService);
  private avisos = inject(AvisosService);
  private router = inject(Router);
  private carrito = inject(CarritoService);
  auth = inject(AuthService);

  pestanas = [
    { clave: 'perfil', texto: 'Mi perfil', icono: 'persona' },
    { clave: 'pedidos', texto: 'Mis pedidos', icono: 'pedidos' },
    { clave: 'soporte', texto: 'Soporte', icono: 'soporte' },
  ];
  activa = signal('perfil');
  cliente = signal<any>(null);
  pedidos = signal<any[] | null>(null);
  tickets = signal<any[] | null>(null);
  guardando = signal(false);
  perfil: any = {};
  clave = { actual: '', nueva: '', confirmar: '' };
  ticket = { asunto: 'Pedido', id_pedido: '', mensaje: '' };

  constructor() {
    effect(() => this.activa.set(this.tab() || 'perfil'));
    this.cargarPerfil();
    this.cargarPedidos();
    this.cargarTickets();
  }

  ir(clave: string) {
    this.router.navigate([], { queryParams: { tab: clave === 'perfil' ? null : clave } });
  }

  async cargarPerfil() {
    try {
      const r = await this.api.get('/cliente/perfil');
      this.perfil = { ...r.cliente };
      this.cliente.set(r.cliente);
    } catch (e) { this.avisos.error(e); }
  }

  async cargarPedidos() {
    try { this.pedidos.set((await this.api.get('/cliente/pedidos')).pedidos); } catch (e) { this.avisos.error(e); }
  }

  async cargarTickets() {
    try { this.tickets.set((await this.api.get('/cliente/tickets')).tickets); } catch { this.tickets.set([]); }
  }

  async guardarPerfil() {
    await this.accion(async () => {
      const r = await this.api.put('/cliente/perfil', this.perfil);
      await this.auth.refrescar();
      await this.cargarPerfil();
      return r;
    });
  }

  async cambiarClave() {
    if (this.clave.nueva !== this.clave.confirmar) { this.avisos.error('Las contraseñas nuevas no coinciden'); return; }
    await this.accion(async () => {
      const r = await this.api.put('/cliente/password', this.clave);
      this.clave = { actual: '', nueva: '', confirmar: '' };
      return r;
    });
  }

  async repetir(p: any) {
    await this.accion(async () => {
      const r = await this.api.post(`/cliente/pedidos/${p.id_pedido}/repetir`);
      this.carrito.aplicar(r);
      this.router.navigateByUrl('/carrito');
      return r;
    });
  }

  async enviarTicket() {
    await this.accion(async () => {
      const r = await this.api.post('/cliente/tickets', { ...this.ticket, id_pedido: this.ticket.id_pedido || null });
      this.ticket = { asunto: 'Pedido', id_pedido: '', mensaje: '' };
      await this.cargarTickets();
      return r;
    });
  }

  private async accion(fn: () => Promise<any>) {
    this.guardando.set(true);
    try { const r = await fn(); this.avisos.exito(r.mensaje); } catch (e) { this.avisos.error(e); } finally { this.guardando.set(false); }
  }
}
