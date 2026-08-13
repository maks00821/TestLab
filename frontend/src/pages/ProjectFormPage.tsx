import { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { projectsApi } from '../api/projects';
import { extractErrorMessage } from '../api/client';
import { Project, ProjectCreate, ProjectUpdate } from '../types/project';
import { ProjectForm } from '../components/projects/ProjectForm';
import { ErrorMessage } from '../components/ErrorMessage';
import { Spinner } from '../components/Spinner';

export function ProjectFormPage() {
  const navigate = useNavigate();
  const { id } = useParams<{ id: string }>();

  const isEdit = Boolean(id);
  const projectId = id ? parseInt(id, 10) : null;

  const [project, setProject] = useState<Project | null>(null);
  const [isLoading, setIsLoading] = useState(isEdit);
  const [loadError, setLoadError] = useState('');

  useEffect(() => {
    if (!isEdit || !projectId) return;

    const loadProject = async () => {
      setIsLoading(true);
      setLoadError('');

      try {
        const data = await projectsApi.getById(projectId);
        setProject(data);
      } catch (err) {
        setLoadError(extractErrorMessage(err));
      } finally {
        setIsLoading(false);
      }
    };

    loadProject();
  }, [isEdit, projectId]);

  const handleSubmit = async (data: ProjectCreate | ProjectUpdate) => {
    try {
      if (isEdit && projectId) {
        await projectsApi.update(projectId, data as ProjectUpdate);
        navigate(`/projects/${projectId}`);
      } else {
        const created = await projectsApi.create(data as ProjectCreate);
        navigate(`/projects/${created.id}`);
      }
    } catch (err) {
      throw extractErrorMessage(err);
    }
  };

  const handleCancel = () => {
    if (isEdit && projectId) {
      navigate(`/projects/${projectId}`);
    } else {
      navigate('/projects');
    }
  };

  if (isEdit && isLoading) {
    return (
      <div className="full-page-loader">
        <Spinner />
      </div>
    );
  }

  if (isEdit && loadError) {
    return (
      <div className="page">
        <h1 className="page-title">Edit Project</h1>
        <ErrorMessage message={loadError} />
        <button type="button" className="btn btn-secondary" onClick={() => navigate('/projects')}>
          Back to Projects
        </button>
      </div>
    );
  }

  if (isEdit && !project) {
    return null;
  }

  return (
    <div className="page">
      <ProjectForm
        mode={isEdit ? 'edit' : 'create'}
        initialData={project ?? undefined}
        onSubmit={handleSubmit}
        onCancel={handleCancel}
      />
    </div>
  );
}