import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { testCasesApi } from '../api/testCases';
import { projectsApi } from '../api/projects';
import { extractErrorMessage } from '../api/client';
import { useAuth } from '../auth/AuthContext';
import { Project } from '../types/project';
import {
  TestCase,
  TestCasePriority,
  TestCaseStatus,
} from '../types/testCase';
import { TestCaseFilters } from '../components/testCases/TestCaseFilters';
import { TestCaseTable } from '../components/testCases/TestCaseTable';
import { ProjectPagination } from '../components/projects/ProjectPagination';
import { ErrorMessage } from '../components/ErrorMessage';

const PAGE_SIZE = 10;

export function TestCasesPage() {
  const navigate = useNavigate();
  const { user } = useAuth();

  const [testCases, setTestCases] = useState<TestCase[]>([]);
  const [projects, setProjects] = useState<Project[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  const [search, setSearch] = useState('');
  const [projectId, setProjectId] = useState<number | null>(null);
  const [status, setStatus] = useState<TestCaseStatus | null>(null);
  const [priority, setPriority] = useState<TestCasePriority | null>(null);

  const [page, setPage] = useState(1);
  const [pages, setPages] = useState(0);
  const [total, setTotal] = useState(0);

  const canEdit =
    user?.role === 'ADMIN' || user?.role === 'MANAGER' || user?.role === 'QA';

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

  // Load test cases when filters change
  useEffect(() => {
    const loadTestCases = async () => {
      setIsLoading(true);
      setError('');

      try {
        const response = await testCasesApi.list({
          page,
          page_size: PAGE_SIZE,
          search: search || undefined,
          project_id: projectId ?? undefined,
          status: status ?? undefined,
          priority: priority ?? undefined,
        });

        setTestCases(response.items);
        setPages(response.pages);
        setTotal(response.total);
      } catch (err) {
        setError(extractErrorMessage(err));
        setTestCases([]);
        setPages(0);
        setTotal(0);
      } finally {
        setIsLoading(false);
      }
    };

    loadTestCases();
  }, [page, search, projectId, status, priority]);

  const handleSearchChange = (value: string) => {
    setSearch(value);
    setPage(1);
  };

  const handleProjectChange = (value: number | null) => {
    setProjectId(value);
    setPage(1);
  };

  const handleStatusChange = (value: TestCaseStatus | null) => {
    setStatus(value);
    setPage(1);
  };

  const handlePriorityChange = (value: TestCasePriority | null) => {
    setPriority(value);
    setPage(1);
  };

  const handleView = (tc: TestCase) => {
    navigate(`/test-cases/${tc.id}`);
  };

  const handleEdit = (tc: TestCase) => {
    navigate(`/test-cases/${tc.id}/edit`);
  };

  const handleDelete = async (tc: TestCase) => {
    const confirmed = window.confirm(
      `Are you sure you want to delete test case "${tc.title}"?`
    );

    if (!confirmed) return;

    try {
      await testCasesApi.delete(tc.id);
      // Refresh list after deletion
      const response = await testCasesApi.list({
        page,
        page_size: PAGE_SIZE,
        search: search || undefined,
        project_id: projectId ?? undefined,
        status: status ?? undefined,
        priority: priority ?? undefined,
      });
      setTestCases(response.items);
      setPages(response.pages);
      setTotal(response.total);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  return (
    <div className="page">
      <header className="page-header">
        <h1 className="page-title">Test Cases</h1>
        {canEdit && (
          <button
            type="button"
            className="btn btn-primary"
            onClick={() => navigate('/test-cases/new')}
          >
            Create Test Case
          </button>
        )}
      </header>

      {error && <ErrorMessage message={error} onDismiss={() => setError('')} />}

      <TestCaseFilters
        search={search}
        onSearchChange={handleSearchChange}
        projectId={projectId}
        onProjectChange={handleProjectChange}
        status={status}
        onStatusChange={handleStatusChange}
        priority={priority}
        onPriorityChange={handlePriorityChange}
        projects={projects}
      />

      <TestCaseTable
        testCases={testCases}
        projects={projects}
        isLoading={isLoading}
        canEdit={canEdit}
        onView={handleView}
        onEdit={handleEdit}
        onDelete={handleDelete}
      />

      {!isLoading && testCases.length > 0 && (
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