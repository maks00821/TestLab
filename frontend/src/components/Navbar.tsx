import { useAuth } from '../auth/AuthContext';

export function Navbar() {
  const { user, logout } = useAuth();

  return (
    <header className="navbar">
      <div className="navbar-brand">
        <span className="navbar-logo">◆</span>
        <span className="navbar-title">TestLab</span>
      </div>

      {user && (
        <div className="navbar-user">
          <div className="navbar-user-info">
            <span className="navbar-user-name">{user.name}</span>
            <span className="navbar-user-role">{user.role}</span>
          </div>
          <button
            type="button"
            className="btn btn-secondary"
            onClick={logout}
            aria-label="Logout"
          >
            Logout
          </button>
        </div>
      )}
    </header>
  );
}