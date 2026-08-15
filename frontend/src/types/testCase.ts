export type TestCasePriority = 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
export type TestCaseStatus = 'DRAFT' | 'ACTIVE' | 'DEPRECATED';

export const TEST_CASE_PRIORITIES: TestCasePriority[] = [
  'LOW',
  'MEDIUM',
  'HIGH',
  'CRITICAL',
];

export const TEST_CASE_STATUSES: TestCaseStatus[] = [
  'DRAFT',
  'ACTIVE',
  'DEPRECATED',
];

export interface TestCase {
  id: number;
  project_id: number;
  title: string;
  description: string | null;
  priority: TestCasePriority;
  status: TestCaseStatus;
  preconditions: string | null;
  expected_result: string;
  author_id: number;
  created_at: string;
  updated_at: string;
}

export interface TestCaseCreate {
  project_id: number;
  title: string;
  description?: string | null;
  priority: TestCasePriority;
  status?: TestCaseStatus;
  preconditions?: string | null;
  expected_result: string;
}

export interface TestCaseUpdate {
  title?: string;
  description?: string | null;
  priority?: TestCasePriority;
  status?: TestCaseStatus;
  preconditions?: string | null;
  expected_result?: string;
}

export interface TestCasesQuery {
  page?: number;
  page_size?: number;
  search?: string;
  project_id?: number;
  status?: TestCaseStatus;
  priority?: TestCasePriority;
}

export interface TestCaseListResponse {
  items: TestCase[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}