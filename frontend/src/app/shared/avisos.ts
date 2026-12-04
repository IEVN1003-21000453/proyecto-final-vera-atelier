import { Component, inject } from '@angular/core';
import { AvisosService } from '../core/avisos.service';
import { Icono } from './icono';

/** Contenedor de toasts (componente Toast de Flowbite). */
@Component({
  selector: 'app-avisos',
  imports: [Icono],
  template: `
    <div class="fixed bottom-5 right-5 z-[80] flex w-[min(24rem,calc(100vw-2.5rem))] flex-col gap-3" aria-live="polite">
      @for (a of avisos.lista(); track a.id) {
        <div class="aparecer flex items-start gap-3 rounded-base border border-default bg-white p-4 text-sm text-body shadow-lg" role="alert">
          <div class="inline-flex h-8 w-8 shrink-0 items-center justify-center rounded-base"
               [class]="a.tipo === 'exito' ? 'bg-salvia-50 text-salvia-700' : a.tipo === 'error' ? 'bg-red-50 text-red-700' : 'bg-lavanda text-ciruela'">
            <app-icono [nombre]="a.tipo === 'exito' ? 'check' : a.tipo === 'error' ? 'alerta' : 'corazon'" [tam]="18" />
          </div>
          <p class="flex-1 pt-1.5 leading-snug text-tinta">{{ a.texto }}</p>
          <button type="button" (click)="avisos.cerrar(a.id)" class="-m-1 rounded-base p-1.5 text-body-subtle hover:bg-rosa-50 hover:text-tinta" aria-label="Cerrar">
            <app-icono nombre="cerrar" [tam]="16" />
          </button>
        </div>
      }
    </div>`,
})
export class Avisos {
  avisos = inject(AvisosService);
}
