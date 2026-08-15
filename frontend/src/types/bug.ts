export type BugPriority = 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
export type BugSeverity = 'TRIVIAL' | 'MINOR' | 'MAJOR' | 'CRITICAL';
export type BugStatus = 'OPEN' | 'IN_PROGRESS' | 'RESOLVED' | 'CLOSED' | 'REOPENED';

export const BUG_PRIORITIES: BugPriority[] = [
  'LOW',
  'MEDIUM',
  'HIGH',
  'CRITICAL',
];

export const BUG_SEVERITIES: BugSeverity[] = [
  'TRIVIAL',
  'MINOR',
  'MAJOR',
  'CRITICAL',
];

export const BUG_STATUSES: BugStatus[] = [
  'OPEN',
  'IN_PROGRESS',
  'RESOLVED',
  'CLOSED',
  'REOPENED',
];

export interface Bug {
  id: number;
  title: string;
  description: string | null;
  project_id: number;
  test_case_id: number | null;
  test_run_id: number | null;
  reporter_id: number;
  assignee_id: number | null;
  priority: BugPriority;
  severity: BugSeverity;
  status: BugStatus;
  created_at: string;
  updated_at: string;
}

export interface BugCreate {
  title: string;
  description?: string | null;
  project_id: number;
  test_case_id?: number | null;
  test_run_id?: number | null;
  assignee_id?: number | null;
  priority: BugPriority;
  severity: BugSeverity;
}

export interface BugUpdate {
  title?: string;
  description?: string | null;
  assignee_id?: number | null;
  priority?: BugPriority;
  severity?: BugSeverity;
}

export interface BugStatusUpdate {
  status: BugStatus;
}

export interface BugAssigneeUpdate {
  assignee_id: number | null;
}

export interface BugsQuery {
  page?: number;
  page_size?: number;
  search?: string;
  project_id?: number;
  test_case_id?: number;
  test_run_id?: number;
  reporter_id?: number;
  assignee_id?: number;
  status?: BugStatus;
  priority?: BugPriority;
  severity?: BugSeverity;
}

export interface BugListResponse {
  items: Bug[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}