import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { AuthService } from './auth.service';

/** Portal del cliente: requiere sesión de cliente. */
export const clienteGuard: CanActivateFn = (_r, estado) => {
  const auth = inject(AuthService);
  if (auth.esCliente()) return true;
  return inject(Router).createUrlTree(['/login'], { queryParams: { volver: estado.url } });
};

/** ERP: requiere sesión de personal y, si la ruta lo indica, el módulo correspondiente. */
export const personalGuard: CanActivateFn = (ruta) => {
  const auth = inject(AuthService);
  const router = inject(Router);
  if (!auth.esPersonal()) return router.createUrlTree(['/login']);
  const modulo = ruta.data?.['modulo'];
  if (modulo && !auth.tiene(modulo)) return router.createUrlTree([auth.inicioPersonal()]);
  return true;
};

/** Login y registro: si ya hay sesión, manda a su inicio. */
export const invitadoGuard: CanActivateFn = () => {
  const auth = inject(AuthService);
  if (!auth.usuario()) return true;
  return inject(Router).createUrlTree([auth.esCliente() ? '/' : auth.inicioPersonal()]);
};
