import { apiClient } from './client';
import {
  TestRun,
  TestRunCreate,
  TestRunListResponse,
  TestRunResult,
  TestRunResultCreate,
  TestRunResultUpdate,
  TestRunsQuery,
  TestRunUpdate,
} from '../types/testRun';

export const testRunsApi = {
  async list(params: TestRunsQuery = {}): Promise<TestRunListResponse> {
    const response = await apiClient.get<TestRunListResponse>('/test-runs', {
      params,
    });
    return response.data;
  },

  async getById(id: number): Promise<TestRun> {
    const response = await apiClient.get<TestRun>(`/test-runs/${id}`);
    return response.data;
  },

  async create(payload: TestRunCreate): Promise<TestRun> {
    const response = await apiClient.post<TestRun>('/test-runs', payload);
    return response.data;
  },

  async update(id: number, payload: TestRunUpdate): Promise<TestRun> {
    const response = await apiClient.patch<TestRun>(`/test-runs/${id}`, payload);
    return response.data;
  },

  async delete(id: number): Promise<void> {
    await apiClient.delete(`/test-runs/${id}`);
  },

  async listResults(testRunId: number): Promise<TestRunResult[]> {
    const response = await apiClient.get<TestRunResult[]>(
      `/test-runs/${testRunId}/results`
    );
    return response.data;
  },

  async getResult(testRunId: number, resultId: number): Promise<TestRunResult> {
    const response = await apiClient.get<TestRunResult>(
      `/test-runs/${testRunId}/results/${resultId}`
    );
    return response.data;
  },

  async createResult(
    testRunId: number,
    payload: TestRunResultCreate
  ): Promise<TestRunResult> {
    const response = await apiClient.post<TestRunResult>(
      `/test-runs/${testRunId}/results`,
      payload
    );
    return response.data;
  },

  async updateResult(
    testRunId: number,
    resultId: number,
    payload: TestRunResultUpdate
  ): Promise<TestRunResult> {
    const response = await apiClient.patch<TestRunResult>(
      `/test-runs/${testRunId}/results/${resultId}`,
      payload
    );
    return response.data;
  },

  async deleteResult(testRunId: number, resultId: number): Promise<void> {
    await apiClient.delete(`/test-runs/${testRunId}/results/${resultId}`);
  },
};