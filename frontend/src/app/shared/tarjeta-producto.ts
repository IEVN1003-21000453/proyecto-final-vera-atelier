import { Component, inject, input } from '@angular/core';
import { RouterLink } from '@angular/router';
import { CarritoService } from '../core/carrito.service';
import { ImagenPipe, PesosPipe } from '../core/pipes';
import { Icono } from './icono';

/** Tarjeta de producto del catálogo (Card de Flowbite). */
@Component({
  selector: 'app-tarjeta-producto',
  imports: [RouterLink, ImagenPipe, PesosPipe, Icono],
  template: `
    @let p = producto();
    <article class="group flex h-full flex-col">
      <a [routerLink]="['/producto', p.id_producto]" class="relative block overflow-hidden rounded-lg bg-rosa-50">
        <img [src]="p.imagen | imagen" [alt]="p.nombre_producto + ' ' + (p.color || '')" loading="lazy"
             class="aspect-[4/5] w-full object-cover transition-transform duration-500 group-hover:scale-[1.03]" />
        @if (p.destacado) {
          <span class="badge absolute left-3 top-3 bg-white/90 text-malva-700">Favorito</span>
        }
      </a>
      <div class="flex flex-1 flex-col pt-3">
        <a [routerLink]="['/producto', p.id_producto]" class="font-display text-lg leading-snug text-tinta hover:text-malva">{{ p.nombre_producto }}</a>
        <p class="mt-0.5 text-sm text-body-subtle">{{ p.color }}</p>
        <div class="mt-auto flex items-center justify-between pt-3">
          <span class="text-[1.05rem] font-medium text-malva">{{ p.precio | pesos }}</span>
          <button type="button" class="btn-suave btn-sm" (click)="carrito.agregar(p.id_producto)" [disabled]="carrito.ocupado()"
                  [attr.aria-label]="'Agregar ' + p.nombre_producto + ' al carrito'">
            <app-icono nombre="mas" [tam]="16" /> Agregar
          </button>
        </div>
      </div>
    </article>`,
})
export class TarjetaProducto {
  producto = input.required<any>();
  carrito = inject(CarritoService);
}
