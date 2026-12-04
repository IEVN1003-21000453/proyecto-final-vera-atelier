import { Component } from '@angular/core';
import { RouterLink } from '@angular/router';
import { NEGOCIO } from '../core/negocio';
import { POLITICAS } from './politicas-texto';

@Component({
  selector: 'app-politicas',
  imports: [RouterLink],
  template: `
    <article class="mx-auto max-w-2xl px-4 py-12 sm:px-6">
      <h1 class="font-display text-4xl">Políticas, términos y aviso de privacidad</h1>
      <p class="mt-3 text-body-subtle">Última actualización: noviembre de 2026.</p>
      @for (p of politicas; track p.titulo) {
        <section class="mt-10">
          <h2 class="font-display text-2xl">{{ p.titulo }}</h2>
          <p class="mt-3 leading-relaxed">{{ p.texto }}</p>
        </section>
      }
      <p class="mt-12 rounded-lg bg-rosa-50 p-5 text-sm">¿Dudas sobre tus datos? Escríbenos a <a class="font-medium text-malva" [href]="'mailto:' + negocio.correo">{{ negocio.correo }}</a>
        o desde <a routerLink="/" fragment="contacto" class="font-medium text-malva">el formulario de contacto</a>.</p>
    </article>`,
})
export class Politicas {
  politicas = POLITICAS;
  negocio = NEGOCIO;
}
