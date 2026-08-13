import { Navigate, useLocation } from 'react-router-dom';
import { useAuth } from './AuthContext';
import { Spinner } from '../components/Spinner';
import { UserRole } from '../types/auth';

interface RequireRoleProps {
  roles: UserRole[];
  children: React.ReactNode;
  fallbackPath?: string;
}

export function RequireRole({
  roles,
  children,
  fallbackPath = '/dashboard',
}: RequireRoleProps) {
  const { user, isLoading, isAuthenticated } = useAuth();
  const location = useLocation();

  if (isLoading) {
    return (
      <div className="full-page-loader">
        <Spinner />
      </div>
    );
  }

  if (!isAuthenticated || !user) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  if (!roles.includes(user.role)) {
    return <Navigate to={fallbackPath} replace />;
  }

  return <>{children}</>;
}