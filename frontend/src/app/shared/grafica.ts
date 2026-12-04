import { Component, ElementRef, OnDestroy, effect, input, viewChild } from '@angular/core';
import ApexCharts from 'apexcharts';

/** Gráficas de Flowbite (ApexCharts) con la tipografía y colores de la marca. */
@Component({
  selector: 'app-grafica',
  template: `<div #lienzo></div>`,
})
export class Grafica implements OnDestroy {
  opciones = input.required<any>();
  private lienzo = viewChild.required<ElementRef<HTMLDivElement>>('lienzo');
  private grafica?: ApexCharts;

  constructor() {
    effect(() => {
      const base = {
        chart: { fontFamily: 'Poppins, sans-serif', toolbar: { show: false }, zoom: { enabled: false }, foreColor: '#8A7883',
          animations: { enabled: false } },
        grid: { borderColor: '#F1E4E8', strokeDashArray: 4 },
        dataLabels: { enabled: false },
        legend: { fontSize: '13px', labels: { colors: '#5E4C57' }, markers: { size: 6 } },
        tooltip: { theme: 'light' },
      };
      const o = this.opciones();
      const opciones = { ...base, ...o, chart: { ...base.chart, ...(o.chart || {}) } };
      this.grafica?.destroy();
      this.grafica = new ApexCharts(this.lienzo().nativeElement, opciones);
      this.grafica.render();
    });
  }

  ngOnDestroy() {
    this.grafica?.destroy();
  }
}
