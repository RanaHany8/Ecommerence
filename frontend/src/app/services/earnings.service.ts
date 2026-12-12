import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

import { Earnings } from '../models/earnings.model';
import { environment } from '../../environments/environment';

@Injectable({
  providedIn: 'root'
})
export class EarningsService {

  private apiUrl = `${environment.apiUrl}/auth/earnings/`;

  constructor(private http: HttpClient) {}

  getEarnings(): Observable<Earnings> {
    return this.http.get<Earnings>(this.apiUrl);
  }
}