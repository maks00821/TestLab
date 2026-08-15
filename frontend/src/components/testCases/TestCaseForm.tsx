import { FormEvent, useState } from 'react';
import { Project } from '../../types/project';
import {
  TestCase,
  TestCaseCreate,
  TestCasePriority,
  TestCaseStatus,
  TestCaseUpdate,
  TEST_CASE_PRIORITIES,
  TEST_CASE_STATUSES,
} from '../../types/testCase';
import { ErrorMessage } from '../ErrorMessage';
import { Spinner } from '../Spinner';

interface TestCaseFormProps {
  mode: 'create' | 'edit';
  initialData?: TestCase;
  projects: Project[];
  onSubmit: (data: TestCaseCreate | TestCaseUpdate) => Promise<void>;
  onCancel: () => void;
}

interface FormErrors {
  project_id?: string;
  title?: string;
  description?: string;
  priority?: string;
  status?: string;
  preconditions?: string;
  expected_result?: string;
}

function validateTitle(title: string): string | undefined {
  const trimmed = title.trim();
  if (!trimmed) {
    return 'Title is required and cannot contain only spaces.';
  }
  if (trimmed.length > 200) {
    return 'Title must be between 1 and 200 characters.';
  }
  return undefined;
}

function validateExpectedResult(expectedResult: string): string | undefined {
  const trimmed = expectedResult.trim();
  if (!trimmed) {
    return 'Expected result is required and cannot contain only spaces.';
  }
  return undefined;
}

export function TestCaseForm({
  mode,
  initialData,
  projects,
  onSubmit,
  onCancel,
}: TestCaseFormProps) {
  const [projectId, setProjectId] = useState<number | ''>(
    initialData?.project_id ?? ''
  );
  const [title, setTitle] = useState(initialData?.title ?? '');
  const [description, setDescription] = useState(initialData?.description ?? '');
  const [priority, setPriority] = useState<TestCasePriority>(
    initialData?.priority ?? 'MEDIUM'
  );
  const [status, setStatus] = useState<TestCaseStatus>(
    initialData?.status ?? 'DRAFT'
  );
  const [preconditions, setPreconditions] = useState(
    initialData?.preconditions ?? ''
  );
  const [expectedResult, setExpectedResult] = useState(
    initialData?.expected_result ?? ''
  );

  const [errors, setErrors] = useState<FormErrors>({});
  const [apiError, setApiError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setApiError('');

    const newErrors: FormErrors = {};

    if (mode === 'create' && !projectId) {
      newErrors.project_id = 'Project is required.';
    }

    const titleError = validateTitle(title);
    if (titleError) newErrors.title = titleError;

    const expectedError = validateExpectedResult(expectedResult);
    if (expectedError) newErrors.expected_result = expectedError;

    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors);
      return;
    }

    setErrors({});
    setSubmitting(true);

    try {
      if (mode === 'create') {
        const payload: TestCaseCreate = {
          project_id: Number(projectId),
          title: title.trim(),
          description: description.trim() || null,
          priority,
          status,
          preconditions: preconditions.trim() || null,
          expected_result: expectedResult.trim(),
        };
        await onSubmit(payload);
      } else {
        const payload: TestCaseUpdate = {
          title: title.trim(),
          description: description.trim() || null,
          priority,
          status,
          preconditions: preconditions.trim() || null,
          expected_result: expectedResult.trim(),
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
    <div className="test-case-form-card">
      <h2 className="form-title">
        {mode === 'create' ? 'Create Test Case' : 'Edit Test Case'}
      </h2>

      {apiError && <ErrorMessage message={apiError} onDismiss={() => setApiError('')} />}

      <form onSubmit={handleSubmit} noValidate>
        {mode === 'create' && (
          <div className="form-field">
            <label htmlFor="tc-project">
              Project <span className="required-mark">*</span>
            </label>
            <select
              id="tc-project"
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
        )}

        {mode === 'edit' && initialData && (
          <div className="form-field">
            <label>Project</label>
            <input
              type="text"
              value={
                projects.find((p) => p.id === initialData.project_id)?.name ??
                `Project #${initialData.project_id}`
              }
              disabled
            />
            <span className="field-hint">Project cannot be changed after creation.</span>
          </div>
        )}

        <div className="form-field">
          <label htmlFor="tc-title">
            Title <span className="required-mark">*</span>
          </label>
          <input
            id="tc-title"
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Test case title"
            disabled={submitting}
            className={errors.title ? 'input-error' : ''}
          />
          {errors.title && <span className="field-error">{errors.title}</span>}
        </div>

        <div className="form-field">
          <label htmlFor="tc-description">Description</label>
          <textarea
            id="tc-description"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Optional description..."
            rows={3}
            disabled={submitting}
          />
        </div>

        <div className="form-row">
          <div className="form-field">
            <label htmlFor="tc-priority">
              Priority <span className="required-mark">*</span>
            </label>
            <select
              id="tc-priority"
              value={priority}
              onChange={(e) => setPriority(e.target.value as TestCasePriority)}
              disabled={submitting}
            >
              {TEST_CASE_PRIORITIES.map((p) => (
                <option key={p} value={p}>
                  {p}
                </option>
              ))}
            </select>
          </div>

          <div className="form-field">
            <label htmlFor="tc-status">
              Status <span className="required-mark">*</span>
            </label>
            <select
              id="tc-status"
              value={status}
              onChange={(e) => setStatus(e.target.value as TestCaseStatus)}
              disabled={submitting}
            >
              {TEST_CASE_STATUSES.map((s) => (
                <option key={s} value={s}>
                  {s}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="form-field">
          <label htmlFor="tc-preconditions">Preconditions</label>
          <textarea
            id="tc-preconditions"
            value={preconditions}
            onChange={(e) => setPreconditions(e.target.value)}
            placeholder="Optional preconditions..."
            rows={3}
            disabled={submitting}
          />
        </div>

        <div className="form-field">
          <label htmlFor="tc-expected-result">
            Expected Result <span className="required-mark">*</span>
          </label>
          <textarea
            id="tc-expected-result"
            value={expectedResult}
            onChange={(e) => setExpectedResult(e.target.value)}
            placeholder="Expected result..."
            rows={3}
            disabled={submitting}
            className={errors.expected_result ? 'input-error' : ''}
          />
          {errors.expected_result && (
            <span className="field-error">{errors.expected_result}</span>
          )}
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