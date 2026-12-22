import { Component } from '@angular/core';
import { FormsModule, NgForm } from '@angular/forms';
import { CommonModule } from '@angular/common';
import { HttpErrorResponse } from '@angular/common/http';
import { Router, RouterLink } from '@angular/router';
import { AuthService } from '../../services/auth.service';

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink],
  templateUrl: './login.component.html',
  styleUrl: './login.component.css'
})
export class LoginComponent {

  model = {
    email: '',
    password: ''
  };

  loading = false;
  submitted = false;
  error = '';

  constructor(
    private readonly auth: AuthService,
    private readonly router: Router
  ) {}

  login(form: NgForm) {
    this.submitted = true;
    this.error = '';

    if (form.invalid) {
      return;
    }

    this.loading = true;
    this.auth.login({
      email: this.model.email.trim().toLowerCase(),
      password: this.model.password,
    }).subscribe({
      next: (res: any) => {
        localStorage.setItem('access_token', res.access);
        localStorage.setItem('refresh_token', res.refresh);
        localStorage.setItem('user_name', res.user.username);
        this.auth.refreshAuthState();
        this.loading = false;
        this.router.navigateByUrl('/');
      },
      error: (err: HttpErrorResponse) => {
        this.loading = false;
        if (err.status === 0) {
          this.error = 'Could not reach the login service. Check that the backend is running.';
        } else if (typeof err.error?.detail === 'string') {
          this.error = err.error.detail;
        } else if (err.status === 404) {
          this.error = 'No account exists for this email address.';
        } else if (err.status >= 500) {
          this.error = 'The login service is temporarily unavailable. Please try again.';
        } else {
          this.error = 'Login failed. Check your email and password and try again.';
        }
      },
    });
  }
}
