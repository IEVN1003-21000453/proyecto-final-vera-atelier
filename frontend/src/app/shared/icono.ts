import { Component, computed, input } from '@angular/core';

/** Íconos de trazo (24×24) usados en menús y botones. */
const ICONOS: Record<string, string[]> = {
  dashboard: ['M4 4h7v7H4z', 'M13 4h7v4h-7z', 'M13 10h7v10h-7z', 'M4 13h7v7H4z'],
  usuarios: ['M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8z', 'M2.5 20.5a6.5 6.5 0 0 1 13 0', 'M16 3.6a4 4 0 0 1 0 7.3', 'M21.5 20.5a6.5 6.5 0 0 0-3.8-5.9'],
  ventas: ['M3 6.5h18v11H3z', 'M3 10h18', 'M7 14.5h4'],
  compras: ['M3 4h2.2l2.3 10.5h10.8l2-7.5H6.4', 'M9.5 19.5h.01', 'M17.5 19.5h.01'],
  materia_prima: ['M12 3l8 4.5v9L12 21l-8-4.5v-9z', 'M4 7.5l8 4.5 8-4.5', 'M12 12v9'],
  movimientos: ['M7 20V4', 'M3.5 7.5L7 4l3.5 3.5', 'M17 4v16', 'M13.5 16.5L17 20l3.5-3.5'],
  articulos: ['M3.5 12.5V4h8.5l8.5 8.5-8 8z', 'M8 8h.01'],
  produccion: ['M12 10.5a2.5 2.5 0 1 0 0-.01', 'M12 8a3 3 0 1 1 0-6 3 3 0 0 1 0 6z', 'M9.6 11.6a3 3 0 1 1-4.5-3.8 3 3 0 0 1 4.5 3.8z', 'M14.4 11.6a3 3 0 1 0 4.5-3.8 3 3 0 0 0-4.5 3.8z', 'M12 13v8.5', 'M12 18c-1.5-2-3.5-2.5-5-2'],
  inventario_pt: ['M3.5 8l8.5-4.5L20.5 8v11.5h-17z', 'M3.5 8h17', 'M9.5 12h5'],
  pedidos: ['M8 4h8v3H8z', 'M6 5.5H5v15h14v-15h-1', 'M8.5 11.5h7', 'M8.5 15.5h5'],
  facturacion: ['M6 3h12v18l-3-2-3 2-3-2-3 2z', 'M9 8h6', 'M9 12h6', 'M9 16h3'],
  soporte: ['M4 5h16v11H9l-5 4z', 'M8.5 10.5h.01', 'M12 10.5h.01', 'M15.5 10.5h.01'],
  salir: ['M15 4h4v16h-4', 'M10 16l4-4-4-4', 'M14 12H4'],
  mas: ['M12 5v14', 'M5 12h14'],
  menos: ['M5 12h14'],
  buscar: ['M10.5 17a6.5 6.5 0 1 0 0-13 6.5 6.5 0 0 0 0 13z', 'M20 20l-4.8-4.8'],
  cerrar: ['M6 6l12 12', 'M18 6L6 18'],
  check: ['M5 12.5l4.5 4.5L19 7.5'],
  lapiz: ['M4 20h4L19 9l-4-4L4 16z', 'M13.5 6.5l4 4'],
  ojo: ['M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z', 'M12 14.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5z'],
  basura: ['M4 7h16', 'M9.5 7V4.5h5V7', 'M6 7l1 13h10l1-13', 'M10 11v5', 'M14 11v5'],
  menu: ['M4 6.5h16', 'M4 12h16', 'M4 17.5h16'],
  bolsa: ['M5 8h14l-1 12H6z', 'M9 8V6.5a3 3 0 0 1 6 0V8'],
  persona: ['M12 11.5a4 4 0 1 0 0-8 4 4 0 0 0 0 8z', 'M4.5 20.5a7.5 7.5 0 0 1 15 0'],
  camion: ['M2.5 6h11v10h-11z', 'M13.5 9.5h4l3 3.5V16h-7', 'M6.5 18.5h.01', 'M17 18.5h.01'],
  tienda: ['M4 9.5V20h16V9.5', 'M3 9.5L5 4h14l2 5.5c0 1.4-1.1 2.5-2.5 2.5S16 10.9 16 9.5c0 1.4-1.8 2.5-4 2.5s-4-1.1-4-2.5C8 10.9 6.9 12 5.5 12S3 10.9 3 9.5z', 'M10 20v-5h4v5'],
  reloj: ['M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18z', 'M12 7v5l3.5 2'],
  ubicacion: ['M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z', 'M12 12a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5z'],
  telefono: ['M5 3.5h4l2 5-2.5 1.5a11 11 0 0 0 5.5 5.5L15.5 13l5 2v4a2 2 0 0 1-2 2A16.5 16.5 0 0 1 3 5.5a2 2 0 0 1 2-2z'],
  correo: ['M3.5 5.5h17v13h-17z', 'M3.5 6l8.5 7 8.5-7'],
  corazon: ['M12 20s-8-4.9-8-10.5A4.5 4.5 0 0 1 12 7a4.5 4.5 0 0 1 8 2.5C20 15.1 12 20 12 20z'],
  regalo: ['M4 9h16v4H4z', 'M5.5 13v7.5h13V13', 'M12 9v11.5', 'M12 9C10.5 5 7 5 7 7s3 2 5 2c2 0 5 0 5-2s-3.5-2-5 2'],
  hoja: ['M5 19C5 10 10 5 20 4c-.5 10-5.5 15-14.5 15', 'M5 19l8-8'],
  alerta: ['M12 4l9 16H3z', 'M12 10v4.5', 'M12 17.5h.01'],
  flecha_izq: ['M15 5l-7 7 7 7'],
  flecha_der: ['M9 5l7 7-7 7'],
  descarga: ['M12 4v11', 'M7.5 10.5L12 15l4.5-4.5', 'M5 19.5h14'],
  repetir: ['M4 12a8 8 0 0 1 13.7-5.6L20 9', 'M20 4v5h-5', 'M20 12a8 8 0 0 1-13.7 5.6L4 15', 'M4 20v-5h5'],
  imagen: ['M4 5h16v14H4z', 'M4 16l5-5 4 4 2.5-2.5L20 16', 'M15.5 9.5h.01'],
  candado: ['M6 11h12v9.5H6z', 'M8.5 11V8a3.5 3.5 0 0 1 7 0v3'],
  instagram: ['M4 8a4 4 0 0 1 4-4h8a4 4 0 0 1 4 4v8a4 4 0 0 1-4 4H8a4 4 0 0 1-4-4z', 'M12 15.5a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7z', 'M16.8 7.2h.01'],
  imprimir: ['M7 9V4h10v5', 'M6 17H4v-7h16v7h-2', 'M7 14h10v6H7z'],
  filtro: ['M4 5h16l-6 7.5V19l-4-2v-4.5z'],
  celular: ['M7.5 2.5h9v19h-9z', 'M11 18.5h2', 'M12 7v6.5', 'M9.5 11l2.5 2.5 2.5-2.5'],
  wifi_off: ['M3 3l18 18', 'M8.5 16.5a5 5 0 0 1 7 0', 'M5 12.5a10 10 0 0 1 4-2.3', 'M14.5 10.3A10 10 0 0 1 19 12.5', 'M2 8.8a15 15 0 0 1 4.4-2.7', 'M11 5.5A15 15 0 0 1 22 8.8', 'M12 20h.01'],
};

@Component({
  selector: 'app-icono',
  template: `<svg [attr.width]="tam()" [attr.height]="tam()" viewBox="0 0 24 24" fill="none" stroke="currentColor"
    [attr.stroke-width]="grosor()" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
    @for (d of trazos(); track $index) { <path [attr.d]="d" /> }
  </svg>`,
  host: { class: 'inline-flex shrink-0' },
})
export class Icono {
  nombre = input.required<string>();
  tam = input(20);
  grosor = input(1.6);
  trazos = computed(() => ICONOS[this.nombre()] ?? []);
}
