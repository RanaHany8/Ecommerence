import { ComponentFixture, TestBed } from '@angular/core/testing';
import { HttpErrorResponse } from '@angular/common/http';
import { Router } from '@angular/router';
import { NgForm } from '@angular/forms';
import { of, throwError } from 'rxjs';

import { RegisterComponent } from './register.component';
import { StoreService } from '../../services/store.service';

describe('RegisterComponent', () => {
  let component: RegisterComponent;
  let fixture: ComponentFixture<RegisterComponent>;
  let store: jasmine.SpyObj<StoreService>;

  beforeEach(async () => {
    store = jasmine.createSpyObj<StoreService>('StoreService', ['register']);
    store.register.and.returnValue(of({ message: 'Account created successfully. You can log in now.' }));

    await TestBed.configureTestingModule({
      imports: [RegisterComponent],
      providers: [
        { provide: StoreService, useValue: store },
        { provide: Router, useValue: { navigateByUrl: jasmine.createSpy('navigateByUrl') } },
      ],
    }).compileComponents();

    fixture = TestBed.createComponent(RegisterComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should show backend field validation messages', () => {
    store.register.and.returnValue(throwError(() => new HttpErrorResponse({
      status: 400,
      error: { username: ['Username already exists'], password: ['Password is too common.'] },
    })));
    component.model = {
      username: 'existing_user',
      email: 'person@example.com',
      password: 'a-valid-password',
      confirmPassword: 'a-valid-password',
      phone: '',
      address: '',
    };

    component.register({ invalid: false } as NgForm);

    expect(component.usernameError).toBe('Username already exists');
    expect(component.passwordError).toBe('Password is too common.');
    expect(component.error).toBe('');
  });

  it('should explain when the registration service cannot be reached', () => {
    store.register.and.returnValue(throwError(() => new HttpErrorResponse({ status: 0 })));
    component.model = {
      username: 'new_user',
      email: 'person@example.com',
      password: 'a-valid-password',
      confirmPassword: 'a-valid-password',
      phone: '',
      address: '',
    };

    component.register({ invalid: false } as NgForm);

    expect(component.error).toContain('Could not reach');
  });
});
