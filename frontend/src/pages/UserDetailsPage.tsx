import { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { usersApi } from '../api/users';
import { extractErrorMessage } from '../api/client';
import { useAuth } from '../auth/AuthContext';
import { User } from '../types/auth';
import { ErrorMessage } from '../components/ErrorMessage';
import { Spinner } from '../components/Spinner';

function formatDateTime(isoString: string): string {
  const date = new Date(isoString);
  return date.toLocaleString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

export function UserDetailsPage() {
  const navigate = useNavigate();
  const { id } = useParams<{ id: string }>();
  const { user: currentUser } = useAuth();

  const userId = id ? parseInt(id, 10) : null;

  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [deleteError, setDeleteError] = useState('');

  const isSelf = currentUser?.id === userId;

  useEffect(() => {
    if (!userId) return;

    const loadUser = async () => {
      setIsLoading(true);
      setError('');

      try {
        const loadedUser = await usersApi.getById(userId);
        setUser(loadedUser);
      } catch (err) {
        setError(extractErrorMessage(err));
      } finally {
        setIsLoading(false);
      }
    };

    loadUser();
  }, [userId]);

  const handleDelete = async () => {
    if (!userId || !user) return;

    const confirmed = window.confirm(
      `Are you sure you want to delete user "${user.name}" (${user.email})?`
    );

    if (!confirmed) return;

    try {
      await usersApi.delete(userId);
      navigate('/users');
    } catch (err) {
      setDeleteError(extractErrorMessage(err));
    }
  };

  if (isLoading) {
    return (
      <div className="full-page-loader">
        <Spinner />
      </div>
    );
  }

  if (error) {
    return (
      <div className="page">
        <h1 className="page-title">User Details</h1>
        <ErrorMessage message={error} />
        <button
          type="button"
          className="btn btn-secondary"
          onClick={() => navigate('/users')}
        >
          Back to Users
        </button>
      </div>
    );
  }

  if (!user) {
    return null;
  }

  return (
    <div className="page">
      <header className="page-header">
        <h1 className="page-title">{user.name}</h1>
        <button
          type="button"
          className="btn btn-secondary"
          onClick={() => navigate('/users')}
        >
          Back to Users
        </button>
      </header>

      {deleteError && (
        <ErrorMessage message={deleteError} onDismiss={() => setDeleteError('')} />
      )}

      <div className="details-card">
        <div className="details-row">
          <span className="details-label">ID</span>
          <span className="details-value">#{user.id}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Name</span>
          <span className="details-value">{user.name}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Email</span>
          <span className="details-value">{user.email}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Role</span>
          <span className="details-value">
            <span className={`status-badge user-role-${user.role.toLowerCase()}`}>
              {user.role}
            </span>
          </span>
        </div>
        <div className="details-row">
          <span className="details-label">Status</span>
          <span className="details-value">
            <span
              className={`status-badge ${
                user.is_active ? 'status-active' : 'status-inactive'
              }`}
            >
              {user.is_active ? 'Active' : 'Inactive'}
            </span>
          </span>
        </div>
        <div className="details-row">
          <span className="details-label">Created</span>
          <span className="details-value">{formatDateTime(user.created_at)}</span>
        </div>
        <div className="details-row">
          <span className="details-label">Updated</span>
          <span className="details-value">{formatDateTime(user.updated_at)}</span>
        </div>
      </div>

      <div className="details-actions">
        <button
          type="button"
          className="btn btn-secondary"
          onClick={() => navigate(`/users/${user.id}/edit`)}
        >
          Edit
        </button>
        {!isSelf && (
          <button type="button" className="btn btn-danger" onClick={handleDelete}>
            Delete
          </button>
        )}
      </div>

      {isSelf && (
        <p className="field-hint" style={{ marginTop: '12px' }}>
          You cannot delete your own account.
        </p>
      )}
    </div>
  );
}