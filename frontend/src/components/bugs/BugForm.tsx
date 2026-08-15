import { FormEvent, useEffect, useState } from 'react';
import { Project } from '../../types/project';
import { TestCase } from '../../types/testCase';
import { TestRun } from '../../types/testRun';
import { User } from '../../types/auth';
import {
  Bug,
  BugCreate,
  BugPriority,
  BugSeverity,
  BugUpdate,
  BUG_PRIORITIES,
  BUG_SEVERITIES,
} from '../../types/bug';
import { testCasesApi } from '../../api/testCases';
import { testRunsApi } from '../../api/testRuns';
import { ErrorMessage } from '../ErrorMessage';
import { Spinner } from '../Spinner';

interface BugFormProps {
  mode: 'create' | 'edit';
  initialData?: Bug;
  projects: Project[];
  users: User[];
  onSubmit: (data: BugCreate | BugUpdate) => Promise<void>;
  onCancel: () => void;
}

interface FormErrors {
  project_id?: string;
  title?: string;
  description?: string;
  priority?: string;
  severity?: string;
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

function validateDescription(description: string): string | undefined {
  if (description.length > 5000) {
    return 'Description must not exceed 5000 characters.';
  }
  return undefined;
}

export function BugForm({
  mode,
  initialData,
  projects,
  users,
  onSubmit,
  onCancel,
}: BugFormProps) {
  const [projectId, setProjectId] = useState<number | ''>(
    initialData?.project_id ?? ''
  );
  const [title, setTitle] = useState(initialData?.title ?? '');
  const [description, setDescription] = useState(initialData?.description ?? '');
  const [testCaseId, setTestCaseId] = useState<number | ''>(
    initialData?.test_case_id ?? ''
  );
  const [testRunId, setTestRunId] = useState<number | ''>(
    initialData?.test_run_id ?? ''
  );
  const [assigneeId, setAssigneeId] = useState<number | ''>(
    initialData?.assignee_id ?? ''
  );
  const [priority, setPriority] = useState<BugPriority>(
    initialData?.priority ?? 'MEDIUM'
  );
  const [severity, setSeverity] = useState<BugSeverity>(
    initialData?.severity ?? 'MINOR'
  );

  const [testCases, setTestCases] = useState<TestCase[]>([]);
  const [testRuns, setTestRuns] = useState<TestRun[]>([]);

  const [errors, setErrors] = useState<FormErrors>({});
  const [apiError, setApiError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  // Load test cases and test runs for selected project
  useEffect(() => {
    const loadRelated = async () => {
      if (!projectId) {
        setTestCases([]);
        setTestRuns([]);
        return;
      }

      try {
        const [tcResponse, trResponse] = await Promise.all([
          testCasesApi.list({ project_id: Number(projectId), page: 1, page_size: 100 }),
          testRunsApi.list({ project_id: Number(projectId), page: 1, page_size: 100 }),
        ]);
        setTestCases(tcResponse.items);
        setTestRuns(trResponse.items);
      } catch {
        setTestCases([]);
        setTestRuns([]);
      }
    };

    loadRelated();
  }, [projectId]);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setApiError('');

    const newErrors: FormErrors = {};

    if (mode === 'create' && !projectId) {
      newErrors.project_id = 'Project is required.';
    }

    const titleError = validateTitle(title);
    if (titleError) newErrors.title = titleError;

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
        const payload: BugCreate = {
          project_id: Number(projectId),
          title: title.trim(),
          description: description.trim() || null,
          test_case_id: testCaseId ? Number(testCaseId) : null,
          test_run_id: testRunId ? Number(testRunId) : null,
          assignee_id: assigneeId ? Number(assigneeId) : null,
          priority,
          severity,
        };
        await onSubmit(payload);
      } else {
        const payload: BugUpdate = {
          title: title.trim(),
          description: description.trim() || null,
          assignee_id: assigneeId ? Number(assigneeId) : null,
          priority,
          severity,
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
    <div className="bug-form-card">
      <h2 className="form-title">{mode === 'create' ? 'Create Bug' : 'Edit Bug'}</h2>

      {apiError && <ErrorMessage message={apiError} onDismiss={() => setApiError('')} />}

      <form onSubmit={handleSubmit} noValidate>
        {mode === 'create' && (
          <div className="form-field">
            <label htmlFor="bug-project">
              Project <span className="required-mark">*</span>
            </label>
            <select
              id="bug-project"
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
          <label htmlFor="bug-title">
            Title <span className="required-mark">*</span>
          </label>
          <input
            id="bug-title"
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Bug title"
            disabled={submitting}
            className={errors.title ? 'input-error' : ''}
          />
          {errors.title && <span className="field-error">{errors.title}</span>}
        </div>

        <div className="form-field">
          <label htmlFor="bug-description">Description</label>
          <textarea
            id="bug-description"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Optional description..."
            rows={4}
            disabled={submitting}
            className={errors.description ? 'input-error' : ''}
          />
          {errors.description && (
            <span className="field-error">{errors.description}</span>
          )}
        </div>

        {mode === 'create' && (
          <>
            <div className="form-row">
              <div className="form-field">
                <label htmlFor="bug-test-case">Test Case (optional)</label>
                <select
                  id="bug-test-case"
                  value={testCaseId}
                  onChange={(e) =>
                    setTestCaseId(e.target.value ? Number(e.target.value) : '')
                  }
                  disabled={submitting || !projectId}
                >
                  <option value="">None</option>
                  {testCases.map((tc) => (
                    <option key={tc.id} value={tc.id}>
                      {tc.title}
                    </option>
                  ))}
                </select>
              </div>

              <div className="form-field">
                <label htmlFor="bug-test-run">Test Run (optional)</label>
                <select
                  id="bug-test-run"
                  value={testRunId}
                  onChange={(e) =>
                    setTestRunId(e.target.value ? Number(e.target.value) : '')
                  }
                  disabled={submitting || !projectId}
                >
                  <option value="">None</option>
                  {testRuns.map((tr) => (
                    <option key={tr.id} value={tr.id}>
                      {tr.name}
                    </option>
                  ))}
                </select>
              </div>
            </div>
          </>
        )}

        <div className="form-row">
          <div className="form-field">
            <label htmlFor="bug-priority">
              Priority <span className="required-mark">*</span>
            </label>
            <select
              id="bug-priority"
              value={priority}
              onChange={(e) => setPriority(e.target.value as BugPriority)}
              disabled={submitting}
            >
              {BUG_PRIORITIES.map((p) => (
                <option key={p} value={p}>
                  {p}
                </option>
              ))}
            </select>
          </div>

          <div className="form-field">
            <label htmlFor="bug-severity">
              Severity <span className="required-mark">*</span>
            </label>
            <select
              id="bug-severity"
              value={severity}
              onChange={(e) => setSeverity(e.target.value as BugSeverity)}
              disabled={submitting}
            >
              {BUG_SEVERITIES.map((s) => (
                <option key={s} value={s}>
                  {s}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="form-field">
          <label htmlFor="bug-assignee">Assignee (optional)</label>
          <select
            id="bug-assignee"
            value={assigneeId}
            onChange={(e) =>
              setAssigneeId(e.target.value ? Number(e.target.value) : '')
            }
            disabled={submitting}
          >
            <option value="">Unassigned</option>
            {users.map((u) => (
              <option key={u.id} value={u.id}>
                {u.name} ({u.email})
              </option>
            ))}
          </select>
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