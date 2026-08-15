import { Project } from '../../types/project';
import { TestRun } from '../../types/testRun';
import { TestRunStatusBadge } from './TestRunStatusBadge';
import { Spinner } from '../Spinner';

interface TestRunTableProps {
  testRuns: TestRun[];
  projects: Project[];
  isLoading: boolean;
  canEdit: boolean;
  onView: (tr: TestRun) => void;
  onDelete: (tr: TestRun) => void;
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

export function TestRunTable({
  testRuns,
  projects,
  isLoading,
  canEdit,
  onView,
  onDelete,
}: TestRunTableProps) {
  if (isLoading) {
    return (
      <div className="table-loading">
        <Spinner />
        <span>Loading test runs...</span>
      </div>
    );
  }

  if (testRuns.length === 0) {
    return (
      <div className="empty-state">
        <p>No test runs found.</p>
      </div>
    );
  }

  return (
    <div className="table-wrapper">
      <table className="data-table">
        <thead>
          <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Project</th>
            <th>Status</th>
            <th>Created By</th>
            <th>Created</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {testRuns.map((tr) => (
            <tr key={tr.id}>
              <td>#{tr.id}</td>
              <td className="tr-name">{tr.name}</td>
              <td>{getProjectName(tr.project_id, projects)}</td>
              <td>
                <TestRunStatusBadge status={tr.status} />
              </td>
              <td>User #{tr.created_by}</td>
              <td>{formatDate(tr.created_at)}</td>
              <td>
                <div className="table-actions">
                  <button
                    type="button"
                    className="btn btn-secondary btn-sm"
                    onClick={() => onView(tr)}
                  >
                    View
                  </button>
                  {canEdit && (
                    <button
                      type="button"
                      className="btn btn-danger btn-sm"
                      onClick={() => onDelete(tr)}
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