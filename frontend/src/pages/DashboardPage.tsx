import { useAuth } from '../auth/AuthContext';

export function DashboardPage() {
  const { user } = useAuth();

  if (!user) {
    return null;
  }

  return (
    <div className="page">
      <header className="page-header">
        <h1 className="page-title">Dashboard</h1>
        <p className="page-subtitle">Welcome back, {user.name}.</p>
      </header>

      <section className="dashboard-card">
        <h2 className="dashboard-card-title">Current user</h2>
        <dl className="dashboard-user-info">
          <div className="dashboard-user-row">
            <dt>Name</dt>
            <dd>{user.name}</dd>
          </div>
          <div className="dashboard-user-row">
            <dt>Email</dt>
            <dd>{user.email}</dd>
          </div>
          <div className="dashboard-user-row">
            <dt>Role</dt>
            <dd>{user.role}</dd>
          </div>
          <div className="dashboard-user-row">
            <dt>Status</dt>
            <dd>{user.is_active ? 'Active' : 'Inactive'}</dd>
          </div>
        </dl>
      </section>

      <section className="dashboard-card dashboard-card-notice">
        <h2 className="dashboard-card-title">Coming soon</h2>
        <p className="dashboard-placeholder-text">
          Dashboard statistics (Projects, Test Cases, Test Runs, Bugs) will be implemented
          in Phase 4.6.
        </p>
      </section>
    </div>
  );
}