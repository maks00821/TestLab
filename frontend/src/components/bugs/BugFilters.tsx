import { useEffect, useState } from 'react';
import { Project } from '../../types/project';
import { User } from '../../types/auth';
import {
  BugPriority,
  BugSeverity,
  BugStatus,
  BUG_PRIORITIES,
  BUG_SEVERITIES,
  BUG_STATUSES,
} from '../../types/bug';

interface BugFiltersProps {
  search: string;
  onSearchChange: (value: string) => void;
  projectId: number | null;
  onProjectChange: (value: number | null) => void;
  status: BugStatus | null;
  onStatusChange: (value: BugStatus | null) => void;
  severity: BugSeverity | null;
  onSeverityChange: (value: BugSeverity | null) => void;
  priority: BugPriority | null;
  onPriorityChange: (value: BugPriority | null) => void;
  assigneeId: number | null;
  onAssigneeChange: (value: number | null) => void;
  projects: Project[];
  users: User[];
}

export function BugFilters({
  search,
  onSearchChange,
  projectId,
  onProjectChange,
  status,
  onStatusChange,
  severity,
  onSeverityChange,
  priority,
  onPriorityChange,
  assigneeId,
  onAssigneeChange,
  projects,
  users,
}: BugFiltersProps) {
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
    <div className="bugs-toolbar">
      <div className="form-field filter-field filter-search">
        <label htmlFor="bug-search">Search</label>
        <input
          id="bug-search"
          type="search"
          placeholder="Search by title or description..."
          value={localSearch}
          onChange={(e) => setLocalSearch(e.target.value)}
        />
      </div>

      <div className="form-field filter-field">
        <label htmlFor="bug-project-filter">Project</label>
        <select
          id="bug-project-filter"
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
        <label htmlFor="bug-status-filter">Status</label>
        <select
          id="bug-status-filter"
          value={status ?? ''}
          onChange={(e) =>
            onStatusChange(e.target.value ? (e.target.value as BugStatus) : null)
          }
        >
          <option value="">All Statuses</option>
          {BUG_STATUSES.map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
      </div>

      <div className="form-field filter-field">
        <label htmlFor="bug-severity-filter">Severity</label>
        <select
          id="bug-severity-filter"
          value={severity ?? ''}
          onChange={(e) =>
            onSeverityChange(e.target.value ? (e.target.value as BugSeverity) : null)
          }
        >
          <option value="">All Severities</option>
          {BUG_SEVERITIES.map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
      </div>

      <div className="form-field filter-field">
        <label htmlFor="bug-priority-filter">Priority</label>
        <select
          id="bug-priority-filter"
          value={priority ?? ''}
          onChange={(e) =>
            onPriorityChange(e.target.value ? (e.target.value as BugPriority) : null)
          }
        >
          <option value="">All Priorities</option>
          {BUG_PRIORITIES.map((p) => (
            <option key={p} value={p}>
              {p}
            </option>
          ))}
        </select>
      </div>

      <div className="form-field filter-field">
        <label htmlFor="bug-assignee-filter">Assignee</label>
        <select
          id="bug-assignee-filter"
          value={assigneeId ?? ''}
          onChange={(e) =>
            onAssigneeChange(e.target.value ? Number(e.target.value) : null)
          }
        >
          <option value="">All Assignees</option>
          {users.map((u) => (
            <option key={u.id} value={u.id}>
              {u.name} ({u.email})
            </option>
          ))}
        </select>
      </div>
    </div>
  );
}