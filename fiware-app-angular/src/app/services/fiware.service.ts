import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable, throwError } from 'rxjs';
import { catchError } from 'rxjs/operators';
import {environment} from '../../environments/environment';

@Injectable({ providedIn: 'root' })
export class FiwareService {

  private baseUrl = ''
  constructor(private http: HttpClient) {
    this.baseUrl = environment.BASE_URL;
  }



  getStatus(): Observable<any> {
    
    const operation = `${this.baseUrl}/version`;
    
    return this.http.get(operation).pipe(
      catchError((error) => {
        console.error('Error fetching Orion version:', error);
        return throwError(() => new Error('Failed to fetch Orion version'));
      })
    );
  }

  
}
