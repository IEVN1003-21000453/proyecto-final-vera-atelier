import { Component, inject } from '@angular/core';
import { Router } from '@angular/router';
import { AuthService } from '../core/auth.service';

/** /erp manda a cada perfil a su primer módulo. */
@Component({ selector: 'app-inicio-erp', template: '' })
export class InicioErp {
  constructor() {
    const auth = inject(AuthService);
    inject(Router).navigateByUrl(auth.inicioPersonal(), { replaceUrl: true });
  }
}
