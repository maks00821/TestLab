import { FormEvent, useState } from 'react';
import { Project, ProjectCreate, ProjectUpdate } from '../../types/project';
import { ErrorMessage } from '../ErrorMessage';
import { Spinner } from '../Spinner';

interface ProjectFormProps {
  mode: 'create' | 'edit';
  initialData?: Project;
  onSubmit: (data: ProjectCreate | ProjectUpdate) => Promise<void>;
  onCancel: () => void;
}

interface FormErrors {
  name?: string;
  key?: string;
  description?: string;
}

const KEY_REGEX = /^[A-Z][A-Z0-9_]{1,9}$/;

function validateName(name: string): string | undefined {
  const trimmed = name.trim();
  if (!trimmed) {
    return 'Name is required and cannot contain only spaces.';
  }
  if (trimmed.length > 200) {
    return 'Name must be between 1 and 200 characters.';
  }
  return undefined;
}

function validateKey(key: string): string | undefined {
  if (!key) {
    return 'Key is required.';
  }
  if (key.length < 2 || key.length > 10) {
    return 'Key must be between 2 and 10 characters.';
  }
  if (!KEY_REGEX.test(key)) {
    return 'Key must start with A-Z and contain only uppercase letters, digits, and underscores.';
  }
  return undefined;
}

function validateDescription(description: string): string | undefined {
  if (description.length > 2000) {
    return 'Description must not exceed 2000 characters.';
  }
  return undefined;
}

export function ProjectForm({
  mode,
  initialData,
  onSubmit,
  onCancel,
}: ProjectFormProps) {
  const [name, setName] = useState(initialData?.name ?? '');
  const [key, setKey] = useState(initialData?.key ?? '');
  const [description, setDescription] = useState(initialData?.description ?? '');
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
      const keyError = validateKey(key);
      if (keyError) newErrors.key = keyError;
    }

    const descriptionError = validateDescription(description);
    if (descriptionError) newErrors.description = descriptionError;

    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors);
      return;
    }

    setErrors({});
    setSubmitting(true);

    try {
      if (mode === 'create') {
        const payload: ProjectCreate = {
          name: name.trim(),
          key: key.trim(),
          description: description.trim() || null,
        };
        await onSubmit(payload);
      } else {
        const payload: ProjectUpdate = {
          name: name.trim(),
          description: description.trim() || null,
          is_active: isActive,
        };
        await onSubmit(payload);
      }
    } catch (error) {
      setApiError(error instanceof Error ? error.message : 'An error occurred.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="project-form-card">
      <h2 className="form-title">
        {mode === 'create' ? 'Create Project' : 'Edit Project'}
      </h2>

      {apiError && <ErrorMessage message={apiError} onDismiss={() => setApiError('')} />}

      <form onSubmit={handleSubmit} noValidate>
        <div className="form-field">
          <label htmlFor="project-name">
            Name <span className="required-mark">*</span>
          </label>
          <input
            id="project-name"
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="My Project"
            disabled={submitting}
            className={errors.name ? 'input-error' : ''}
          />
          {errors.name && <span className="field-error">{errors.name}</span>}
        </div>

        <div className="form-field">
          <label htmlFor="project-key">
            Key <span className="required-mark">*</span>
          </label>
          <input
            id="project-key"
            type="text"
            value={key}
            onChange={(e) => setKey(e.target.value.toUpperCase())}
            placeholder="MYPROJ"
            disabled={submitting || mode === 'edit'}
            className={errors.key ? 'input-error' : ''}
          />
          {errors.key && <span className="field-error">{errors.key}</span>}
          {mode === 'edit' && (
            <span className="field-hint">Key cannot be changed after creation.</span>
          )}
          {mode === 'create' && (
            <span className="field-hint">
              2-10 characters, uppercase letters, digits, underscore. Must start with A-Z.
            </span>
          )}
        </div>

        <div className="form-field">
          <label htmlFor="project-description">Description</label>
          <textarea
            id="project-description"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Optional project description..."
            rows={4}
            disabled={submitting}
            className={errors.description ? 'input-error' : ''}
          />
          {errors.description && (
            <span className="field-error">{errors.description}</span>
          )}
        </div>

        {mode === 'edit' && (
          <div className="form-field form-field-checkbox">
            <label htmlFor="project-is-active">
              <input
                id="project-is-active"
                type="checkbox"
                checked={isActive}
                onChange={(e) => setIsActive(e.target.checked)}
                disabled={submitting}
              />
              Active
            </label>
          </div>
        )}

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