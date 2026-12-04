import { Component, input } from '@angular/core';
import { FechaPipe, ImagenPipe, PesosPipe } from '../core/pipes';
import { Estado } from '../shared/estado';
import { FlorProgreso, etapasListas } from '../shared/flor-progreso';

/** Detalle completo de un pedido (se usa en Pedidos, Ventas y Facturación). */
@Component({
  selector: 'app-detalle-pedido',
  imports: [Estado, FlorProgreso, PesosPipe, FechaPipe, ImagenPipe],
  template: `
    @let p = pedido();
    <div class="flex flex-wrap items-center justify-between gap-3">
      <div><p class="font-display text-2xl text-tinta">{{ p.numero_pedido }}</p><p class="text-sm text-body-subtle">Hecho el {{ p.fecha_pedido | fecha: true }}</p></div>
      <app-estado [valor]="p.estado_pedido" />
    </div>
    <div class="mt-4 grid gap-4 text-sm sm:grid-cols-2">
      <div class="rounded-base bg-neutral-secondary-medium p-3">
        <p class="text-xs text-body-subtle">Cliente</p>
        <p class="font-medium text-tinta">{{ p.nombre }} {{ p.apellidos }}</p>
        <p>{{ p.correo_electronico }}</p><p>{{ p.telefono || 'Sin teléfono' }}</p>
      </div>
      <div class="rounded-base bg-neutral-secondary-medium p-3">
        <p class="text-xs text-body-subtle">Entrega</p>
        <p class="font-medium text-tinta">{{ p.metodo_entrega }}, {{ p.fecha_entrega | fecha }}</p>
        @if (p.direccion_entrega) { <p>{{ p.direccion_entrega }}</p> }
        @if (p.observaciones) { <p class="mt-1 whitespace-pre-line text-body-subtle">{{ p.observaciones }}</p> }
      </div>
    </div>
    <ul class="mt-4 divide-y divide-default-subtle rounded-base border border-default">
      @for (d of p.detalles; track d.id_detalle_pedido) {
        <li class="flex items-center gap-3 p-3 text-sm">
          <img [src]="d.imagen | imagen" alt="" class="h-12 w-12 rounded-base object-cover" />
          <div class="min-w-0 flex-1">
            <p class="font-medium text-tinta">{{ d.cantidad }} × {{ d.nombre_producto }} <span class="font-normal text-body-subtle">{{ d.color }}</span></p>
            @if (d.dedicatoria) { <p class="truncate text-xs italic text-ciruela">«{{ d.dedicatoria }}»</p> }
            <p class="text-xs text-body-subtle">
              @if (d.estado_produccion === 'En proceso') { Producción: {{ d.departamento_actual }} }
              @else if (d.estado_produccion) { Producción: {{ d.estado_produccion }} }
            </p>
          </div>
          <app-flor-progreso [etapa]="p.estado_pedido === 'Entregado' ? 5 : listas(d)" [tam]="30" />
          <span class="w-20 text-right font-medium text-tinta">{{ d.subtotal | pesos }}</span>
        </li>
      }
    </ul>
    <dl class="mt-3 ml-auto w-full max-w-xs space-y-1 text-sm">
      <div class="flex justify-between"><dt>Subtotal</dt><dd>{{ p.subtotal | pesos }}</dd></div>
      <div class="flex justify-between"><dt>Envío</dt><dd>{{ p.costo_envio | pesos }}</dd></div>
      <div class="flex justify-between border-t border-default pt-1 font-medium text-tinta"><dt>Total</dt><dd>{{ p.total | pesos }}</dd></div>
    </dl>
    @if (p.venta) {
      <p class="mt-3 rounded-base bg-salvia-50 p-3 text-sm text-salvia-700">Venta registrada el {{ p.venta.fecha_venta | fecha: true }} por {{ p.venta.vendedor || 'el taller' }}, pago con {{ p.venta.metodo_pago }}.
        @if (p.factura) { Factura {{ p.factura.folio }} ({{ p.factura.estado_factura }}). }</p>
    }`,
})
export class DetallePedido {
  pedido = input.required<any>();
  listas = etapasListas;
}
