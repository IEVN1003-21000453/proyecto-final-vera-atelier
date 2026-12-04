import { Component, input } from '@angular/core';

/** Indicador del ERP: etiqueta pequeña, número grande y una nota opcional. */
@Component({
  selector: 'app-kpi',
  template: `
    <div class="panel h-full p-5">
      <p class="text-sm text-body-subtle">{{ etiqueta() }}</p>
      <p class="mt-1 font-display text-3xl text-tinta">{{ valor() }}</p>
      @if (nota()) { <p class="mt-1 text-xs" [class]="tono() === 'alerta' ? 'text-red-700' : tono() === 'bien' ? 'text-salvia-700' : 'text-body-subtle'">{{ nota() }}</p> }
    </div>`,
})
export class Kpi {
  etiqueta = input.required<string>();
  valor = input.required<string | number>();
  nota = input('');
  tono = input<'normal' | 'alerta' | 'bien'>('normal');
}

/** Opciones base de gráfica de una sola serie con el color de la marca. */
export function graficaBarras(categorias: string[], valores: number[], nombre: string, opciones: any = {}) {
  return {
    chart: { type: 'bar', height: opciones.alto ?? 260 },
    series: [{ name: nombre, data: valores }],
    colors: ['#8F5472'],
    plotOptions: { bar: { borderRadius: 4, borderRadiusApplication: 'end', columnWidth: '55%', horizontal: !!opciones.horizontal, barHeight: '60%' } },
    xaxis: { categories: categorias, labels: { rotate: 0, hideOverlappingLabels: true, trim: true, style: { fontSize: '12px' }, ...(opciones.horizontal ? { formatter: opciones.dinero ? dinero : entero } : {}) },
             axisBorder: { show: false }, axisTicks: { show: false } },
    yaxis: { forceNiceScale: true, labels: { style: { fontSize: '12px' }, maxWidth: 170, ...(opciones.horizontal ? {} : { formatter: opciones.dinero ? dinero : entero }) } },
    tooltip: { y: { formatter: opciones.dinero ? dinero : (v: number) => `${v}` } },
  };
}

const entero = (v: number) => (Number.isInteger(Number(v)) ? `${v}` : '');
export const dinero = (v: number) => '$' + Number(v || 0).toLocaleString('es-MX', { maximumFractionDigits: 0 });
