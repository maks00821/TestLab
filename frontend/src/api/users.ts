import { apiClient } from './client';
import { User } from '../types/auth';
import {
  UserCreate,
  UserListResponse,
  UsersQuery,
  UserUpdate,
} from '../types/user';

export const usersApi = {
  async list(params: UsersQuery = {}): Promise<UserListResponse> {
    const response = await apiClient.get<UserListResponse>('/users', {
      params,
    });
    return response.data;
  },

  async getById(id: number): Promise<User> {
    const response = await apiClient.get<User>(`/users/${id}`);
    return response.data;
  },

  async create(payload: UserCreate): Promise<User> {
    const response = await apiClient.post<User>('/users', payload);
    return response.data;
  },

  async update(id: number, payload: UserUpdate): Promise<User> {
    const response = await apiClient.patch<User>(`/users/${id}`, payload);
    return response.data;
  },

  async delete(id: number): Promise<void> {
    await apiClient.delete(`/users/${id}`);
  },
};