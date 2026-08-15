import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { testRunsApi } from '../api/testRuns';
import { projectsApi } from '../api/projects';
import { extractErrorMessage } from '../api/client';
import { useAuth } from '../auth/AuthContext';
import { Project } from '../types/project';
import { TestRun, TestRunStatus } from '../types/testRun';
import { TestRunFilters } from '../components/testRuns/TestRunFilters';
import { TestRunTable } from '../components/testRuns/TestRunTable';
import { ProjectPagination } from '../components/projects/ProjectPagination';
import { ErrorMessage } from '../components/ErrorMessage';

const PAGE_SIZE = 10;

export function TestRunsPage() {
  const navigate = useNavigate();
  const { user } = useAuth();

  const [testRuns, setTestRuns] = useState<TestRun[]>([]);
  const [projects, setProjects] = useState<Project[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  const [search, setSearch] = useState('');
  const [projectId, setProjectId] = useState<number | null>(null);
  const [status, setStatus] = useState<TestRunStatus | null>(null);

  const [page, setPage] = useState(1);
  const [pages, setPages] = useState(0);
  const [total, setTotal] = useState(0);

  const canManage = user?.role === 'ADMIN' || user?.role === 'MANAGER';

  // Load projects for filter and table display
  useEffect(() => {
    const loadProjects = async () => {
      try {
        const response = await projectsApi.list({ page: 1, page_size: 100 });
        setProjects(response.items);
      } catch {
        // Projects load failure is not critical for this page
      }
    };
    loadProjects();
  }, []);

  // Load test runs when filters change
  useEffect(() => {
    const loadTestRuns = async () => {
      setIsLoading(true);
      setError('');

      try {
        const response = await testRunsApi.list({
          page,
          page_size: PAGE_SIZE,
          search: search || undefined,
          project_id: projectId ?? undefined,
          status: status ?? undefined,
        });

        setTestRuns(response.items);
        setPages(response.pages);
        setTotal(response.total);
      } catch (err) {
        setError(extractErrorMessage(err));
        setTestRuns([]);
        setPages(0);
        setTotal(0);
      } finally {
        setIsLoading(false);
      }
    };

    loadTestRuns();
  }, [page, search, projectId, status]);

  const handleSearchChange = (value: string) => {
    setSearch(value);
    setPage(1);
  };

  const handleProjectChange = (value: number | null) => {
    setProjectId(value);
    setPage(1);
  };

  const handleStatusChange = (value: TestRunStatus | null) => {
    setStatus(value);
    setPage(1);
  };

  const handleView = (tr: TestRun) => {
    navigate(`/test-runs/${tr.id}`);
  };

  const handleDelete = async (tr: TestRun) => {
    const confirmed = window.confirm(
      `Are you sure you want to delete test run "${tr.name}"?`
    );

    if (!confirmed) return;

    try {
      await testRunsApi.delete(tr.id);
      // Refresh list after deletion
      const response = await testRunsApi.list({
        page,
        page_size: PAGE_SIZE,
        search: search || undefined,
        project_id: projectId ?? undefined,
        status: status ?? undefined,
      });
      setTestRuns(response.items);
      setPages(response.pages);
      setTotal(response.total);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  return (
    <div className="page">
      <header className="page-header">
        <h1 className="page-title">Test Runs</h1>
        {canManage && (
          <button
            type="button"
            className="btn btn-primary"
            onClick={() => navigate('/test-runs/new')}
          >
            Create Test Run
          </button>
        )}
      </header>

      {error && <ErrorMessage message={error} onDismiss={() => setError('')} />}

      <TestRunFilters
        search={search}
        onSearchChange={handleSearchChange}
        projectId={projectId}
        onProjectChange={handleProjectChange}
        status={status}
        onStatusChange={handleStatusChange}
        projects={projects}
      />

      <TestRunTable
        testRuns={testRuns}
        projects={projects}
        isLoading={isLoading}
        canEdit={canManage}
        onView={handleView}
        onDelete={handleDelete}
      />

      {!isLoading && testRuns.length > 0 && (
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