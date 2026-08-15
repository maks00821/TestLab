import { Project } from '../../types/project';
import { User } from '../../types/auth';
import { Bug } from '../../types/bug';
import { BugStatusBadge } from './BugStatusBadge';
import { BugSeverityBadge } from './BugSeverityBadge';
import { BugPriorityBadge } from './BugPriorityBadge';
import { Spinner } from '../Spinner';

interface BugTableProps {
  bugs: Bug[];
  projects: Project[];
  users: User[];
  isLoading: boolean;
  canEdit: boolean;
  canDelete: boolean;
  onView: (bug: Bug) => void;
  onEdit: (bug: Bug) => void;
  onDelete: (bug: Bug) => void;
}

function formatDate(isoString: string): string {
  const date = new Date(isoString);
  return date.toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  });
}

function getProjectName(projectId: number, projects: Project[]): string {
  const project = projects.find((p) => p.id === projectId);
  return project ? project.name : `Project #${projectId}`;
}

function getAssigneeName(assigneeId: number | null, users: User[]): string {
  if (!assigneeId) return '—';
  const user = users.find((u) => u.id === assigneeId);
  return user ? user.name : `User #${assigneeId}`;
}

export function BugTable({
  bugs,
  projects,
  users,
  isLoading,
  canEdit,
  canDelete,
  onView,
  onEdit,
  onDelete,
}: BugTableProps) {
  if (isLoading) {
    return (
      <div className="table-loading">
        <Spinner />
        <span>Loading bugs...</span>
      </div>
    );
  }

  if (bugs.length === 0) {
    return (
      <div className="empty-state">
        <p>No bugs found.</p>
      </div>
    );
  }

  return (
    <div className="table-wrapper">
      <table className="data-table">
        <thead>
          <tr>
            <th>ID</th>
            <th>Title</th>
            <th>Project</th>
            <th>Severity</th>
            <th>Priority</th>
            <th>Status</th>
            <th>Assignee</th>
            <th>Created</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {bugs.map((bug) => (
            <tr key={bug.id}>
              <td>#{bug.id}</td>
              <td className="bug-title">{bug.title}</td>
              <td>{getProjectName(bug.project_id, projects)}</td>
              <td>
                <BugSeverityBadge severity={bug.severity} />
              </td>
              <td>
                <BugPriorityBadge priority={bug.priority} />
              </td>
              <td>
                <BugStatusBadge status={bug.status} />
              </td>
              <td>{getAssigneeName(bug.assignee_id, users)}</td>
              <td>{formatDate(bug.created_at)}</td>
              <td>
                <div className="table-actions">
                  <button
                    type="button"
                    className="btn btn-secondary btn-sm"
                    onClick={() => onView(bug)}
                  >
                    View
                  </button>
                  {canEdit && (
                    <button
                      type="button"
                      className="btn btn-secondary btn-sm"
                      onClick={() => onEdit(bug)}
                    >
                      Edit
                    </button>
                  )}
                  {canDelete && (
                    <button
                      type="button"
                      className="btn btn-danger btn-sm"
                      onClick={() => onDelete(bug)}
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