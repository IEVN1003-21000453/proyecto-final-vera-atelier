import { Component, computed, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { ApiService } from '../core/api.service';
import { FechaPipe, PesosPipe } from '../core/pipes';
import { Estado } from '../shared/estado';
import { Grafica } from '../shared/grafica';
import { Icono } from '../shared/icono';
import { Encabezado } from './encabezado';
import { Kpi, dinero, graficaBarras } from './kpi';

/** Módulo 5: Dashboard del Administrador. */
@Component({
  selector: 'app-dashboard',
  imports: [RouterLink, Encabezado, Kpi, Grafica, Estado, Icono, PesosPipe, FechaPipe],
  templateUrl: './dashboard.html',
})
export class Dashboard {
  private api = inject(ApiService);
  private pesos = new PesosPipe();
  d = signal<any>(null);
  error = signal('');
  hoy = new Date().toLocaleDateString('es-MX', { weekday: 'long', day: 'numeric', month: 'long' });

  variacion = computed(() => {
    const d = this.d();
    if (!d || !d.ventas_mes_pasado) return '';
    const v = ((Number(d.ventas_mes.total) - d.ventas_mes_pasado) / d.ventas_mes_pasado) * 100;
    return `${v >= 0 ? '+' : ''}${v.toFixed(0)} % contra el mes pasado`;
  });

  graficaVentas = computed(() => {
    const s = this.d()?.serie_ventas ?? [];
    const etiquetas = s.map((x: any) => new Date(x.fecha + 'T12:00').toLocaleDateString('es-MX', { day: 'numeric', month: 'short' }));
    const o: any = graficaBarras(etiquetas, s.map((x: any) => x.total), 'Ventas', { dinero: true, alto: 280 });
    o.plotOptions.bar.columnWidth = '62%';
    o.xaxis.tickAmount = 8;
    return o;
  });

  graficaEtapas = computed(() => {
    const e = this.d()?.produccion_por_etapa ?? [];
    return graficaBarras(e.map((x: any) => x.etapa), e.map((x: any) => x.n), 'Órdenes', { alto: 240 });
  });

  graficaTop = computed(() => {
    const t = this.d()?.top_productos ?? [];
    return graficaBarras(t.map((x: any) => x.nombre_producto), t.map((x: any) => Number(x.piezas)), 'Piezas vendidas', { horizontal: true, alto: 240 });
  });

  constructor() { this.cargar(); }

  async cargar() {
    try { this.d.set(await this.api.get('/dashboard')); } catch (e: any) { this.error.set(e.message); }
  }

  fmt(v: any) { return this.pesos.transform(v); }
}
