import { FormEvent, useState } from 'react';
import { Project } from '../../types/project';
import { TestRunCreate } from '../../types/testRun';
import { ErrorMessage } from '../ErrorMessage';
import { Spinner } from '../Spinner';

interface TestRunFormProps {
  projects: Project[];
  onSubmit: (data: TestRunCreate) => Promise<void>;
  onCancel: () => void;
}

interface FormErrors {
  project_id?: string;
  name?: string;
  description?: string;
}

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

export function TestRunForm({ projects, onSubmit, onCancel }: TestRunFormProps) {
  const [projectId, setProjectId] = useState<number | ''>('');
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');

  const [errors, setErrors] = useState<FormErrors>({});
  const [apiError, setApiError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setApiError('');

    const newErrors: FormErrors = {};

    if (!projectId) {
      newErrors.project_id = 'Project is required.';
    }

    const nameError = validateName(name);
    if (nameError) newErrors.name = nameError;

    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors);
      return;
    }

    setErrors({});
    setSubmitting(true);

    try {
      const payload: TestRunCreate = {
        project_id: Number(projectId),
        name: name.trim(),
        description: description.trim() || null,
      };
      await onSubmit(payload);
    } catch (error) {
      setApiError(error instanceof Error ? error.message : 'An error occurred.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="test-run-form-card">
      <h2 className="form-title">Create Test Run</h2>

      {apiError && <ErrorMessage message={apiError} onDismiss={() => setApiError('')} />}

      <form onSubmit={handleSubmit} noValidate>
        <div className="form-field">
          <label htmlFor="tr-project">
            Project <span className="required-mark">*</span>
          </label>
          <select
            id="tr-project"
            value={projectId}
            onChange={(e) => setProjectId(e.target.value ? Number(e.target.value) : '')}
            disabled={submitting}
            className={errors.project_id ? 'input-error' : ''}
          >
            <option value="">Select a project...</option>
            {projects.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name} ({p.key})
              </option>
            ))}
          </select>
          {errors.project_id && (
            <span className="field-error">{errors.project_id}</span>
          )}
        </div>

        <div className="form-field">
          <label htmlFor="tr-name">
            Name <span className="required-mark">*</span>
          </label>
          <input
            id="tr-name"
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Test run name"
            disabled={submitting}
            className={errors.name ? 'input-error' : ''}
          />
          {errors.name && <span className="field-error">{errors.name}</span>}
        </div>

        <div className="form-field">
          <label htmlFor="tr-description">Description</label>
          <textarea
            id="tr-description"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Optional description..."
            rows={3}
            disabled={submitting}
          />
        </div>

        <div className="form-actions">
          <button type="submit" className="btn btn-primary" disabled={submitting}>
            {submitting ? <Spinner /> : 'Create'}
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