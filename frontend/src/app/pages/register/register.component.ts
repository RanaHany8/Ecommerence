import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { HttpErrorResponse } from '@angular/common/http';
import { NgForm, FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { StoreService } from '../../services/store.service';

@Component({
  selector: 'app-register',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink],
  templateUrl: './register.component.html',
  styleUrl: './register.component.css'
})
export class RegisterComponent {
  private readonly usernameAllowedCharacters = /^[\p{L}\p{M}\p{N}_.@+-]+$/u;

  model = {
    username: '',
    email: '',
    password: '',
    confirmPassword: '',
    phone: '',
    address: ''
  };

  loading = false;
  resendingActivation = false;
  submitted = false;
  error = '';
  resendError = '';
  usernameError = '';
  emailError = '';
  passwordError = '';
  success = '';

  constructor(
    private readonly store: StoreService
  ) {}

  get passwordsDoNotMatch(): boolean {
    return this.model.password !== '' && this.model.confirmPassword !== '' && this.model.password !== this.model.confirmPassword;
  }

  get usernameHasInvalidCharacters(): boolean {
    return this.model.username !== '' && !this.usernameAllowedCharacters.test(this.model.username);
  }

  register(form: NgForm) {
    this.submitted = true;
    this.error = '';
    this.usernameError = '';
    this.emailError = '';
    this.passwordError = '';
    this.success = '';

    if (this.usernameHasInvalidCharacters) {
      this.usernameError = 'Use letters, numbers, and only these characters: @ . + - _';
      return;
    }

    if (form.invalid || this.passwordsDoNotMatch) {
      return;
    }

    this.loading = true;
    this.store
      .register({
        username: this.model.username,
        email: this.model.email,
        password: this.model.password,
      })
      .subscribe({
        next: (response) => {
          this.success = response.message;
          this.loading = false;
        },
        error: (err: HttpErrorResponse) => {
          this.loading = false;
          const serverError = this.asErrorObject(err.error);
          this.usernameError = this.messagesFor(serverError['username']).join(' ');
          this.emailError = this.messagesFor(serverError['email']).join(' ');
          this.passwordError = this.messagesFor(serverError['password']).join(' ');

          const fieldErrors = this.usernameError || this.emailError || this.passwordError;
          if (!fieldErrors) {
            this.error = this.getRequestErrorMessage(err, serverError);
          } else {
            this.error = this.messagesFor(serverError['non_field_errors']).join(' ');
          }
        },
      });
  }

  resendActivation(): void {
    this.resendError = '';
    this.success = '';
    this.resendingActivation = true;

    this.store.resendActivation(this.model.email).subscribe({
      next: (response) => {
        this.success = response.message;
        this.resendingActivation = false;
      },
      error: (err: HttpErrorResponse) => {
        const body = this.asErrorObject(err.error);
        this.resendError = this.messagesFor(body['email']).join(' ')
          || this.getRequestErrorMessage(err, body);
        this.resendingActivation = false;
      },
    });
  }

  private asErrorObject(value: unknown): Record<string, unknown> {
    return value !== null && typeof value === 'object' && !Array.isArray(value)
      ? value as Record<string, unknown>
      : {};
  }

  private messagesFor(value: unknown): string[] {
    if (typeof value === 'string') {
      return value.trim() ? [value] : [];
    }
    if (Array.isArray(value)) {
      return value.flatMap((item) => this.messagesFor(item));
    }
    return [];
  }

  private getRequestErrorMessage(
    response: HttpErrorResponse,
    body: Record<string, unknown>
  ): string {
    const apiMessage = this.messagesFor(body['detail'] ?? body['message']).join(' ');
    if (apiMessage) {
      return apiMessage;
    }

    if (response.status === 0) {
      return 'Could not reach the registration service. Check that the API is running, its URL is correct, and CORS allows this site.';
    }
    if (response.status === 404) {
      return 'The registration endpoint was not found. Check the configured API URL and backend route.';
    }
    if (response.status >= 500) {
      return 'The registration service encountered a server error. Please try again later or contact support.';
    }
    return `Registration was rejected (HTTP ${response.status}). Review the form details and try again.`;
  }
}