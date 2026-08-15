import { useEffect, useState } from 'react';
import { testRunsApi } from '../../api/testRuns';
import { testCasesApi } from '../../api/testCases';
import { extractErrorMessage } from '../../api/client';
import { TestCase } from '../../types/testCase';
import {
  TestRunResult,
  TestRunResultCreate,
  TestRunResultStatus,
  TestRunResultUpdate,
  TEST_RUN_RESULT_STATUSES,
} from '../../types/testRun';
import { TestRunResultBadge } from './TestRunResultBadge';
import { ErrorMessage } from '../ErrorMessage';
import { Spinner } from '../Spinner';

interface TestRunResultsProps {
  testRunId: number;
  projectId: number;
  canEdit: boolean;
  canDelete: boolean;
}

function formatDateTime(isoString: string): string {
  const date = new Date(isoString);
  return date.toLocaleString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

export function TestRunResults({
  testRunId,
  projectId,
  canEdit,
  canDelete,
}: TestRunResultsProps) {
  const [results, setResults] = useState<TestRunResult[]>([]);
  const [testCases, setTestCases] = useState<TestCase[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  // Add result form state
  const [showAddForm, setShowAddForm] = useState(false);
  const [newTestCaseId, setNewTestCaseId] = useState<number | ''>('');
  const [newStatus, setNewStatus] = useState<TestRunResultStatus>('NOT_RUN');
  const [newComment, setNewComment] = useState('');
  const [addSubmitting, setAddSubmitting] = useState(false);
  const [addError, setAddError] = useState('');

  // Edit result state
  const [editingResultId, setEditingResultId] = useState<number | null>(null);
  const [editStatus, setEditStatus] = useState<TestRunResultStatus>('NOT_RUN');
  const [editComment, setEditComment] = useState('');
  const [editSubmitting, setEditSubmitting] = useState(false);
  const [editError, setEditError] = useState('');

  const loadResults = async () => {
    try {
      const data = await testRunsApi.listResults(testRunId);
      setResults(data);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  useEffect(() => {
    const loadData = async () => {
      setIsLoading(true);
      setError('');

      try {
        await loadResults();

        // Load test cases for this project
        const tcResponse = await testCasesApi.list({
          project_id: projectId,
          page: 1,
          page_size: 100,
        });
        setTestCases(tcResponse.items);
      } catch (err) {
        setError(extractErrorMessage(err));
      } finally {
        setIsLoading(false);
      }
    };

    loadData();
  }, [testRunId, projectId]);

  const getTestCaseTitle = (testCaseId: number): string => {
    const tc = testCases.find((t) => t.id === testCaseId);
    return tc ? tc.title : `Test Case #${testCaseId}`;
  };

  const handleAddResult = async (e: React.FormEvent) => {
    e.preventDefault();
    setAddError('');

    if (!newTestCaseId) {
      setAddError('Please select a test case.');
      return;
    }

    setAddSubmitting(true);
    try {
      const payload: TestRunResultCreate = {
        test_case_id: Number(newTestCaseId),
        status: newStatus,
        comment: newComment.trim() || null,
      };
      await testRunsApi.createResult(testRunId, payload);
      await loadResults();
      setShowAddForm(false);
      setNewTestCaseId('');
      setNewStatus('NOT_RUN');
      setNewComment('');
    } catch (err) {
      setAddError(extractErrorMessage(err));
    } finally {
      setAddSubmitting(false);
    }
  };

  const handleStartEdit = (result: TestRunResult) => {
    setEditingResultId(result.id);
    setEditStatus(result.status);
    setEditComment(result.comment ?? '');
    setEditError('');
  };

  const handleCancelEdit = () => {
    setEditingResultId(null);
    setEditStatus('NOT_RUN');
    setEditComment('');
    setEditError('');
  };

  const handleSaveEdit = async () => {
    if (!editingResultId) return;

    setEditSubmitting(true);
    setEditError('');

    try {
      const payload: TestRunResultUpdate = {
        status: editStatus,
        comment: editComment.trim() || null,
      };
      await testRunsApi.updateResult(testRunId, editingResultId, payload);
      await loadResults();
      setEditingResultId(null);
    } catch (err) {
      setEditError(extractErrorMessage(err));
    } finally {
      setEditSubmitting(false);
    }
  };

  const handleDeleteResult = async (resultId: number) => {
    const confirmed = window.confirm('Are you sure you want to delete this result?');
    if (!confirmed) return;

    try {
      await testRunsApi.deleteResult(testRunId, resultId);
      await loadResults();
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  // Test cases not yet added to results
  const addedTestCaseIds = new Set(results.map((r) => r.test_case_id));
  const availableTestCases = testCases.filter(
    (tc) => !addedTestCaseIds.has(tc.id)
  );

  if (isLoading) {
    return (
      <div className="table-loading">
        <Spinner />
        <span>Loading results...</span>
      </div>
    );
  }

  return (
    <div className="test-run-results-section">
      <div className="results-header">
        <h3 className="section-title">Results ({results.length})</h3>
        {canEdit && !showAddForm && (
          <button
            type="button"
            className="btn btn-secondary btn-sm"
            onClick={() => setShowAddForm(true)}
          >
            Add Result
          </button>
        )}
      </div>

      {error && <ErrorMessage message={error} onDismiss={() => setError('')} />}

      {showAddForm && (
        <div className="add-result-form">
          <h4>Add Result</h4>
          {addError && <ErrorMessage message={addError} onDismiss={() => setAddError('')} />}
          <form onSubmit={handleAddResult}>
            <div className="form-field">
              <label htmlFor="new-result-tc">
                Test Case <span className="required-mark">*</span>
              </label>
              <select
                id="new-result-tc"
                value={newTestCaseId}
                onChange={(e) =>
                  setNewTestCaseId(e.target.value ? Number(e.target.value) : '')
                }
                disabled={addSubmitting}
              >
                <option value="">Select a test case...</option>
                {availableTestCases.map((tc) => (
                  <option key={tc.id} value={tc.id}>
                    {tc.title}
                  </option>
                ))}
              </select>
              {availableTestCases.length === 0 && (
                <span className="field-hint">
                  All test cases from this project have already been added.
                </span>
              )}
            </div>

            <div className="form-field">
              <label htmlFor="new-result-status">Status</label>
              <select
                id="new-result-status"
                value={newStatus}
                onChange={(e) => setNewStatus(e.target.value as TestRunResultStatus)}
                disabled={addSubmitting}
              >
                {TEST_RUN_RESULT_STATUSES.map((s) => (
                  <option key={s} value={s}>
                    {s}
                  </option>
                ))}
              </select>
            </div>

            <div className="form-field">
              <label htmlFor="new-result-comment">Comment</label>
              <textarea
                id="new-result-comment"
                value={newComment}
                onChange={(e) => setNewComment(e.target.value)}
                placeholder="Optional comment..."
                rows={2}
                disabled={addSubmitting}
              />
            </div>

            <div className="form-actions">
              <button type="submit" className="btn btn-primary btn-sm" disabled={addSubmitting}>
                {addSubmitting ? <Spinner /> : 'Add'}
              </button>
              <button
                type="button"
                className="btn btn-secondary btn-sm"
                onClick={() => setShowAddForm(false)}
                disabled={addSubmitting}
              >
                Cancel
              </button>
            </div>
          </form>
        </div>
      )}

      {results.length === 0 && !showAddForm ? (
        <div className="empty-state">
          <p>No results yet.</p>
        </div>
      ) : (
        <div className="table-wrapper">
          <table className="data-table">
            <thead>
              <tr>
                <th>Test Case</th>
                <th>Status</th>
                <th>Comment</th>
                <th>Updated</th>
                {canEdit && <th>Actions</th>}
              </tr>
            </thead>
            <tbody>
              {results.map((result) => (
                <tr key={result.id}>
                  <td>{getTestCaseTitle(result.test_case_id)}</td>
                  <td>
                    {editingResultId === result.id ? (
                      <select
                        value={editStatus}
                        onChange={(e) =>
                          setEditStatus(e.target.value as TestRunResultStatus)
                        }
                        disabled={editSubmitting}
                      >
                        {TEST_RUN_RESULT_STATUSES.map((s) => (
                          <option key={s} value={s}>
                            {s}
                          </option>
                        ))}
                      </select>
                    ) : (
                      <TestRunResultBadge status={result.status} />
                    )}
                  </td>
                  <td>
                    {editingResultId === result.id ? (
                      <input
                        type="text"
                        value={editComment}
                        onChange={(e) => setEditComment(e.target.value)}
                        placeholder="Comment..."
                        disabled={editSubmitting}
                      />
                    ) : (
                      result.comment || '—'
                    )}
                  </td>
                  <td>{formatDateTime(result.updated_at)}</td>
                  {canEdit && (
                    <td>
                      <div className="table-actions">
                        {editingResultId === result.id ? (
                          <>
                            <button
                              type="button"
                              className="btn btn-primary btn-sm"
                              onClick={handleSaveEdit}
                              disabled={editSubmitting}
                            >
                              Save
                            </button>
                            <button
                              type="button"
                              className="btn btn-secondary btn-sm"
                              onClick={handleCancelEdit}
                              disabled={editSubmitting}
                            >
                              Cancel
                            </button>
                          </>
                        ) : (
                          <>
                            <button
                              type="button"
                              className="btn btn-secondary btn-sm"
                              onClick={() => handleStartEdit(result)}
                            >
                              Edit
                            </button>
                            {canDelete && (
                              <button
                                type="button"
                                className="btn btn-danger btn-sm"
                                onClick={() => handleDeleteResult(result.id)}
                              >
                                Delete
                              </button>
                            )}
                          </>
                        )}
                      </div>
                    </td>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {editError && <ErrorMessage message={editError} onDismiss={() => setEditError('')} />}
    </div>
  );
}