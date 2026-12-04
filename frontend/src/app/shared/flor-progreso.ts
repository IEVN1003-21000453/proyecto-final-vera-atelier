import { Component, computed, input } from '@angular/core';

/**
 * El avance de producción dibujado como una flor que se abre:
 * cada etapa terminada (Corte, Moldeado, Ensamblado, Montaje, Empacado) agrega un pétalo.
 * etapa = 0 (sin empezar) … 5 (todas las etapas listas).
 */
@Component({
  selector: 'app-flor-progreso',
  template: `
    <svg [attr.width]="tam()" [attr.height]="tam() * 1.25" viewBox="0 0 100 125" role="img"
         [attr.aria-label]="'Avance: ' + etapa() + ' de 5 etapas'">
      <path d="M50 64 C50 85 48 100 50 122" stroke="#7FA076" stroke-width="3" fill="none" stroke-linecap="round" />
      <path d="M50 98 C38 90 28 92 22 98 C32 106 42 104 50 98Z" fill="#B2C9AB" />
      <path d="M50 88 C62 80 72 82 78 88 C68 96 58 94 50 88Z" fill="#B2C9AB" />
      @for (p of petalos; track p.i) {
        <ellipse cx="50" cy="26" rx="13" ry="22" [attr.transform]="'rotate(' + p.r + ' 50 46)'"
                 [attr.fill]="p.i < etapa() ? (p.i % 2 ? '#F49AC2' : '#E88AB4') : '#FFFFFF'"
                 [attr.stroke]="p.i < etapa() ? '#D97AA6' : '#EAD9DF'" stroke-width="1.5"
                 [attr.stroke-dasharray]="p.i < etapa() ? null : '3 3'" />
      }
      <circle cx="50" cy="46" r="10" [attr.fill]="etapa() >= 5 ? '#8F5472' : '#FADADD'" stroke="#FFFFFF" stroke-width="2" />
      @if (etapa() >= 5) { <path d="M45 46.5l3.5 3.5 7-7.5" stroke="#fff" stroke-width="2.5" fill="none" stroke-linecap="round" stroke-linejoin="round" /> }
    </svg>`,
  host: { class: 'inline-block' },
})
export class FlorProgreso {
  etapa = input(0);
  tam = input(64);
  readonly petalos = [0, 1, 2, 3, 4].map((i) => ({ i, r: i * 72 }));
}

export const ETAPAS = ['Corte', 'Moldeado', 'Ensamblado', 'Montaje', 'Empacado'];

/** Etapas completadas de una orden de producción (0-5). */
export function etapasListas(o: { estado_produccion?: string; estado?: string; departamento_actual?: string }): number {
  const estado = o.estado_produccion ?? o.estado;
  if (estado === 'Terminado') return 5;
  if (estado !== 'En proceso') return 0;
  return ETAPAS.indexOf(o.departamento_actual ?? 'Corte');
}
