import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { projectsApi } from '../api/projects';
import { extractErrorMessage } from '../api/client';
import { useAuth } from '../auth/AuthContext';
import { Project } from '../types/project';
import { ProjectSearch } from '../components/projects/ProjectSearch';
import { ProjectTable } from '../components/projects/ProjectTable';
import { ProjectPagination } from '../components/projects/ProjectPagination';
import { ErrorMessage } from '../components/ErrorMessage';

const PAGE_SIZE = 10;

export function ProjectsPage() {
  const navigate = useNavigate();
  const { user } = useAuth();

  const [projects, setProjects] = useState<Project[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [search, setSearch] = useState('');
  const [page, setPage] = useState(1);
  const [pages, setPages] = useState(0);
  const [total, setTotal] = useState(0);

  const canEdit = user?.role === 'ADMIN' || user?.role === 'MANAGER';

  useEffect(() => {
    const loadProjects = async () => {
      setIsLoading(true);
      setError('');

      try {
        const response = await projectsApi.list({
          page,
          page_size: PAGE_SIZE,
          search: search || undefined,
        });

        setProjects(response.items);
        setPages(response.pages);
        setTotal(response.total);
      } catch (err) {
        setError(extractErrorMessage(err));
        setProjects([]);
        setPages(0);
        setTotal(0);
      } finally {
        setIsLoading(false);
      }
    };

    loadProjects();
  }, [page, search]);

  const handleSearchChange = (value: string) => {
    setSearch(value);
    setPage(1);
  };

  const handleView = (project: Project) => {
    navigate(`/projects/${project.id}`);
  };

  const handleEdit = (project: Project) => {
    navigate(`/projects/${project.id}/edit`);
  };

  const handleDelete = async (project: Project) => {
    const confirmed = window.confirm(
      `Are you sure you want to delete project "${project.name}"?`
    );

    if (!confirmed) return;

    try {
      await projectsApi.delete(project.id);
      // Refresh list after deletion
      const response = await projectsApi.list({
        page,
        page_size: PAGE_SIZE,
        search: search || undefined,
      });
      setProjects(response.items);
      setPages(response.pages);
      setTotal(response.total);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  return (
    <div className="page">
      <header className="page-header">
        <h1 className="page-title">Projects</h1>
        {canEdit && (
          <button
            type="button"
            className="btn btn-primary"
            onClick={() => navigate('/projects/new')}
          >
            Create Project
          </button>
        )}
      </header>

      {error && <ErrorMessage message={error} onDismiss={() => setError('')} />}

      <div className="projects-toolbar">
        <ProjectSearch value={search} onChange={handleSearchChange} />
      </div>

      <ProjectTable
        projects={projects}
        isLoading={isLoading}
        canEdit={canEdit}
        onView={handleView}
        onEdit={handleEdit}
        onDelete={handleDelete}
      />

      {!isLoading && projects.length > 0 && (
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