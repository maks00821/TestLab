import { BugSeverity } from '../../types/bug';

interface BugSeverityBadgeProps {
  severity: BugSeverity;
}

export function BugSeverityBadge({ severity }: BugSeverityBadgeProps) {
  const className = `status-badge bug-severity-${severity.toLowerCase()}`;
  return <span className={className}>{severity}</span>;
}