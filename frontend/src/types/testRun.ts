export type TestRunStatus = 'CREATED' | 'RUNNING' | 'COMPLETED' | 'FAILED' | 'CANCELLED';
export type TestRunResultStatus = 'PASSED' | 'FAILED' | 'BLOCKED' | 'SKIPPED' | 'NOT_RUN';

export const TEST_RUN_STATUSES: TestRunStatus[] = [
  'CREATED',
  'RUNNING',
  'COMPLETED',
  'FAILED',
  'CANCELLED',
];

export const TEST_RUN_RESULT_STATUSES: TestRunResultStatus[] = [
  'PASSED',
  'FAILED',
  'BLOCKED',
  'SKIPPED',
  'NOT_RUN',
];

export interface TestRun {
  id: number;
  project_id: number;
  name: string;
  description: string | null;
  status: TestRunStatus;
  started_at: string | null;
  finished_at: string | null;
  created_by: number;
  created_at: string;
  updated_at: string;
}

export interface TestRunCreate {
  project_id: number;
  name: string;
  description?: string | null;
}

export interface TestRunUpdate {
  name?: string;
  description?: string | null;
  status?: TestRunStatus;
}

export interface TestRunsQuery {
  page?: number;
  page_size?: number;
  search?: string;
  project_id?: number;
  status?: TestRunStatus;
}

export interface TestRunListResponse {
  items: TestRun[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export interface TestRunResult {
  id: number;
  test_run_id: number;
  test_case_id: number;
  status: TestRunResultStatus;
  actual_result: string | null;
  comment: string | null;
  started_at: string | null;
  finished_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface TestRunResultCreate {
  test_case_id: number;
  status?: TestRunResultStatus;
  actual_result?: string | null;
  comment?: string | null;
}

export interface TestRunResultUpdate {
  status?: TestRunResultStatus;
  actual_result?: string | null;
  comment?: string | null;
}