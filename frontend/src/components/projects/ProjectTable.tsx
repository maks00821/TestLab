import { Project } from '../../types/project';
import { Spinner } from '../Spinner';

interface ProjectTableProps {
  projects: Project[];
  isLoading: boolean;
  canEdit: boolean;
  onView: (project: Project) => void;
  onEdit: (project: Project) => void;
  onDelete: (project: Project) => void;
}

function formatDate(isoString: string): string {
  const date = new Date(isoString);
  return date.toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  });
}

export function ProjectTable({
  projects,
  isLoading,
  canEdit,
  onView,
  onEdit,
  onDelete,
}: ProjectTableProps) {
  if (isLoading) {
    return (
      <div className="table-loading">
        <Spinner />
        <span>Loading projects...</span>
      </div>
    );
  }

  if (projects.length === 0) {
    return (
      <div className="empty-state">
        <p>No projects found.</p>
      </div>
    );
  }

  return (
    <div className="table-wrapper">
      <table className="data-table">
        <thead>
          <tr>
            <th>Key</th>
            <th>Name</th>
            <th>Description</th>
            <th>Status</th>
            <th>Owner</th>
            <th>Created</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {projects.map((project) => (
            <tr key={project.id}>
              <td className="project-key">{project.key}</td>
              <td>{project.name}</td>
              <td className="project-description">
                {project.description || '—'}
              </td>
              <td>
                <span
                  className={`status-badge ${
                    project.is_active ? 'status-active' : 'status-inactive'
                  }`}
                >
                  {project.is_active ? 'Active' : 'Inactive'}
                </span>
              </td>
              <td>Owner #{project.owner_id}</td>
              <td>{formatDate(project.created_at)}</td>
              <td>
                <div className="table-actions">
                  <button
                    type="button"
                    className="btn btn-secondary btn-sm"
                    onClick={() => onView(project)}
                  >
                    View
                  </button>
                  {canEdit && (
                    <button
                      type="button"
                      className="btn btn-secondary btn-sm"
                      onClick={() => onEdit(project)}
                    >
                      Edit
                    </button>
                  )}
                  {canEdit && (
                    <button
                      type="button"
                      className="btn btn-danger btn-sm"
                      onClick={() => onDelete(project)}
                    >
                      Delete
                    </button>
                  )}
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}