import { TestRunStatus } from '../../types/testRun';

interface TestRunStatusBadgeProps {
  status: TestRunStatus;
}

export function TestRunStatusBadge({ status }: TestRunStatusBadgeProps) {
  const className = `status-badge tr-status-${status.toLowerCase()}`;
  return <span className={className}>{status}</span>;
}