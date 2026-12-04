import { Injectable, signal } from '@angular/core';

export interface Aviso { id: number; tipo: 'exito' | 'error' | 'info'; texto: string; }

/** Mensajes flotantes (toasts de Flowbite). */
@Injectable({ providedIn: 'root' })
export class AvisosService {
  readonly lista = signal<Aviso[]>([]);
  private siguiente = 1;

  exito(texto: string) { this.mostrar('exito', texto); }
  error(texto: string | unknown) { this.mostrar('error', texto instanceof Error ? texto.message : String(texto)); }
  info(texto: string) { this.mostrar('info', texto); }

  cerrar(id: number) { this.lista.update((l) => l.filter((a) => a.id !== id)); }

  private mostrar(tipo: Aviso['tipo'], texto: string) {
    const id = this.siguiente++;
    this.lista.update((l) => [...l.slice(-3), { id, tipo, texto }]);
    setTimeout(() => this.cerrar(id), tipo === 'error' ? 6000 : 4000);
  }
}
