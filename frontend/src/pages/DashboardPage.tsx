import { useEffect, useState } from 'react';
import { dashboardApi } from '../api/dashboard';
import { projectsApi } from '../api/projects';
import { extractErrorMessage } from '../api/client';
import { useAuth } from '../auth/AuthContext';
import { DashboardResponse } from '../types/dashboard';
import { Project } from '../types/project';
import { ErrorMessage } from '../components/ErrorMessage';
import { Spinner } from '../components/Spinner';

export function DashboardPage() {
  const { user } = useAuth();

  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProjectId, setSelectedProjectId] = useState<number | null>(null);
  const [dashboard, setDashboard] = useState<DashboardResponse | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [dashboardError, setDashboardError] = useState('');
  const [projectsError, setProjectsError] = useState('');

  // Load projects for filter
  const loadProjects = async () => {
    setProjectsError('');
    try {
      const response = await projectsApi.list({ page: 1, page_size: 100 });
      setProjects(response.items);
    } catch (err) {
      setProjectsError(extractErrorMessage(err));
      setProjects([]);
    }
  };

  // Load dashboard statistics
  const loadDashboard = async () => {
    setIsLoading(true);
    setDashboardError('');

    try {
      const params = selectedProjectId ? { project_id: selectedProjectId } : {};
      const response = await dashboardApi.get(params);
      setDashboard(response);
    } catch (err) {
      setDashboardError(extractErrorMessage(err));
      setDashboard(null);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadProjects();
  }, []);

  useEffect(() => {
    loadDashboard();
  }, [selectedProjectId]);

  const handleRefresh = async () => {
    await Promise.all([loadProjects(), loadDashboard()]);
  };

  const handleProjectChange = (value: string) => {
    setSelectedProjectId(value ? Number(value) : null);
  };

  return (
    <div className="page">
      <header className="page-header">
        <div>
          <h1 className="page-title">Dashboard</h1>
          <p className="page-subtitle">Welcome back, {user?.name}.</p>
        </div>
        <button
          type="button"
          className="btn btn-secondary"
          onClick={handleRefresh}
          disabled={isLoading}
        >
          Refresh
        </button>
      </header>

      {projectsError && (
        <ErrorMessage
          message={`Failed to load projects: ${projectsError}`}
          onDismiss={() => setProjectsError('')}
        />
      )}

      {dashboardError && (
        <ErrorMessage
          message={dashboardError}
          onDismiss={() => setDashboardError('')}
        />
      )}

      {/* Project filter */}
      <div className="dashboard-filter-bar">
        <div className="form-field filter-field">
          <label htmlFor="dashboard-project-filter">Project</label>
          <select
            id="dashboard-project-filter"
            value={selectedProjectId ?? ''}
            onChange={(e) => handleProjectChange(e.target.value)}
            disabled={isLoading}
          >
            <option value="">All Projects</option>
            {projects.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name} ({p.key})
              </option>
            ))}
          </select>
        </div>
      </div>

      {isLoading ? (
        <div className="full-page-loader">
          <Spinner />
          <span>Loading dashboard...</span>
        </div>
      ) : dashboard ? (
        <>
          {/* Summary cards */}
          <div className="dashboard-summary-grid">
            <div className="dashboard-summary-card">
              <span className="dashboard-summary-label">Projects</span>
              <span className="dashboard-summary-value">{dashboard.total_projects}</span>
            </div>
            <div className="dashboard-summary-card">
              <span className="dashboard-summary-label">Active Projects</span>
              <span className="dashboard-summary-value">{dashboard.active_projects}</span>
            </div>
            <div className="dashboard-summary-card">
              <span className="dashboard-summary-label">Test Cases</span>
              <span className="dashboard-summary-value">{dashboard.total_test_cases}</span>
            </div>
            <div className="dashboard-summary-card">
              <span className="dashboard-summary-label">Test Runs</span>
              <span className="dashboard-summary-value">{dashboard.total_test_runs}</span>
            </div>
            <div className="dashboard-summary-card">
              <span className="dashboard-summary-label">Bugs</span>
              <span className="dashboard-summary-value">{dashboard.total_bugs}</span>
            </div>
          </div>

          {/* Test Cases statistics */}
          <section className="dashboard-stats-section">
            <h2 className="dashboard-section-title">Test Cases</h2>
            <div className="dashboard-stats-grid">
              <div className="dashboard-stat-item">
                <span className="dashboard-stat-label">DRAFT</span>
                <span className="dashboard-stat-value">{dashboard.test_cases.draft}</span>
              </div>
              <div className="dashboard-stat-item">
                <span className="dashboard-stat-label">ACTIVE</span>
                <span className="dashboard-stat-value">{dashboard.test_cases.active}</span>
              </div>
              <div className="dashboard-stat-item">
                <span className="dashboard-stat-label">DEPRECATED</span>
                <span className="dashboard-stat-value">{dashboard.test_cases.deprecated}</span>
              </div>
            </div>
          </section>

          {/* Test Runs statistics */}
          <section className="dashboard-stats-section">
            <h2 className="dashboard-section-title">Test Runs</h2>
            <div className="dashboard-stats-grid">
              <div className="dashboard-stat-item">
                <span className="dashboard-stat-label">CREATED</span>
                <span className="dashboard-stat-value">{dashboard.test_runs.created}</span>
              </div>
              <div className="dashboard-stat-item">
                <span className="dashboard-stat-label">RUNNING</span>
                <span className="dashboard-stat-value">{dashboard.test_runs.running}</span>
              </div>
              <div className="dashboard-stat-item">
                <span className="dashboard-stat-label">COMPLETED</span>
                <span className="dashboard-stat-value">{dashboard.test_runs.completed}</span>
              </div>
              <div className="dashboard-stat-item">
                <span className="dashboard-stat-label">FAILED</span>
                <span className="dashboard-stat-value">{dashboard.test_runs.failed}</span>
              </div>
              <div className="dashboard-stat-item">
                <span className="dashboard-stat-label">CANCELLED</span>
                <span className="dashboard-stat-value">{dashboard.test_runs.cancelled}</span>
              </div>
            </div>
          </section>

          {/* Test Run Results statistics */}
          <section className="dashboard-stats-section">
            <h2 className="dashboard-section-title">Test Run Results</h2>
            <div className="dashboard-stats-grid">
              <div className="dashboard-stat-item">
                <span className="dashboard-stat-label">PASSED</span>
                <span className="dashboard-stat-value">{dashboard.test_run_results.passed}</span>
              </div>
              <div className="dashboard-stat-item">
                <span className="dashboard-stat-label">FAILED</span>
                <span className="dashboard-stat-value">{dashboard.test_run_results.failed}</span>
              </div>
              <div className="dashboard-stat-item">
                <span className="dashboard-stat-label">BLOCKED</span>
                <span className="dashboard-stat-value">{dashboard.test_run_results.blocked}</span>
              </div>
              <div className="dashboard-stat-item">
                <span className="dashboard-stat-label">SKIPPED</span>
                <span className="dashboard-stat-value">{dashboard.test_run_results.skipped}</span>
              </div>
              <div className="dashboard-stat-item">
                <span className="dashboard-stat-label">NOT_RUN</span>
                <span className="dashboard-stat-value">{dashboard.test_run_results.not_run}</span>
              </div>
            </div>
          </section>

          {/* Bugs statistics */}
          <section className="dashboard-stats-section">
            <h2 className="dashboard-section-title">Bugs</h2>

            <div className="dashboard-bugs-grid">
              {/* By Status */}
              <div className="dashboard-bugs-column">
                <h3 className="dashboard-bugs-subtitle">By Status</h3>
                <div className="dashboard-stats-grid dashboard-stats-grid-vertical">
                  <div className="dashboard-stat-item">
                    <span className="dashboard-stat-label">OPEN</span>
                    <span className="dashboard-stat-value">{dashboard.bugs.by_status.open}</span>
                  </div>
                  <div className="dashboard-stat-item">
                    <span className="dashboard-stat-label">IN_PROGRESS</span>
                    <span className="dashboard-stat-value">{dashboard.bugs.by_status.in_progress}</span>
                  </div>
                  <div className="dashboard-stat-item">
                    <span className="dashboard-stat-label">RESOLVED</span>
                    <span className="dashboard-stat-value">{dashboard.bugs.by_status.resolved}</span>
                  </div>
                  <div className="dashboard-stat-item">
                    <span className="dashboard-stat-label">CLOSED</span>
                    <span className="dashboard-stat-value">{dashboard.bugs.by_status.closed}</span>
                  </div>
                  <div className="dashboard-stat-item">
                    <span className="dashboard-stat-label">REOPENED</span>
                    <span className="dashboard-stat-value">{dashboard.bugs.by_status.reopened}</span>
                  </div>
                </div>
              </div>

              {/* By Severity */}
              <div className="dashboard-bugs-column">
                <h3 className="dashboard-bugs-subtitle">By Severity</h3>
                <div className="dashboard-stats-grid dashboard-stats-grid-vertical">
                  <div className="dashboard-stat-item">
                    <span className="dashboard-stat-label">TRIVIAL</span>
                    <span className="dashboard-stat-value">{dashboard.bugs.by_severity.trivial}</span>
                  </div>
                  <div className="dashboard-stat-item">
                    <span className="dashboard-stat-label">MINOR</span>
                    <span className="dashboard-stat-value">{dashboard.bugs.by_severity.minor}</span>
                  </div>
                  <div className="dashboard-stat-item">
                    <span className="dashboard-stat-label">MAJOR</span>
                    <span className="dashboard-stat-value">{dashboard.bugs.by_severity.major}</span>
                  </div>
                  <div className="dashboard-stat-item">
                    <span className="dashboard-stat-label">CRITICAL</span>
                    <span className="dashboard-stat-value">{dashboard.bugs.by_severity.critical}</span>
                  </div>
                </div>
              </div>

              {/* By Priority */}
              <div className="dashboard-bugs-column">
                <h3 className="dashboard-bugs-subtitle">By Priority</h3>
                <div className="dashboard-stats-grid dashboard-stats-grid-vertical">
                  <div className="dashboard-stat-item">
                    <span className="dashboard-stat-label">LOW</span>
                    <span className="dashboard-stat-value">{dashboard.bugs.by_priority.low}</span>
                  </div>
                  <div className="dashboard-stat-item">
                    <span className="dashboard-stat-label">MEDIUM</span>
                    <span className="dashboard-stat-value">{dashboard.bugs.by_priority.medium}</span>
                  </div>
                  <div className="dashboard-stat-item">
                    <span className="dashboard-stat-label">HIGH</span>
                    <span className="dashboard-stat-value">{dashboard.bugs.by_priority.high}</span>
                  </div>
                  <div className="dashboard-stat-item">
                    <span className="dashboard-stat-label">CRITICAL</span>
                    <span className="dashboard-stat-value">{dashboard.bugs.by_priority.critical}</span>
                  </div>
                </div>
              </div>
            </div>
          </section>
        </>
      ) : null}
    </div>
  );
}