import { Component, input, model } from '@angular/core';
import { Icono } from './icono';

/** Modal de Flowbite controlado por Angular: <app-modal [(abierto)]="x" titulo="...">contenido</app-modal> */
@Component({
  selector: 'app-modal',
  imports: [Icono],
  host: { '(document:keydown.escape)': 'abierto() && abierto.set(false)' },
  template: `
    @if (abierto()) {
      <div class="fixed inset-0 z-[60] flex items-end justify-center bg-tinta/40 p-0 sm:items-center sm:p-4" (click)="abierto.set(false)">
        <div class="aparecer relative max-h-[92vh] w-full overflow-y-auto rounded-t-lg bg-white shadow-xl sm:rounded-lg"
             [class]="ancho()" role="dialog" aria-modal="true" (click)="$event.stopPropagation()">
          <div class="sticky top-0 z-10 flex items-center justify-between border-b border-default bg-white px-5 py-4">
            <h3 class="text-lg font-medium">{{ titulo() }}</h3>
            <button type="button" (click)="abierto.set(false)" class="rounded-base p-1.5 text-body-subtle hover:bg-rosa-50 hover:text-tinta" aria-label="Cerrar">
              <app-icono nombre="cerrar" [tam]="18" />
            </button>
          </div>
          <div class="p-5"><ng-content /></div>
        </div>
      </div>
    }`,
})
export class Modal {
  abierto = model(false);
  titulo = input('');
  ancho = input('sm:max-w-lg');
}
