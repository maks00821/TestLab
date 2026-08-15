import { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { testCasesApi } from '../api/testCases';
import { projectsApi } from '../api/projects';
import { extractErrorMessage } from '../api/client';
import { useAuth } from '../auth/AuthContext';
import { Project } from '../types/project';
import { TestCase } from '../types/testCase';
import { ErrorMessage } from '../components/ErrorMessage';
import { Spinner } from '../components/Spinner';

function formatDateTime(isoString: string): string {
  const date = new Date(isoString);
  return date.toLocaleString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

export function TestCaseDetailsPage() {
  const navigate = useNavigate();
  const { id } = useParams<{ id: string }>();
  const { user } = useAuth();

  const testCaseId = id ? parseInt(id, 10) : null;

  const [testCase, setTestCase] = useState<TestCase | null>(null);
  const [project, setProject] = useState<Project | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [deleteError, setDeleteError] = useState('');

  const canEdit =
    user?.role === 'ADMIN' || user?.role === 'MANAGER' || user?.role === 'QA';

  useEffect(() => {
    if (!testCaseId) return;

    const loadData = async () => {
      setIsLoading(true);
      setError('');

      try {
        const tc = await testCasesApi.getById(testCaseId);
        setTestCase(tc);

        // Load project name
        try {
          const proj = await projectsApi.getById(tc.project_id);
          setProject(proj);
        } catch {
          // Project load failure is not critical
        }
      } catch (err) {
        setError(extractErrorMessage(err));
      } finally {
        setIsLoading(false);
      }
    };

    loadData();
  }, [testCaseId]);

  const handleDelete = async () => {
    if (!testCaseId || !testCase) return;

    const confirmed = window.confirm(
      `Are you sure you want to delete test case "${testCase.title}"?`
    );

    if (!confirmed) return;

    try {
      await testCasesApi.delete(testCaseId);
      navigate('/test-cases');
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
        <h1 className="page-title">Test Case Details</h1>
        <ErrorMessage message={error} />
        <button
          type="button"
          className="btn btn-secondary"
          onClick={() => navigate('/test-cases')}
        >
          Back to Test Cases
        </button>
      </div>
    );
  }

  if (!testCase) {
    return null;
  }

  return (
    <div className="page">
      <header className="page-header">
        <h1 className="page-title">{testCase.title}</h1>
        <button
          type="button"
          className="btn btn-secondary"
          onClick={() => navigate('/test-cases')}
        >
          Back to Test Cases
        </button>
      </header>

      {deleteError && (
        <ErrorMessage message={deleteError} onDismiss={() => setDeleteError('')} />
      )}

      <div className="details-card">
        <div className="details-row">
          <span className="details-label">ID</span>
          <span className="details-value">#{testCase.id}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Project</span>
          <span className="details-value">
            {project ? `${project.name} (${project.key})` : `Project #${testCase.project_id}`}
          </span>
        </div>
        <div className="details-row">
          <span className="details-label">Title</span>
          <span className="details-value">{testCase.title}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Description</span>
          <span className="details-value">{testCase.description || '—'}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Status</span>
          <span className="details-value">
            <span className={`status-badge tc-status-${testCase.status.toLowerCase()}`}>
              {testCase.status}
            </span>
          </span>
        </div>
        <div className="details-row">
          <span className="details-label">Priority</span>
          <span className="details-value">
            <span className={`priority-badge priority-${testCase.priority.toLowerCase()}`}>
              {testCase.priority}
            </span>
          </span>
        </div>
        <div className="details-row">
          <span className="details-label">Preconditions</span>
          <span className="details-value">{testCase.preconditions || '—'}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Expected Result</span>
          <span className="details-value">{testCase.expected_result}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Author</span>
          <span className="details-value">Author #{testCase.author_id}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Created</span>
          <span className="details-value">{formatDateTime(testCase.created_at)}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Updated</span>
          <span className="details-value">{formatDateTime(testCase.updated_at)}</span>
        </div>
      </div>

      {canEdit && (
        <div className="details-actions">
          <button
            type="button"
            className="btn btn-secondary"
            onClick={() => navigate(`/test-cases/${testCase.id}/edit`)}
          >
            Edit
          </button>
          <button type="button" className="btn btn-danger" onClick={handleDelete}>
            Delete
          </button>
        </div>
      )}
    </div>
  );
}