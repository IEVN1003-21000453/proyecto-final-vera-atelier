import { Component, inject, input, signal } from '@angular/core';
import { PwaService } from '../core/pwa.service';
import { Icono } from './icono';
import { Modal } from './modal';

/** Botón «Instalar app»: usa el cuadro del navegador o, si no lo hay (iPhone, Firefox…), muestra los pasos. */
@Component({
  selector: 'app-instalar-app',
  imports: [Icono, Modal],
  template: `
    @if (pwa.mostrarBoton()) {
      @switch (variante()) {
        @case ('menu') {
          <button type="button" (click)="instalar()" class="flex w-full items-center gap-3 rounded-base px-3 py-2.5 text-left text-sm text-malva hover:bg-rosa-50">
            <app-icono nombre="celular" [tam]="19" /> Instalar app
          </button>
        }
        @case ('lateral') {
          <button type="button" (click)="instalar()" class="flex w-full items-center gap-3 rounded-base bg-rosa-50 px-3 py-2 text-sm font-medium text-malva-700 hover:bg-rosa">
            <app-icono nombre="celular" [tam]="18" /> Instalar app
          </button>
        }
        @default {
          <button type="button" (click)="instalar()" class="btn-suave btn-sm" title="Instalar Vera Atelier como app">
            <app-icono nombre="celular" [tam]="16" /> <span>Instalar app</span>
          </button>
        }
      }
    }

    <app-modal [(abierto)]="pasos" titulo="Instala Vera Atelier">
      <div class="flex items-center gap-4">
        <img src="/img/icono-192.png" alt="" class="h-16 w-16 rounded-2xl border border-default" />
        <p class="text-sm">Ábrela desde tu pantalla de inicio como cualquier app, a pantalla completa y con el catálogo disponible aunque se vaya el internet.</p>
      </div>
      @if (!pwa.seguro) {
        <div class="mt-5 rounded-base bg-rosa-50 p-4 text-sm">
          <p class="font-medium text-tinta">Primero abre la dirección segura</p>
          <p class="mt-1">Estás entrando por <code>http</code>. Para instalar la app, abre la página de instalación que aparece en la ventana del servidor
            (<code>http://IP-DE-LA-PC:5001</code>), instala el certificado y entra por <code>https</code>.</p>
        </div>
      } @else {
        @switch (pwa.plataforma) {
          @case ('ios') {
            <ol class="mt-5 space-y-3 text-sm">
              <li class="flex gap-3"><span class="font-display text-xl leading-none text-malva">1</span><span>Abre esta página en <b>Safari</b>.</span></li>
              <li class="flex gap-3"><span class="font-display text-xl leading-none text-malva">2</span><span>Toca el botón <b>Compartir</b> (el cuadro con la flecha hacia arriba).</span></li>
              <li class="flex gap-3"><span class="font-display text-xl leading-none text-malva">3</span><span>Elige <b>Agregar a pantalla de inicio</b> y luego <b>Agregar</b>.</span></li>
            </ol>
          }
          @case ('android') {
            <ol class="mt-5 space-y-3 text-sm">
              <li class="flex gap-3"><span class="font-display text-xl leading-none text-malva">1</span><span>Abre el menú <b>⋮</b> de Chrome (arriba a la derecha).</span></li>
              <li class="flex gap-3"><span class="font-display text-xl leading-none text-malva">2</span><span>Toca <b>Instalar app</b> o <b>Agregar a la pantalla principal</b>.</span></li>
            </ol>
          }
          @default {
            <ol class="mt-5 space-y-3 text-sm">
              <li class="flex gap-3"><span class="font-display text-xl leading-none text-malva">1</span><span>En <b>Chrome</b> o <b>Edge</b>, da clic en el ícono de instalar que aparece al final de la barra de direcciones.</span></li>
              <li class="flex gap-3"><span class="font-display text-xl leading-none text-malva">2</span><span>Si no lo ves, abre el menú del navegador y elige <b>Instalar Vera Atelier</b> (en Edge: Aplicaciones, Instalar este sitio como aplicación).</span></li>
            </ol>
          }
        }
      }
      <div class="mt-6 flex justify-end"><button type="button" class="btn-primario" (click)="pasos.set(false)">Entendido</button></div>
    </app-modal>`,
})
export class InstalarApp {
  variante = input<'boton' | 'menu' | 'lateral'>('boton');
  pwa = inject(PwaService);
  pasos = signal(false);

  async instalar() {
    if (!(await this.pwa.instalar())) this.pasos.set(true);
  }
}
