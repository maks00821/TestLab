import { FormEvent, useState } from 'react';
import { User, UserRole } from '../../types/auth';
import { UserCreate, UserUpdate, USER_ROLES } from '../../types/user';
import { ErrorMessage } from '../ErrorMessage';
import { Spinner } from '../Spinner';

interface UserFormProps {
  mode: 'create' | 'edit';
  initialData?: User;
  onSubmit: (data: UserCreate | UserUpdate) => Promise<void>;
  onCancel: () => void;
}

interface FormErrors {
  name?: string;
  email?: string;
  password?: string;
}

function validateName(name: string): string | undefined {
  const trimmed = name.trim();
  if (!trimmed) {
    return 'Name is required and cannot contain only spaces.';
  }
  if (trimmed.length > 100) {
    return 'Name must be between 1 and 100 characters.';
  }
  return undefined;
}

function validateEmail(email: string): string | undefined {
  const trimmed = email.trim();
  if (!trimmed) {
    return 'Email is required.';
  }
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  if (!emailRegex.test(trimmed)) {
    return 'Please enter a valid email address.';
  }
  return undefined;
}

function validatePassword(password: string, required: boolean): string | undefined {
  if (!password) {
    if (required) {
      return 'Password is required.';
    }
    return undefined;
  }
  if (password.length < 8) {
    return 'Password must be at least 8 characters long.';
  }
  if (password.length > 128) {
    return 'Password must not exceed 128 characters.';
  }
  return undefined;
}

export function UserForm({ mode, initialData, onSubmit, onCancel }: UserFormProps) {
  const [name, setName] = useState(initialData?.name ?? '');
  const [email, setEmail] = useState(initialData?.email ?? '');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState<UserRole>(initialData?.role ?? 'VIEWER');
  const [isActive, setIsActive] = useState(initialData?.is_active ?? true);

  const [errors, setErrors] = useState<FormErrors>({});
  const [apiError, setApiError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setApiError('');

    const newErrors: FormErrors = {};

    const nameError = validateName(name);
    if (nameError) newErrors.name = nameError;

    if (mode === 'create') {
      const emailError = validateEmail(email);
      if (emailError) newErrors.email = emailError;

      const passwordError = validatePassword(password, true);
      if (passwordError) newErrors.password = passwordError;
    } else {
      const passwordError = validatePassword(password, false);
      if (passwordError) newErrors.password = passwordError;
    }

    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors);
      return;
    }

    setErrors({});
    setSubmitting(true);

    try {
      if (mode === 'create') {
        const payload: UserCreate = {
          email: email.trim().toLowerCase(),
          name: name.trim(),
          password,
          role,
          is_active: isActive,
        };
        await onSubmit(payload);
      } else {
        const payload: UserUpdate = {
          name: name.trim(),
          role,
          is_active: isActive,
        };
        // Only include password if it was changed
        if (password) {
          payload.password = password;
        }
        await onSubmit(payload);
      }
    } catch (error) {
      setApiError(error instanceof Error ? error.message : 'An error occurred.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="user-form-card">
      <h2 className="form-title">{mode === 'create' ? 'Create User' : 'Edit User'}</h2>

      {apiError && <ErrorMessage message={apiError} onDismiss={() => setApiError('')} />}

      <form onSubmit={handleSubmit} noValidate>
        <div className="form-field">
          <label htmlFor="user-name">
            Name <span className="required-mark">*</span>
          </label>
          <input
            id="user-name"
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="John Doe"
            disabled={submitting}
            className={errors.name ? 'input-error' : ''}
          />
          {errors.name && <span className="field-error">{errors.name}</span>}
        </div>

        {mode === 'create' && (
          <div className="form-field">
            <label htmlFor="user-email">
              Email <span className="required-mark">*</span>
            </label>
            <input
              id="user-email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="john@example.com"
              disabled={submitting}
              className={errors.email ? 'input-error' : ''}
            />
            {errors.email && <span className="field-error">{errors.email}</span>}
          </div>
        )}

        {mode === 'edit' && initialData && (
          <div className="form-field">
            <label>Email</label>
            <input type="text" value={initialData.email} disabled />
            <span className="field-hint">Email cannot be changed after creation.</span>
          </div>
        )}

        <div className="form-field">
          <label htmlFor="user-password">
            Password {mode === 'create' && <span className="required-mark">*</span>}
          </label>
          <input
            id="user-password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder={mode === 'create' ? 'Minimum 8 characters' : 'Leave empty to keep current'}
            disabled={submitting}
            className={errors.password ? 'input-error' : ''}
          />
          {errors.password && <span className="field-error">{errors.password}</span>}
        </div>

        <div className="form-field">
          <label htmlFor="user-role">
            Role <span className="required-mark">*</span>
          </label>
          <select
            id="user-role"
            value={role}
            onChange={(e) => setRole(e.target.value as UserRole)}
            disabled={submitting}
          >
            {USER_ROLES.map((r) => (
              <option key={r} value={r}>
                {r}
              </option>
            ))}
          </select>
        </div>

        <div className="form-field form-field-checkbox">
          <label htmlFor="user-is-active">
            <input
              id="user-is-active"
              type="checkbox"
              checked={isActive}
              onChange={(e) => setIsActive(e.target.checked)}
              disabled={submitting}
            />
            Active
          </label>
        </div>

        <div className="form-actions">
          <button type="submit" className="btn btn-primary" disabled={submitting}>
            {submitting ? <Spinner /> : mode === 'create' ? 'Create' : 'Save Changes'}
          </button>
          <button
            type="button"
            className="btn btn-secondary"
            onClick={onCancel}
            disabled={submitting}
          >
            Cancel
          </button>
        </div>
      </form>
    </div>
  );
}