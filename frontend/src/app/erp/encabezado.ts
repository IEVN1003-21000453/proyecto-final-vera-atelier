import { Component, input } from '@angular/core';

/** Título de cada módulo del ERP con espacio para acciones a la derecha. */
@Component({
  selector: 'app-encabezado',
  template: `
    <div class="mb-6 flex flex-wrap items-end justify-between gap-4">
      <div>
        <h1 class="font-display text-3xl">{{ titulo() }}</h1>
        @if (descripcion()) { <p class="mt-1 max-w-2xl text-sm">{{ descripcion() }}</p> }
      </div>
      <div class="flex flex-wrap items-center gap-2"><ng-content /></div>
    </div>`,
})
export class Encabezado {
  titulo = input.required<string>();
  descripcion = input('');
}
