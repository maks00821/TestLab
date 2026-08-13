import { apiClient } from './client';
import {
  Project,
  ProjectCreate,
  ProjectListResponse,
  ProjectsQuery,
  ProjectUpdate,
} from '../types/project';

export const projectsApi = {
  async list(params: ProjectsQuery = {}): Promise<ProjectListResponse> {
    const response = await apiClient.get<ProjectListResponse>('/projects', {
      params,
    });
    return response.data;
  },

  async getById(id: number): Promise<Project> {
    const response = await apiClient.get<Project>(`/projects/${id}`);
    return response.data;
  },

  async create(payload: ProjectCreate): Promise<Project> {
    const response = await apiClient.post<Project>('/projects', payload);
    return response.data;
  },

  async update(id: number, payload: ProjectUpdate): Promise<Project> {
    const response = await apiClient.patch<Project>(`/projects/${id}`, payload);
    return response.data;
  },

  async delete(id: number): Promise<void> {
    await apiClient.delete(`/projects/${id}`);
  },
};