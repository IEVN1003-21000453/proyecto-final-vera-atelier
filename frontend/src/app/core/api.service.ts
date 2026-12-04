import { HttpClient, HttpErrorResponse, HttpParams } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { firstValueFrom } from 'rxjs';
import { API } from './config';

/**
 * Todas las peticiones a Flask pasan por aquí y regresan una Promesa:
 *   const r = await this.api.get('/catalogo');
 * Si Flask responde con error, se lanza un Error con el mensaje que mandó el servidor.
 */
@Injectable({ providedIn: 'root' })
export class ApiService {
  private http = inject(HttpClient);

  get<T = any>(ruta: string, filtros: Record<string, any> = {}): Promise<T> {
    let params = new HttpParams();
    for (const [k, v] of Object.entries(filtros)) {
      if (v !== null && v !== undefined && v !== '') params = params.set(k, String(v));
    }
    return this.ejecutar(this.http.get<T>(API + ruta, { params }));
  }

  post<T = any>(ruta: string, datos: any = {}): Promise<T> {
    return this.ejecutar(this.http.post<T>(API + ruta, datos));
  }

  put<T = any>(ruta: string, datos: any = {}): Promise<T> {
    return this.ejecutar(this.http.put<T>(API + ruta, datos));
  }

  delete<T = any>(ruta: string): Promise<T> {
    return this.ejecutar(this.http.delete<T>(API + ruta));
  }

  subirImagen(archivo: File): Promise<{ imagen: string; mensaje: string }> {
    const datos = new FormData();
    datos.append('imagen', archivo);
    return this.ejecutar(this.http.post<any>(API + '/articulos/imagen', datos));
  }

  private async ejecutar<T>(peticion: any): Promise<T> {
    try {
      return await firstValueFrom<T>(peticion);
    } catch (e) {
      const err = e as HttpErrorResponse;
      if (err.status === 0) {
        throw new Error('No hay conexión con el servidor. Revisa que Flask esté encendido (python app.py).');
      }
      throw new Error(err.error?.mensaje || 'Ocurrió un error inesperado');
    }
  }
}
