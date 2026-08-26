import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { usersApi } from '../api/users';
import { extractErrorMessage } from '../api/client';
import { User, UserRole } from '../types/auth';
import { UserTable } from '../components/users/UserTable';
import { ProjectPagination } from '../components/projects/ProjectPagination';
import { ErrorMessage } from '../components/ErrorMessage';
import { USER_ROLES } from '../types/user';

const PAGE_SIZE = 10;

export function UsersPage() {
  const navigate = useNavigate();

  const [users, setUsers] = useState<User[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  const [search, setSearch] = useState('');
  const [role, setRole] = useState<UserRole | null>(null);
  const [isActive, setIsActive] = useState<boolean | null>(null);

  const [page, setPage] = useState(1);
  const [pages, setPages] = useState(0);
  const [total, setTotal] = useState(0);

  useEffect(() => {
    const loadUsers = async () => {
      setIsLoading(true);
      setError('');

      try {
        const response = await usersApi.list({
          page,
          page_size: PAGE_SIZE,
          search: search || undefined,
          role: role ?? undefined,
          is_active: isActive ?? undefined,
        });

        setUsers(response.items);
        setPages(response.pages);
        setTotal(response.total);
      } catch (err) {
        setError(extractErrorMessage(err));
        setUsers([]);
        setPages(0);
        setTotal(0);
      } finally {
        setIsLoading(false);
      }
    };

    loadUsers();
  }, [page, search, role, isActive]);

  const handleSearchChange = (value: string) => {
    setSearch(value);
    setPage(1);
  };

  const handleRoleChange = (value: UserRole | null) => {
    setRole(value);
    setPage(1);
  };

  const handleIsActiveChange = (value: boolean | null) => {
    setIsActive(value);
    setPage(1);
  };

  const handleView = (user: User) => {
    navigate(`/users/${user.id}`);
  };

  const handleEdit = (user: User) => {
    navigate(`/users/${user.id}/edit`);
  };

  const handleDelete = async (user: User) => {
    const confirmed = window.confirm(
      `Are you sure you want to delete user "${user.name}" (${user.email})?`
    );

    if (!confirmed) return;

    try {
      await usersApi.delete(user.id);
      // Refresh list after deletion
      const response = await usersApi.list({
        page,
        page_size: PAGE_SIZE,
        search: search || undefined,
        role: role ?? undefined,
        is_active: isActive ?? undefined,
      });
      setUsers(response.items);
      setPages(response.pages);
      setTotal(response.total);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  return (
    <div className="page">
      <header className="page-header">
        <h1 className="page-title">Users</h1>
        <button
          type="button"
          className="btn btn-primary"
          onClick={() => navigate('/users/new')}
        >
          Create User
        </button>
      </header>

      {error && <ErrorMessage message={error} onDismiss={() => setError('')} />}

      <div className="users-toolbar">
        <div className="form-field filter-field filter-search">
          <label htmlFor="user-search">Search</label>
          <input
            id="user-search"
            type="search"
            placeholder="Search by email or name..."
            value={search}
            onChange={(e) => handleSearchChange(e.target.value)}
          />
        </div>

        <div className="form-field filter-field">
          <label htmlFor="user-role-filter">Role</label>
          <select
            id="user-role-filter"
            value={role ?? ''}
            onChange={(e) =>
              handleRoleChange(e.target.value ? (e.target.value as UserRole) : null)
            }
          >
            <option value="">All Roles</option>
            {USER_ROLES.map((r) => (
              <option key={r} value={r}>
                {r}
              </option>
            ))}
          </select>
        </div>

        <div className="form-field filter-field">
          <label htmlFor="user-active-filter">Status</label>
          <select
            id="user-active-filter"
            value={isActive === null ? '' : String(isActive)}
            onChange={(e) => {
              if (e.target.value === '') {
                handleIsActiveChange(null);
              } else {
                handleIsActiveChange(e.target.value === 'true');
              }
            }}
          >
            <option value="">All Statuses</option>
            <option value="true">Active</option>
            <option value="false">Inactive</option>
          </select>
        </div>
      </div>

      <UserTable
        users={users}
        isLoading={isLoading}
        onView={handleView}
        onEdit={handleEdit}
        onDelete={handleDelete}
      />

      {!isLoading && users.length > 0 && (
        <ProjectPagination
          page={page}
          pages={pages}
          total={total}
          onPageChange={setPage}
        />
      )}
    </div>
  );
}