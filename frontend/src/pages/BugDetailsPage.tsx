import { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { bugsApi } from '../api/bugs';
import { projectsApi } from '../api/projects';
import { usersApi } from '../api/users';
import { extractErrorMessage } from '../api/client';
import { useAuth } from '../auth/AuthContext';
import { Project } from '../types/project';
import { User } from '../types/auth';
import { Bug, BugStatus } from '../types/bug';
import { BugStatusBadge } from '../components/bugs/BugStatusBadge';
import { BugSeverityBadge } from '../components/bugs/BugSeverityBadge';
import { BugPriorityBadge } from '../components/bugs/BugPriorityBadge';
import { ErrorMessage } from '../components/ErrorMessage';
import { Spinner } from '../components/Spinner';

// Status transitions from backend Phase 3.4
const ALLOWED_TRANSITIONS: Record<BugStatus, BugStatus[]> = {
  OPEN: ['IN_PROGRESS', 'RESOLVED'],
  IN_PROGRESS: ['RESOLVED', 'OPEN'],
  RESOLVED: ['CLOSED', 'REOPENED'],
  CLOSED: ['REOPENED'],
  REOPENED: ['IN_PROGRESS', 'RESOLVED'],
};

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

export function BugDetailsPage() {
  const navigate = useNavigate();
  const { id } = useParams<{ id: string }>();
  const { user } = useAuth();

  const bugId = id ? parseInt(id, 10) : null;

  const [bug, setBug] = useState<Bug | null>(null);
  const [project, setProject] = useState<Project | null>(null);
  const [users, setUsers] = useState<User[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [statusError, setStatusError] = useState('');
  const [assigneeError, setAssigneeError] = useState('');
  const [deleteError, setDeleteError] = useState('');
  const [statusChanging, setStatusChanging] = useState(false);
  const [assigneeChanging, setAssigneeChanging] = useState(false);

  const canEdit =
    user?.role === 'ADMIN' || user?.role === 'MANAGER' || user?.role === 'QA';
  const canDelete = user?.role === 'ADMIN' || user?.role === 'MANAGER';

  const loadBug = async () => {
    if (!bugId) return;

    try {
      const loadedBug = await bugsApi.getById(bugId);
      setBug(loadedBug);

      // Load project name
      try {
        const proj = await projectsApi.getById(loadedBug.project_id);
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

      await loadBug();

      // Load users for assignee display and change (optional)
      try {
        const usersResponse = await usersApi.list({ page: 1, page_size: 100 });
        setUsers(usersResponse.items);
      } catch {
        // Users API not available, use empty list
        setUsers([]);
      }

      setIsLoading(false);
    };

    init();
  }, [bugId]);

  const handleStatusChange = async (newStatus: BugStatus) => {
    if (!bugId) return;

    setStatusChanging(true);
    setStatusError('');

    try {
      await bugsApi.updateStatus(bugId, { status: newStatus });
      await loadBug();
    } catch (err) {
      setStatusError(extractErrorMessage(err));
    } finally {
      setStatusChanging(false);
    }
  };

  const handleAssigneeChange = async (newAssigneeId: number | null) => {
    if (!bugId) return;

    setAssigneeChanging(true);
    setAssigneeError('');

    try {
      await bugsApi.updateAssignee(bugId, { assignee_id: newAssigneeId });
      await loadBug();
    } catch (err) {
      setAssigneeError(extractErrorMessage(err));
    } finally {
      setAssigneeChanging(false);
    }
  };

  const handleDelete = async () => {
    if (!bugId || !bug) return;

    const confirmed = window.confirm(
      `Are you sure you want to delete bug "${bug.title}"?`
    );

    if (!confirmed) return;

    try {
      await bugsApi.delete(bugId);
      navigate('/bugs');
    } catch (err) {
      setDeleteError(extractErrorMessage(err));
    }
  };

  const getUserName = (userId: number | null): string => {
    if (!userId) return '—';
    const u = users.find((usr) => usr.id === userId);
    return u ? u.name : `User #${userId}`;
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
        <h1 className="page-title">Bug Details</h1>
        <ErrorMessage message={error} />
        <button
          type="button"
          className="btn btn-secondary"
          onClick={() => navigate('/bugs')}
        >
          Back to Bugs
        </button>
      </div>
    );
  }

  if (!bug) {
    return null;
  }

  const availableTransitions = ALLOWED_TRANSITIONS[bug.status] ?? [];

  return (
    <div className="page">
      <header className="page-header">
        <h1 className="page-title">{bug.title}</h1>
        <button
          type="button"
          className="btn btn-secondary"
          onClick={() => navigate('/bugs')}
        >
          Back to Bugs
        </button>
      </header>

      {statusError && (
        <ErrorMessage message={statusError} onDismiss={() => setStatusError('')} />
      )}
      {assigneeError && (
        <ErrorMessage message={assigneeError} onDismiss={() => setAssigneeError('')} />
      )}
      {deleteError && (
        <ErrorMessage message={deleteError} onDismiss={() => setDeleteError('')} />
      )}

      <div className="details-card">
        <div className="details-row">
          <span className="details-label">ID</span>
          <span className="details-value">#{bug.id}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Title</span>
          <span className="details-value">{bug.title}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Description</span>
          <span className="details-value">{bug.description || '—'}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Project</span>
          <span className="details-value">
            {project
              ? `${project.name} (${project.key})`
              : `Project #${bug.project_id}`}
          </span>
        </div>
        <div className="details-row">
          <span className="details-label">Test Case</span>
          <span className="details-value">
            {bug.test_case_id ? `Test Case #${bug.test_case_id}` : '—'}
          </span>
        </div>
        <div className="details-row">
          <span className="details-label">Test Run</span>
          <span className="details-value">
            {bug.test_run_id ? `Test Run #${bug.test_run_id}` : '—'}
          </span>
        </div>
        <div className="details-row">
          <span className="details-label">Status</span>
          <span className="details-value">
            <BugStatusBadge status={bug.status} />
          </span>
        </div>
        <div className="details-row">
          <span className="details-label">Severity</span>
          <span className="details-value">
            <BugSeverityBadge severity={bug.severity} />
          </span>
        </div>
        <div className="details-row">
          <span className="details-label">Priority</span>
          <span className="details-value">
            <BugPriorityBadge priority={bug.priority} />
          </span>
        </div>
        <div className="details-row">
          <span className="details-label">Reporter</span>
          <span className="details-value">{getUserName(bug.reporter_id)}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Assignee</span>
          <span className="details-value">{getUserName(bug.assignee_id)}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Created</span>
          <span className="details-value">{formatDateTime(bug.created_at)}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Updated</span>
          <span className="details-value">{formatDateTime(bug.updated_at)}</span>
        </div>
      </div>

      {canEdit && availableTransitions.length > 0 && (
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

      {canEdit && (
        <div className="assignee-actions">
          <label htmlFor="change-assignee" className="status-actions-label">
            Change assignee:
          </label>
          <select
            id="change-assignee"
            value={bug.assignee_id ?? ''}
            onChange={(e) =>
              handleAssigneeChange(e.target.value ? Number(e.target.value) : null)
            }
            disabled={assigneeChanging}
          >
            <option value="">Unassigned</option>
            {users.map((u) => (
              <option key={u.id} value={u.id}>
                {u.name} ({u.email})
              </option>
            ))}
          </select>
        </div>
      )}

      {canEdit && (
        <div className="details-actions">
          <button
            type="button"
            className="btn btn-secondary"
            onClick={() => navigate(`/bugs/${bug.id}/edit`)}
          >
            Edit
          </button>
          {canDelete && (
            <button type="button" className="btn btn-danger" onClick={handleDelete}>
              Delete
            </button>
          )}
        </div>
      )}
    </div>
  );
}