import { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { projectsApi } from '../api/projects';
import { extractErrorMessage } from '../api/client';
import { useAuth } from '../auth/AuthContext';
import { Project } from '../types/project';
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

export function ProjectDetailsPage() {
  const navigate = useNavigate();
  const { id } = useParams<{ id: string }>();
  const { user } = useAuth();

  const projectId = id ? parseInt(id, 10) : null;

  const [project, setProject] = useState<Project | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [deleteError, setDeleteError] = useState('');

  const canEdit = user?.role === 'ADMIN' || user?.role === 'MANAGER';

  useEffect(() => {
    if (!projectId) return;

    const loadProject = async () => {
      setIsLoading(true);
      setError('');

      try {
        const data = await projectsApi.getById(projectId);
        setProject(data);
      } catch (err) {
        setError(extractErrorMessage(err));
      } finally {
        setIsLoading(false);
      }
    };

    loadProject();
  }, [projectId]);

  const handleDelete = async () => {
    if (!projectId || !project) return;

    const confirmed = window.confirm(
      `Are you sure you want to delete project "${project.name}"?`
    );

    if (!confirmed) return;

    try {
      await projectsApi.delete(projectId);
      navigate('/projects');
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
        <h1 className="page-title">Project Details</h1>
        <ErrorMessage message={error} />
        <button type="button" className="btn btn-secondary" onClick={() => navigate('/projects')}>
          Back to Projects
        </button>
      </div>
    );
  }

  if (!project) {
    return null;
  }

  return (
    <div className="page">
      <header className="page-header">
        <h1 className="page-title">{project.name}</h1>
        <button type="button" className="btn btn-secondary" onClick={() => navigate('/projects')}>
          Back to Projects
        </button>
      </header>

      {deleteError && <ErrorMessage message={deleteError} onDismiss={() => setDeleteError('')} />}

      <div className="details-card">
        <div className="details-row">
          <span className="details-label">Key</span>
          <span className="details-value">{project.key}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Name</span>
          <span className="details-value">{project.name}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Description</span>
          <span className="details-value">{project.description || '—'}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Status</span>
          <span className="details-value">
            <span
              className={`status-badge ${
                project.is_active ? 'status-active' : 'status-inactive'
              }`}
            >
              {project.is_active ? 'Active' : 'Inactive'}
            </span>
          </span>
        </div>
        <div className="details-row">
          <span className="details-label">Owner</span>
          <span className="details-value">Owner #{project.owner_id}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Created</span>
          <span className="details-value">{formatDateTime(project.created_at)}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Updated</span>
          <span className="details-value">{formatDateTime(project.updated_at)}</span>
        </div>
      </div>

      {canEdit && (
        <div className="details-actions">
          <button
            type="button"
            className="btn btn-secondary"
            onClick={() => navigate(`/projects/${project.id}/edit`)}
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