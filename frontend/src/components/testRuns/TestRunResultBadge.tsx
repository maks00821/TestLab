import { TestRunResultStatus } from '../../types/testRun';

interface TestRunResultBadgeProps {
  status: TestRunResultStatus;
}

export function TestRunResultBadge({ status }: TestRunResultBadgeProps) {
  const className = `status-badge trr-status-${status.toLowerCase().replace('_', '-')}`;
  return <span className={className}>{status}</span>;
}