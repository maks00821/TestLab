import { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { testRunsApi } from '../api/testRuns';
import { projectsApi } from '../api/projects';
import { extractErrorMessage } from '../api/client';
import { useAuth } from '../auth/AuthContext';
import { Project } from '../types/project';
import { TestRun, TestRunStatus } from '../types/testRun';
import { TestRunStatusBadge } from '../components/testRuns/TestRunStatusBadge';
import { TestRunResults } from '../components/testRuns/TestRunResults';
import { ErrorMessage } from '../components/ErrorMessage';
import { Spinner } from '../components/Spinner';

// Status transitions from backend Phase 3.3
const ALLOWED_TRANSITIONS: Record<TestRunStatus, TestRunStatus[]> = {
  CREATED: ['RUNNING', 'CANCELLED'],
  RUNNING: ['COMPLETED', 'FAILED', 'CANCELLED'],
  COMPLETED: [],
  FAILED: [],
  CANCELLED: [],
};

function formatDateTime(isoString: string | null): string {
  if (!isoString) return '—';
  const date = new Date(isoString);
  return date.toLocaleString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

export function TestRunDetailsPage() {
  const navigate = useNavigate();
  const { id } = useParams<{ id: string }>();
  const { user } = useAuth();

  const testRunId = id ? parseInt(id, 10) : null;

  const [testRun, setTestRun] = useState<TestRun | null>(null);
  const [project, setProject] = useState<Project | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [statusError, setStatusError] = useState('');
  const [deleteError, setDeleteError] = useState('');
  const [statusChanging, setStatusChanging] = useState(false);

  const canManage = user?.role === 'ADMIN' || user?.role === 'MANAGER';
  const canEditResults =
    canManage || user?.role === 'QA';
  const canDeleteResults = canManage;

  const loadTestRun = async () => {
    if (!testRunId) return;

    try {
      const tr = await testRunsApi.getById(testRunId);
      setTestRun(tr);

      try {
        const proj = await projectsApi.getById(tr.project_id);
        setProject(proj);
      } catch {
        // Project load failure is not critical
      }
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  useEffect(() => {
    const init = async () => {
      setIsLoading(true);
      setError('');
      await loadTestRun();
      setIsLoading(false);
    };

    init();
  }, [testRunId]);

  const handleStatusChange = async (newStatus: TestRunStatus) => {
    if (!testRunId) return;

    setStatusChanging(true);
    setStatusError('');

    try {
      await testRunsApi.update(testRunId, { status: newStatus });
      await loadTestRun();
    } catch (err) {
      setStatusError(extractErrorMessage(err));
    } finally {
      setStatusChanging(false);
    }
  };

  const handleDelete = async () => {
    if (!testRunId || !testRun) return;

    const confirmed = window.confirm(
      `Are you sure you want to delete test run "${testRun.name}"?`
    );

    if (!confirmed) return;

    try {
      await testRunsApi.delete(testRunId);
      navigate('/test-runs');
    } catch (err) {
      setDeleteError(extractErrorMessage(err));
    }
  };

  if (isLoading) {
    return (
      <div className="full-page-loader">
        <Spinner />
      </div>
    );
  }

  if (error) {
    return (
      <div className="page">
        <h1 className="page-title">Test Run Details</h1>
        <ErrorMessage message={error} />
        <button
          type="button"
          className="btn btn-secondary"
          onClick={() => navigate('/test-runs')}
        >
          Back to Test Runs
        </button>
      </div>
    );
  }

  if (!testRun) {
    return null;
  }

  const availableTransitions = ALLOWED_TRANSITIONS[testRun.status] ?? [];

  return (
    <div className="page">
      <header className="page-header">
        <h1 className="page-title">{testRun.name}</h1>
        <button
          type="button"
          className="btn btn-secondary"
          onClick={() => navigate('/test-runs')}
        >
          Back to Test Runs
        </button>
      </header>

      {statusError && (
        <ErrorMessage message={statusError} onDismiss={() => setStatusError('')} />
      )}
      {deleteError && (
        <ErrorMessage message={deleteError} onDismiss={() => setDeleteError('')} />
      )}

      <div className="details-card">
        <div className="details-row">
          <span className="details-label">ID</span>
          <span className="details-value">#{testRun.id}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Project</span>
          <span className="details-value">
            {project
              ? `${project.name} (${project.key})`
              : `Project #${testRun.project_id}`}
          </span>
        </div>
        <div className="details-row">
          <span className="details-label">Name</span>
          <span className="details-value">{testRun.name}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Description</span>
          <span className="details-value">{testRun.description || '—'}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Status</span>
          <span className="details-value">
            <TestRunStatusBadge status={testRun.status} />
          </span>
        </div>
        <div className="details-row">
          <span className="details-label">Started At</span>
          <span className="details-value">{formatDateTime(testRun.started_at)}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Finished At</span>
          <span className="details-value">{formatDateTime(testRun.finished_at)}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Created By</span>
          <span className="details-value">User #{testRun.created_by}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Created</span>
          <span className="details-value">{formatDateTime(testRun.created_at)}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Updated</span>
          <span className="details-value">{formatDateTime(testRun.updated_at)}</span>
        </div>
      </div>

      {canManage && availableTransitions.length > 0 && (
        <div className="status-actions">
          <span className="status-actions-label">Change status:</span>
          {availableTransitions.map((newStatus) => (
            <button
              key={newStatus}
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={() => handleStatusChange(newStatus)}
              disabled={statusChanging}
            >
              → {newStatus}
            </button>
          ))}
        </div>
      )}

      {canManage && (
        <div className="details-actions">
          <button type="button" className="btn btn-danger" onClick={handleDelete}>
            Delete Test Run
          </button>
        </div>
      )}

      <TestRunResults
        testRunId={testRun.id}
        projectId={testRun.project_id}
        canEdit={canEditResults}
        canDelete={canDeleteResults}
      />
    </div>
  );
}