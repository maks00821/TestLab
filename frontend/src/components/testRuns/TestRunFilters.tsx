import { useEffect, useState } from 'react';
import { Project } from '../../types/project';
import { TestRunStatus, TEST_RUN_STATUSES } from '../../types/testRun';

interface TestRunFiltersProps {
  search: string;
  onSearchChange: (value: string) => void;
  projectId: number | null;
  onProjectChange: (value: number | null) => void;
  status: TestRunStatus | null;
  onStatusChange: (value: TestRunStatus | null) => void;
  projects: Project[];
}

export function TestRunFilters({
  search,
  onSearchChange,
  projectId,
  onProjectChange,
  status,
  onStatusChange,
  projects,
}: TestRunFiltersProps) {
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
    <div className="test-runs-toolbar">
      <div className="form-field filter-field filter-search">
        <label htmlFor="tr-search">Search</label>
        <input
          id="tr-search"
          type="search"
          placeholder="Search by name..."
          value={localSearch}
          onChange={(e) => setLocalSearch(e.target.value)}
        />
      </div>

      <div className="form-field filter-field">
        <label htmlFor="tr-project-filter">Project</label>
        <select
          id="tr-project-filter"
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
        <label htmlFor="tr-status-filter">Status</label>
        <select
          id="tr-status-filter"
          value={status ?? ''}
          onChange={(e) =>
            onStatusChange(
              e.target.value ? (e.target.value as TestRunStatus) : null
            )
          }
        >
          <option value="">All Statuses</option>
          {TEST_RUN_STATUSES.map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
      </div>
    </div>
  );
}