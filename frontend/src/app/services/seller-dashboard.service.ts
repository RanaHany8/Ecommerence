import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

import { SellerDashboard } from '../models/seller-dashboard.model';
import { environment } from '../../environments/environment';

@Injectable({
  providedIn: 'root'
})
export class SellerDashboardService {

  private apiUrl = `${environment.apiUrl}/auth/seller-dashboard/`;

  constructor(
    private http: HttpClient
  ) {}

  getDashboard(): Observable<SellerDashboard> {
    return this.http.get<SellerDashboard>(
      this.apiUrl
    );
  }
}