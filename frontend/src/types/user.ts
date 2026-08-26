import { User, UserRole } from './auth';

export interface UserCreate {
  email: string;
  name: string;
  password: string;
  role: UserRole;
  is_active?: boolean;
}

export interface UserUpdate {
  name?: string;
  role?: UserRole;
  is_active?: boolean;
  password?: string;
}

export interface UserListResponse {
  items: User[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export interface UsersQuery {
  page?: number;
  page_size?: number;
  search?: string;
  role?: UserRole;
  is_active?: boolean;
}

export const USER_ROLES: UserRole[] = ['ADMIN', 'MANAGER', 'QA', 'VIEWER'];