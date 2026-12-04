import { Component, inject } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { PwaService } from './core/pwa.service';
import { Avisos } from './shared/avisos';
import { Icono } from './shared/icono';

@Component({
  selector: 'app-root',
  imports: [RouterOutlet, Avisos, Icono],
  template: `
    @if (!pwa.enLinea()) {
      <div class="sticky top-0 z-[70] flex items-center justify-center gap-2 bg-tinta px-4 py-2 text-center text-sm text-white" role="status">
        <app-icono nombre="wifi_off" [tam]="16" /> Sin conexión. Puedes ver el catálogo guardado; para pedir o usar el sistema necesitas red.
      </div>
    }
    <router-outlet />
    <app-avisos />
    @if (pwa.hayActualizacion()) {
      <div class="aparecer fixed bottom-5 left-1/2 z-[75] flex w-[min(28rem,calc(100vw-2.5rem))] -translate-x-1/2 items-center gap-3 rounded-base border border-default bg-white p-4 text-sm shadow-lg" role="alert">
        <p class="flex-1 text-tinta">Hay una versión nueva de Vera Atelier.</p>
        <button type="button" class="btn-primario btn-sm" (click)="pwa.actualizar()">Actualizar</button>
      </div>
    }`,
})
export class App {
  pwa = inject(PwaService);
}
