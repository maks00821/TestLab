import { NavLink } from 'react-router-dom';
import { useAuth } from '../auth/AuthContext';

interface SidebarItem {
  to: string;
  label: string;
  enabled: boolean;
  adminOnly?: boolean;
}

const SIDEBAR_ITEMS: SidebarItem[] = [
  { to: '/dashboard', label: 'Dashboard', enabled: true },
  { to: '/projects', label: 'Projects', enabled: true },
  { to: '/test-cases', label: 'Test Cases', enabled: false },
  { to: '/test-runs', label: 'Test Runs', enabled: false },
  { to: '/bugs', label: 'Bugs', enabled: false },
  { to: '/users', label: 'Users', enabled: false, adminOnly: true },
];

export function Sidebar() {
  const { user } = useAuth();

  const visibleItems = SIDEBAR_ITEMS.filter(
    (item) => !item.adminOnly || user?.role === 'ADMIN'
  );

  return (
    <aside className="sidebar" aria-label="Main navigation">
      <nav>
        <ul className="sidebar-list">
          {visibleItems.map((item) => {
            if (item.enabled) {
              return (
                <li key={item.to} className="sidebar-item">
                  <NavLink
                    to={item.to}
                    className={({ isActive }) =>
                      `sidebar-link ${isActive ? 'sidebar-link-active' : ''}`
                    }
                  >
                    {item.label}
                  </NavLink>
                </li>
              );
            }

            return (
              <li key={item.to} className="sidebar-item">
                <span className="sidebar-link sidebar-link-disabled" aria-disabled="true">
                  {item.label}
                </span>
              </li>
            );
          })}
        </ul>
      </nav>
    </aside>
  );
}