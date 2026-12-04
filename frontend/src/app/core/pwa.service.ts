import { Injectable, computed, inject, signal } from '@angular/core';
import { SwUpdate } from '@angular/service-worker';
import { filter } from 'rxjs';

type Plataforma = 'ios' | 'android' | 'escritorio';

/**
 * Todo lo de la app instalable (PWA):
 *  - guarda el evento «beforeinstallprompt» para mostrar nuestro propio botón «Instalar app»
 *  - sabe si ya se abrió como app instalada
 *  - avisa cuando hay una versión nueva y cuando no hay conexión
 * El evento se captura desde index.html (window.__eventoInstalar) porque puede llegar antes que Angular.
 */
@Injectable({ providedIn: 'root' })
export class PwaService {
  private sw = inject(SwUpdate);
  private evento = signal<any>((window as any).__eventoInstalar ?? null);

  readonly instalada = signal(
    matchMedia('(display-mode: standalone)').matches || (navigator as any).standalone === true);
  readonly plataforma: Plataforma =
    /iphone|ipad|ipod/i.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1)
      ? 'ios' : /android/i.test(navigator.userAgent) ? 'android' : 'escritorio';
  /** Sin HTTPS (o localhost) el navegador no permite instalar la app ni usar el service worker. */
  readonly seguro = window.isSecureContext;
  readonly puedeInstalar = computed(() => !!this.evento());
  readonly mostrarBoton = computed(() => !this.instalada());
  readonly enLinea = signal(navigator.onLine);
  readonly hayActualizacion = signal(false);

  constructor() {
    addEventListener('beforeinstallprompt', (e) => { e.preventDefault(); this.evento.set(e); });
    addEventListener('appinstalled', () => { this.instalada.set(true); this.evento.set(null); });
    addEventListener('online', () => this.enLinea.set(true));
    addEventListener('offline', () => this.enLinea.set(false));
    matchMedia('(display-mode: standalone)').addEventListener('change', (e) => this.instalada.set(e.matches));

    if (this.sw.isEnabled) {
      this.sw.versionUpdates.pipe(filter((e) => e.type === 'VERSION_READY')).subscribe(() => this.hayActualizacion.set(true));
      setInterval(() => this.sw.checkForUpdate().catch(() => {}), 30 * 60 * 1000);
    }
  }

  /** Abre el cuadro de instalación del navegador. Regresa false si hay que mostrar los pasos manuales. */
  async instalar(): Promise<boolean> {
    const e = this.evento();
    if (!e) return false;
    e.prompt();
    const { outcome } = await e.userChoice;
    this.evento.set(null);
    if (outcome === 'accepted') this.instalada.set(true);
    return true;
  }

  async actualizar() {
    try { await this.sw.activateUpdate(); } finally { location.reload(); }
  }
}
