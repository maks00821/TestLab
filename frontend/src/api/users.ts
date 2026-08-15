import { apiClient } from './client';
import { User } from '../types/auth';

export interface UsersQuery {
  page?: number;
  page_size?: number;
  search?: string;
  role?: string;
  is_active?: boolean;
}

export interface UserListResponse {
  items: User[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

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
};