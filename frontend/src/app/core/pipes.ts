import { Pipe, PipeTransform } from '@angular/core';
import { SERVIDOR } from './config';

/** Ruta de una foto: las del catálogo están en public/, las subidas desde el ERP las sirve Flask. */
@Pipe({ name: 'imagen' })
export class ImagenPipe implements PipeTransform {
  transform(ruta: string | null | undefined): string {
    if (!ruta) return '/img/logo-marca.png';
    if (ruta.startsWith('http')) return ruta;
    if (ruta.startsWith('uploads/')) return `${SERVIDOR}/${ruta}`;
    return '/' + ruta.replace(/^\//, '');
  }
}

/** $1,234.50 en pesos mexicanos. */
@Pipe({ name: 'pesos' })
export class PesosPipe implements PipeTransform {
  private f = new Intl.NumberFormat('es-MX', { style: 'currency', currency: 'MXN' });
  transform(v: number | string | null | undefined): string {
    return this.f.format(Number(v || 0));
  }
}

/** Fechas en español: 27 nov 2026 (y hora si se pide). */
@Pipe({ name: 'fecha' })
export class FechaPipe implements PipeTransform {
  transform(v: string | null | undefined, conHora = false): string {
    if (!v) return '—';
    const d = new Date(v.length === 10 ? v + 'T12:00:00' : v);
    if (isNaN(d.getTime())) return v;
    return d.toLocaleDateString('es-MX', { day: 'numeric', month: 'short', year: 'numeric',
      ...(conHora ? { hour: '2-digit', minute: '2-digit' } : {}) });
  }
}
