import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { bugsApi } from '../api/bugs';
import { projectsApi } from '../api/projects';
import { usersApi } from '../api/users';
import { extractErrorMessage } from '../api/client';
import { useAuth } from '../auth/AuthContext';
import { Project } from '../types/project';
import { User } from '../types/auth';
import { Bug, BugPriority, BugSeverity, BugStatus } from '../types/bug';
import { BugFilters } from '../components/bugs/BugFilters';
import { BugTable } from '../components/bugs/BugTable';
import { ProjectPagination } from '../components/projects/ProjectPagination';
import { ErrorMessage } from '../components/ErrorMessage';

const PAGE_SIZE = 10;

export function BugsPage() {
  const navigate = useNavigate();
  const { user } = useAuth();

  const [bugs, setBugs] = useState<Bug[]>([]);
  const [projects, setProjects] = useState<Project[]>([]);
  const [users, setUsers] = useState<User[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  const [search, setSearch] = useState('');
  const [projectId, setProjectId] = useState<number | null>(null);
  const [status, setStatus] = useState<BugStatus | null>(null);
  const [severity, setSeverity] = useState<BugSeverity | null>(null);
  const [priority, setPriority] = useState<BugPriority | null>(null);
  const [assigneeId, setAssigneeId] = useState<number | null>(null);

  const [page, setPage] = useState(1);
  const [pages, setPages] = useState(0);
  const [total, setTotal] = useState(0);

  const canEdit =
    user?.role === 'ADMIN' || user?.role === 'MANAGER' || user?.role === 'QA';
  const canDelete = user?.role === 'ADMIN' || user?.role === 'MANAGER';

  // Load projects and users for filters and table display
  useEffect(() => {
    const loadData = async () => {
      try {
        const projectsResponse = await projectsApi.list({ page: 1, page_size: 100 });
        setProjects(projectsResponse.items);
      } catch {
        // Projects load failure is not critical
      }

      try {
        const usersResponse = await usersApi.list({ page: 1, page_size: 100 });
        setUsers(usersResponse.items);
      } catch {
        // Users API not available
        setUsers([]);
      }
    };
    loadData();
  }, []);

  // Load bugs when filters change
  useEffect(() => {
    const loadBugs = async () => {
      setIsLoading(true);
      setError('');

      try {
        const response = await bugsApi.list({
          page,
          page_size: PAGE_SIZE,
          search: search || undefined,
          project_id: projectId ?? undefined,
          status: status ?? undefined,
          severity: severity ?? undefined,
          priority: priority ?? undefined,
          assignee_id: assigneeId ?? undefined,
        });

        setBugs(response.items);
        setPages(response.pages);
        setTotal(response.total);
      } catch (err) {
        setError(extractErrorMessage(err));
        setBugs([]);
        setPages(0);
        setTotal(0);
      } finally {
        setIsLoading(false);
      }
    };

    loadBugs();
  }, [page, search, projectId, status, severity, priority, assigneeId]);

  const handleSearchChange = (value: string) => {
    setSearch(value);
    setPage(1);
  };

  const handleProjectChange = (value: number | null) => {
    setProjectId(value);
    setPage(1);
  };

  const handleStatusChange = (value: BugStatus | null) => {
    setStatus(value);
    setPage(1);
  };

  const handleSeverityChange = (value: BugSeverity | null) => {
    setSeverity(value);
    setPage(1);
  };

  const handlePriorityChange = (value: BugPriority | null) => {
    setPriority(value);
    setPage(1);
  };

  const handleAssigneeChange = (value: number | null) => {
    setAssigneeId(value);
    setPage(1);
  };

  const handleView = (bug: Bug) => {
    navigate(`/bugs/${bug.id}`);
  };

  const handleEdit = (bug: Bug) => {
    navigate(`/bugs/${bug.id}/edit`);
  };

  const handleDelete = async (bug: Bug) => {
    const confirmed = window.confirm(
      `Are you sure you want to delete bug "${bug.title}"?`
    );

    if (!confirmed) return;

    try {
      await bugsApi.delete(bug.id);
      // Refresh list after deletion
      const response = await bugsApi.list({
        page,
        page_size: PAGE_SIZE,
        search: search || undefined,
        project_id: projectId ?? undefined,
        status: status ?? undefined,
        severity: severity ?? undefined,
        priority: priority ?? undefined,
        assignee_id: assigneeId ?? undefined,
      });
      setBugs(response.items);
      setPages(response.pages);
      setTotal(response.total);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  return (
    <div className="page">
      <header className="page-header">
        <h1 className="page-title">Bugs</h1>
        {canEdit && (
          <button
            type="button"
            className="btn btn-primary"
            onClick={() => navigate('/bugs/new')}
          >
            Create Bug
          </button>
        )}
      </header>

      {error && <ErrorMessage message={error} onDismiss={() => setError('')} />}

      <BugFilters
        search={search}
        onSearchChange={handleSearchChange}
        projectId={projectId}
        onProjectChange={handleProjectChange}
        status={status}
        onStatusChange={handleStatusChange}
        severity={severity}
        onSeverityChange={handleSeverityChange}
        priority={priority}
        onPriorityChange={handlePriorityChange}
        assigneeId={assigneeId}
        onAssigneeChange={handleAssigneeChange}
        projects={projects}
        users={users}
      />

      <BugTable
        bugs={bugs}
        projects={projects}
        users={users}
        isLoading={isLoading}
        canEdit={canEdit}
        canDelete={canDelete}
        onView={handleView}
        onEdit={handleEdit}
        onDelete={handleDelete}
      />

      {!isLoading && bugs.length > 0 && (
        <ProjectPagination
          page={page}
          pages={pages}
          total={total}
          onPageChange={setPage}
        />
      )}
    </div>
  );
}