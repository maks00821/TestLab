import { apiClient } from './client';
import { DashboardQuery, DashboardResponse } from '../types/dashboard';

export const dashboardApi = {
  async get(params: DashboardQuery = {}): Promise<DashboardResponse> {
    const response = await apiClient.get<DashboardResponse>('/dashboard', {
      params,
    });
    return response.data;
  },
};