import { useEffect, useState } from 'react';
import { Project } from '../../types/project';
import {
  TestCasePriority,
  TestCaseStatus,
  TEST_CASE_PRIORITIES,
  TEST_CASE_STATUSES,
} from '../../types/testCase';

interface TestCaseFiltersProps {
  search: string;
  onSearchChange: (value: string) => void;
  projectId: number | null;
  onProjectChange: (value: number | null) => void;
  status: TestCaseStatus | null;
  onStatusChange: (value: TestCaseStatus | null) => void;
  priority: TestCasePriority | null;
  onPriorityChange: (value: TestCasePriority | null) => void;
  projects: Project[];
}

export function TestCaseFilters({
  search,
  onSearchChange,
  projectId,
  onProjectChange,
  status,
  onStatusChange,
  priority,
  onPriorityChange,
  projects,
}: TestCaseFiltersProps) {
  const [localSearch, setLocalSearch] = useState(search);

  useEffect(() => {
    setLocalSearch(search);
  }, [search]);

  useEffect(() => {
    const timer = setTimeout(() => {
      if (localSearch !== search) {
        onSearchChange(localSearch);
      }
    }, 300);
    return () => clearTimeout(timer);
  }, [localSearch]);

  return (
    <div className="test-cases-toolbar">
      <div className="form-field filter-field filter-search">
        <label htmlFor="tc-search">Search</label>
        <input
          id="tc-search"
          type="search"
          placeholder="Search by title..."
          value={localSearch}
          onChange={(e) => setLocalSearch(e.target.value)}
        />
      </div>

      <div className="form-field filter-field">
        <label htmlFor="tc-project-filter">Project</label>
        <select
          id="tc-project-filter"
          value={projectId ?? ''}
          onChange={(e) =>
            onProjectChange(e.target.value ? Number(e.target.value) : null)
          }
        >
          <option value="">All Projects</option>
          {projects.map((p) => (
            <option key={p.id} value={p.id}>
              {p.name}
            </option>
          ))}
        </select>
      </div>

      <div className="form-field filter-field">
        <label htmlFor="tc-status-filter">Status</label>
        <select
          id="tc-status-filter"
          value={status ?? ''}
          onChange={(e) =>
            onStatusChange(
              e.target.value ? (e.target.value as TestCaseStatus) : null
            )
          }
        >
          <option value="">All Statuses</option>
          {TEST_CASE_STATUSES.map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
      </div>

      <div className="form-field filter-field">
        <label htmlFor="tc-priority-filter">Priority</label>
        <select
          id="tc-priority-filter"
          value={priority ?? ''}
          onChange={(e) =>
            onPriorityChange(
              e.target.value ? (e.target.value as TestCasePriority) : null
            )
          }
        >
          <option value="">All Priorities</option>
          {TEST_CASE_PRIORITIES.map((p) => (
            <option key={p} value={p}>
              {p}
            </option>
          ))}
        </select>
      </div>
    </div>
  );
}