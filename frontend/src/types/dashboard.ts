export interface TestCaseStatistics {
  total: number;
  draft: number;
  active: number;
  deprecated: number;
}

export interface TestRunStatistics {
  total: number;
  created: number;
  running: number;
  completed: number;
  failed: number;
  cancelled: number;
}

export interface TestRunResultStatistics {
  total: number;
  passed: number;
  failed: number;
  blocked: number;
  skipped: number;
  not_run: number;
}

export interface BugStatusStatistics {
  open: number;
  in_progress: number;
  resolved: number;
  closed: number;
  reopened: number;
}

export interface BugSeverityStatistics {
  trivial: number;
  minor: number;
  major: number;
  critical: number;
}

export interface BugPriorityStatistics {
  low: number;
  medium: number;
  high: number;
  critical: number;
}

export interface BugStatistics {
  total: number;
  by_status: BugStatusStatistics;
  by_severity: BugSeverityStatistics;
  by_priority: BugPriorityStatistics;
}

export interface DashboardResponse {
  total_projects: number;
  active_projects: number;
  total_test_cases: number;
  total_test_runs: number;
  total_bugs: number;
  test_cases: TestCaseStatistics;
  test_runs: TestRunStatistics;
  test_run_results: TestRunResultStatistics;
  bugs: BugStatistics;
}

export interface DashboardQuery {
  project_id?: number;
}