import { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { bugsApi } from '../api/bugs';
import { projectsApi } from '../api/projects';
import { usersApi } from '../api/users';
import { extractErrorMessage } from '../api/client';
import { Project } from '../types/project';
import { User } from '../types/auth';
import { Bug, BugCreate, BugUpdate } from '../types/bug';
import { BugForm } from '../components/bugs/BugForm';
import { ErrorMessage } from '../components/ErrorMessage';
import { Spinner } from '../components/Spinner';

export function BugFormPage() {
  const navigate = useNavigate();
  const { id } = useParams<{ id: string }>();

  const isEdit = Boolean(id);
  const bugId = id ? parseInt(id, 10) : null;

  const [bug, setBug] = useState<Bug | null>(null);
  const [projects, setProjects] = useState<Project[]>([]);
  const [users, setUsers] = useState<User[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [loadError, setLoadError] = useState('');

  useEffect(() => {
    const loadData = async () => {
      setIsLoading(true);
      setLoadError('');

      try {
        const projectsResponse = await projectsApi.list({ page: 1, page_size: 100 });
        setProjects(projectsResponse.items);
      } catch (err) {
        setLoadError(extractErrorMessage(err));
        setIsLoading(false);
        return;
      }

      // Load users (optional - may not exist on backend)
      try {
        const usersResponse = await usersApi.list({ page: 1, page_size: 100 });
        setUsers(usersResponse.items);
      } catch {
        setUsers([]);
      }

      // Load bug if editing
      if (isEdit && bugId) {
        try {
          const loadedBug = await bugsApi.getById(bugId);
          setBug(loadedBug);
        } catch (err) {
          setLoadError(extractErrorMessage(err));
          setIsLoading(false);
          return;
        }
      }

      setIsLoading(false);
    };

    loadData();
  }, [isEdit, bugId]);

  const handleSubmit = async (data: BugCreate | BugUpdate) => {
    try {
      if (isEdit && bugId) {
        await bugsApi.update(bugId, data as BugUpdate);
        navigate(`/bugs/${bugId}`);
      } else {
        const created = await bugsApi.create(data as BugCreate);
        navigate(`/bugs/${created.id}`);
      }
    } catch (err) {
      throw extractErrorMessage(err);
    }
  };

  const handleCancel = () => {
    if (isEdit && bugId) {
      navigate(`/bugs/${bugId}`);
    } else {
      navigate('/bugs');
    }
  };

  if (isLoading) {
    return (
      <div className="full-page-loader">
        <Spinner />
      </div>
    );
  }

  if (loadError) {
    return (
      <div className="page">
        <h1 className="page-title">{isEdit ? 'Edit Bug' : 'Create Bug'}</h1>
        <ErrorMessage message={loadError} />
        <button
          type="button"
          className="btn btn-secondary"
          onClick={() => navigate('/bugs')}
        >
          Back to Bugs
        </button>
      </div>
    );
  }

  if (isEdit && !bug) {
    return null;
  }

  return (
    <div className="page">
      <BugForm
        mode={isEdit ? 'edit' : 'create'}
        initialData={bug ?? undefined}
        projects={projects}
        users={users}
        onSubmit={handleSubmit}
        onCancel={handleCancel}
      />
    </div>
  );
}