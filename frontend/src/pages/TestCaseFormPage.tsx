import { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { testCasesApi } from '../api/testCases';
import { projectsApi } from '../api/projects';
import { extractErrorMessage } from '../api/client';
import { Project } from '../types/project';
import { TestCase, TestCaseCreate, TestCaseUpdate } from '../types/testCase';
import { TestCaseForm } from '../components/testCases/TestCaseForm';
import { ErrorMessage } from '../components/ErrorMessage';
import { Spinner } from '../components/Spinner';

export function TestCaseFormPage() {
  const navigate = useNavigate();
  const { id } = useParams<{ id: string }>();

  const isEdit = Boolean(id);
  const testCaseId = id ? parseInt(id, 10) : null;

  const [testCase, setTestCase] = useState<TestCase | null>(null);
  const [projects, setProjects] = useState<Project[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [loadError, setLoadError] = useState('');

  useEffect(() => {
    const loadData = async () => {
      setIsLoading(true);
      setLoadError('');

      try {
        // Always load projects (needed for create mode select and edit mode display)
        const projectsResponse = await projectsApi.list({ page: 1, page_size: 100 });
        setProjects(projectsResponse.items);

        // Load test case if editing
        if (isEdit && testCaseId) {
          const tc = await testCasesApi.getById(testCaseId);
          setTestCase(tc);
        }
      } catch (err) {
        setLoadError(extractErrorMessage(err));
      } finally {
        setIsLoading(false);
      }
    };

    loadData();
  }, [isEdit, testCaseId]);

  const handleSubmit = async (data: TestCaseCreate | TestCaseUpdate) => {
    try {
      if (isEdit && testCaseId) {
        await testCasesApi.update(testCaseId, data as TestCaseUpdate);
        navigate(`/test-cases/${testCaseId}`);
      } else {
        const created = await testCasesApi.create(data as TestCaseCreate);
        navigate(`/test-cases/${created.id}`);
      }
    } catch (err) {
      throw extractErrorMessage(err);
    }
  };

  const handleCancel = () => {
    if (isEdit && testCaseId) {
      navigate(`/test-cases/${testCaseId}`);
    } else {
      navigate('/test-cases');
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
        <h1 className="page-title">
          {isEdit ? 'Edit Test Case' : 'Create Test Case'}
        </h1>
        <ErrorMessage message={loadError} />
        <button
          type="button"
          className="btn btn-secondary"
          onClick={() => navigate('/test-cases')}
        >
          Back to Test Cases
        </button>
      </div>
    );
  }

  if (isEdit && !testCase) {
    return null;
  }

  return (
    <div className="page">
      <TestCaseForm
        mode={isEdit ? 'edit' : 'create'}
        initialData={testCase ?? undefined}
        projects={projects}
        onSubmit={handleSubmit}
        onCancel={handleCancel}
      />
    </div>
  );
}