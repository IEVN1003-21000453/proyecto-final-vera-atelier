import { Component, inject, input, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { AuthService } from '../core/auth.service';
import { AvisosService } from '../core/avisos.service';
import { Icono } from '../shared/icono';

/** Inicio de sesión (clientes y personal) y registro de clientes. */
@Component({
  selector: 'app-acceso',
  imports: [FormsModule, RouterLink, Icono],
  templateUrl: './acceso.html',
})
export class Acceso {
  modo = input<'login' | 'registro'>('login');   // viene de data en app.routes.ts
  private auth = inject(AuthService);
  private avisos = inject(AvisosService);
  private router = inject(Router);
  private ruta = inject(ActivatedRoute);

  enviando = signal(false);
  error = signal('');
  verClave = signal(false);
  login = { correo: '', password: '' };
  registro = { nombre: '', apellidos: '', correo: '', telefono: '', password: '', confirmar: '', acepta_terminos: false };

  cuentasDemo = [
    { perfil: 'Administrador', correo: 'admin@veraatelier.mx' },
    { perfil: 'Almacenista', correo: 'almacen@veraatelier.mx' },
    { perfil: 'Producción', correo: 'produccion@veraatelier.mx' },
    { perfil: 'Ventas', correo: 'ventas@veraatelier.mx' },
    { perfil: 'Atención', correo: 'atencion@veraatelier.mx' },
    { perfil: 'Cliente', correo: 'camila@correo.com' },
  ];

  usarDemo(correo: string) {
    this.login = { correo, password: 'Vera2026!' };
    this.error.set('');
  }

  async entrar() {
    await this.ejecutar(() => this.auth.login(this.login.correo, this.login.password));
  }

  async crearCuenta() {
    if (this.registro.password !== this.registro.confirmar) {
      this.error.set('Las contraseñas no coinciden');
      return;
    }
    await this.ejecutar(() => this.auth.registro(this.registro));
  }

  private async ejecutar(accion: () => Promise<any>) {
    this.enviando.set(true);
    this.error.set('');
    try {
      const r = await accion();
      this.avisos.exito(r.mensaje);
      const volver = this.ruta.snapshot.queryParamMap.get('volver');
      if (this.auth.esCliente()) this.router.navigateByUrl(volver && !volver.startsWith('/erp') ? volver : '/');
      else this.router.navigateByUrl(this.auth.inicioPersonal());
    } catch (e: any) {
      this.error.set(e.message);
    } finally {
      this.enviando.set(false);
    }
  }
}
