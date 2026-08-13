import axios, { AxiosError, AxiosInstance } from 'axios';
import { ApiErrorDetail } from '../types/auth';

const BASE_URL = import.meta.env.VITE_API_URL ?? '/api/v1';

export const apiClient: AxiosInstance = axios.create({
  baseURL: BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 15000,
});

apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token');
      if (window.location.pathname !== '/login') {
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

export function extractErrorMessage(error: unknown): string {
  if (error instanceof AxiosError) {
    if (!error.response) {
      return 'Unable to connect to server. Please check that the backend is running.';
    }

    const status = error.response.status;
    const data = error.response.data as ApiErrorDetail | undefined;

    if (data?.detail) {
      return data.detail;
    }

    if (data?.errors && data.errors.length > 0) {
      return data.errors.map((e) => e.msg).join('; ');
    }

    if (status === 401) return 'Invalid email or password.';
    if (status === 403) return 'You do not have permission to perform this action.';
    if (status === 404) return 'Requested resource was not found.';
    if (status === 409) return 'Conflict: the request could not be completed.';
    if (status === 422) return 'Invalid data. Please check the form and try again.';
    if (status >= 500) return 'An unexpected server error occurred. Please try again later.';

    return `Request failed with status ${status}.`;
  }

  if (error instanceof Error) {
    return error.message;
  }

  return 'An unexpected error occurred.';
}