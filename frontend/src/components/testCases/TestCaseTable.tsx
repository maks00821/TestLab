import { Project } from '../../types/project';
import { TestCase } from '../../types/testCase';
import { Spinner } from '../Spinner';

interface TestCaseTableProps {
  testCases: TestCase[];
  projects: Project[];
  isLoading: boolean;
  canEdit: boolean;
  onView: (tc: TestCase) => void;
  onEdit: (tc: TestCase) => void;
  onDelete: (tc: TestCase) => void;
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

export function TestCaseTable({
  testCases,
  projects,
  isLoading,
  canEdit,
  onView,
  onEdit,
  onDelete,
}: TestCaseTableProps) {
  if (isLoading) {
    return (
      <div className="table-loading">
        <Spinner />
        <span>Loading test cases...</span>
      </div>
    );
  }

  if (testCases.length === 0) {
    return (
      <div className="empty-state">
        <p>No test cases found.</p>
      </div>
    );
  }

  return (
    <div className="table-wrapper">
      <table className="data-table">
        <thead>
          <tr>
            <th>Title</th>
            <th>Project</th>
            <th>Status</th>
            <th>Priority</th>
            <th>Author</th>
            <th>Created</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {testCases.map((tc) => (
            <tr key={tc.id}>
              <td className="tc-title">{tc.title}</td>
              <td>{getProjectName(tc.project_id, projects)}</td>
              <td>
                <span className={`status-badge tc-status-${tc.status.toLowerCase()}`}>
                  {tc.status}
                </span>
              </td>
              <td>
                <span className={`priority-badge priority-${tc.priority.toLowerCase()}`}>
                  {tc.priority}
                </span>
              </td>
              <td>Author #{tc.author_id}</td>
              <td>{formatDate(tc.created_at)}</td>
              <td>
                <div className="table-actions">
                  <button
                    type="button"
                    className="btn btn-secondary btn-sm"
                    onClick={() => onView(tc)}
                  >
                    View
                  </button>
                  {canEdit && (
                    <button
                      type="button"
                      className="btn btn-secondary btn-sm"
                      onClick={() => onEdit(tc)}
                    >
                      Edit
                    </button>
                  )}
                  {canEdit && (
                    <button
                      type="button"
                      className="btn btn-danger btn-sm"
                      onClick={() => onDelete(tc)}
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