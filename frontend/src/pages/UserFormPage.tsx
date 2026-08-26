import { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { usersApi } from '../api/users';
import { extractErrorMessage } from '../api/client';
import { User } from '../types/auth';
import { UserCreate, UserUpdate } from '../types/user';
import { UserForm } from '../components/users/UserForm';
import { ErrorMessage } from '../components/ErrorMessage';
import { Spinner } from '../components/Spinner';

export function UserFormPage() {
  const navigate = useNavigate();
  const { id } = useParams<{ id: string }>();

  const isEdit = Boolean(id);
  const userId = id ? parseInt(id, 10) : null;

  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(isEdit);
  const [loadError, setLoadError] = useState('');

  useEffect(() => {
    if (!isEdit || !userId) return;

    const loadUser = async () => {
      setIsLoading(true);
      setLoadError('');

      try {
        const loadedUser = await usersApi.getById(userId);
        setUser(loadedUser);
      } catch (err) {
        setLoadError(extractErrorMessage(err));
      } finally {
        setIsLoading(false);
      }
    };

    loadUser();
  }, [isEdit, userId]);

  const handleSubmit = async (data: UserCreate | UserUpdate) => {
    try {
      if (isEdit && userId) {
        await usersApi.update(userId, data as UserUpdate);
        navigate(`/users/${userId}`);
      } else {
        const created = await usersApi.create(data as UserCreate);
        navigate(`/users/${created.id}`);
      }
    } catch (err) {
      throw extractErrorMessage(err);
    }
  };

  const handleCancel = () => {
    if (isEdit && userId) {
      navigate(`/users/${userId}`);
    } else {
      navigate('/users');
    }
  };

  if (isEdit && isLoading) {
    return (
      <div className="full-page-loader">
        <Spinner />
      </div>
    );
  }

  if (isEdit && loadError) {
    return (
      <div className="page">
        <h1 className="page-title">Edit User</h1>
        <ErrorMessage message={loadError} />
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

  if (isEdit && !user) {
    return null;
  }

  return (
    <div className="page">
      <UserForm
        mode={isEdit ? 'edit' : 'create'}
        initialData={user ?? undefined}
        onSubmit={handleSubmit}
        onCancel={handleCancel}
      />
    </div>
  );
}