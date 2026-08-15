import { BugPriority } from '../../types/bug';

interface BugPriorityBadgeProps {
  priority: BugPriority;
}

export function BugPriorityBadge({ priority }: BugPriorityBadgeProps) {
  const className = `priority-badge priority-${priority.toLowerCase()}`;
  return <span className={className}>{priority}</span>;
}