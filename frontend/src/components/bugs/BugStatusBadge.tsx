import { BugStatus } from '../../types/bug';

interface BugStatusBadgeProps {
  status: BugStatus;
}

export function BugStatusBadge({ status }: BugStatusBadgeProps) {
  const className = `status-badge bug-status-${status.toLowerCase().replace('_', '-')}`;
  return <span className={className}>{status}</span>;
}