import { apiClient } from './client';
import {
  TestCase,
  TestCaseCreate,
  TestCaseListResponse,
  TestCasesQuery,
  TestCaseUpdate,
} from '../types/testCase';

export const testCasesApi = {
  async list(params: TestCasesQuery = {}): Promise<TestCaseListResponse> {
    const response = await apiClient.get<TestCaseListResponse>('/test-cases', {
      params,
    });
    return response.data;
  },

  async getById(id: number): Promise<TestCase> {
    const response = await apiClient.get<TestCase>(`/test-cases/${id}`);
    return response.data;
  },

  async create(payload: TestCaseCreate): Promise<TestCase> {
    const response = await apiClient.post<TestCase>('/test-cases', payload);
    return response.data;
  },

  async update(id: number, payload: TestCaseUpdate): Promise<TestCase> {
    const response = await apiClient.patch<TestCase>(`/test-cases/${id}`, payload);
    return response.data;
  },

  async delete(id: number): Promise<void> {
    await apiClient.delete(`/test-cases/${id}`);
  },
};