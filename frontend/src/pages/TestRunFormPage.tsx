import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { testRunsApi } from '../api/testRuns';
import { projectsApi } from '../api/projects';
import { extractErrorMessage } from '../api/client';
import { Project } from '../types/project';
import { TestRunCreate } from '../types/testRun';
import { TestRunForm } from '../components/testRuns/TestRunForm';
import { ErrorMessage } from '../components/ErrorMessage';
import { Spinner } from '../components/Spinner';

export function TestRunFormPage() {
  const navigate = useNavigate();

  const [projects, setProjects] = useState<Project[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [loadError, setLoadError] = useState('');

  useEffect(() => {
    const loadProjects = async () => {
      setIsLoading(true);
      setLoadError('');

      try {
        const response = await projectsApi.list({ page: 1, page_size: 100 });
        setProjects(response.items);
      } catch (err) {
        setLoadError(extractErrorMessage(err));
      } finally {
        setIsLoading(false);
      }
    };

    loadProjects();
  }, []);

  const handleSubmit = async (data: TestRunCreate) => {
    try {
      const created = await testRunsApi.create(data);
      navigate(`/test-runs/${created.id}`);
    } catch (err) {
      throw extractErrorMessage(err);
    }
  };

  const handleCancel = () => {
    navigate('/test-runs');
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
        <h1 className="page-title">Create Test Run</h1>
        <ErrorMessage message={loadError} />
        <button
          type="button"
          className="btn btn-secondary"
          onClick={() => navigate('/test-runs')}
        >
          Back to Test Runs
        </button>
      </div>
    );
  }

  return (
    <div className="page">
      <TestRunForm
        projects={projects}
        onSubmit={handleSubmit}
        onCancel={handleCancel}
      />
    </div>
  );
}