import { apiClient } from './client';
import {
  Bug,
  BugAssigneeUpdate,
  BugCreate,
  BugListResponse,
  BugsQuery,
  BugStatusUpdate,
  BugUpdate,
} from '../types/bug';

export const bugsApi = {
  async list(params: BugsQuery = {}): Promise<BugListResponse> {
    const response = await apiClient.get<BugListResponse>('/bugs', {
      params,
    });
    return response.data;
  },

  async getById(id: number): Promise<Bug> {
    const response = await apiClient.get<Bug>(`/bugs/${id}`);
    return response.data;
  },

  async create(payload: BugCreate): Promise<Bug> {
    const response = await apiClient.post<Bug>('/bugs', payload);
    return response.data;
  },

  async update(id: number, payload: BugUpdate): Promise<Bug> {
    const response = await apiClient.patch<Bug>(`/bugs/${id}`, payload);
    return response.data;
  },

  async delete(id: number): Promise<void> {
    await apiClient.delete(`/bugs/${id}`);
  },

  async updateStatus(id: number, payload: BugStatusUpdate): Promise<Bug> {
    const response = await apiClient.patch<Bug>(`/bugs/${id}/status`, payload);
    return response.data;
  },

  async updateAssignee(id: number, payload: BugAssigneeUpdate): Promise<Bug> {
    const response = await apiClient.patch<Bug>(`/bugs/${id}/assignee`, payload);
    return response.data;
  },
};