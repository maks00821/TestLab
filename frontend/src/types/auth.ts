export type UserRole = 'ADMIN' | 'MANAGER' | 'QA' | 'VIEWER';

export interface User {
  id: number;
  email: string;
  name: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface ApiErrorDetail {
  detail?: string;
  errors?: Array<{
    loc: (string | number)[];
    msg: string;
    type: string;
  }>;
}