import { Component, computed, input } from '@angular/core';

const COLORES: Record<string, string> = {
  'Pendiente': 'bg-lavanda text-ciruela',
  'En producción': 'bg-rosa text-malva-700',
  'En proceso': 'bg-rosa text-malva-700',
  'Terminado': 'bg-salvia-50 text-salvia-700',
  'Entregado': 'bg-salvia text-tinta',
  'Cancelado': 'bg-gray-100 text-gray-600',
  'Cancelada': 'bg-gray-100 text-gray-600',
  'Enviada': 'bg-lavanda text-ciruela',
  'Recibida': 'bg-salvia-50 text-salvia-700',
  'Pagada': 'bg-salvia-50 text-salvia-700',
  'Emitida': 'bg-salvia-50 text-salvia-700',
  'Abierto': 'bg-rosa text-malva-700',
  'En atención': 'bg-lavanda text-ciruela',
  'Resuelto': 'bg-salvia-50 text-salvia-700',
  'Activo': 'bg-salvia-50 text-salvia-700',
  'Inactivo': 'bg-gray-100 text-gray-600',
  'Bajo mínimo': 'bg-red-50 text-red-700',
  'Entrada': 'bg-salvia-50 text-salvia-700',
  'Salida': 'bg-rosa text-malva-700',
};

/** Badge de Flowbite con el color que corresponde a cada estatus. */
@Component({
  selector: 'app-estado',
  template: `<span class="badge" [class]="clase()"><span class="h-1.5 w-1.5 rounded-full bg-current opacity-70"></span>{{ texto() || valor() }}</span>`,
})
export class Estado {
  valor = input.required<string>();
  texto = input<string>('');
  clase = computed(() => COLORES[this.valor()] ?? 'bg-gray-100 text-gray-700');
}
