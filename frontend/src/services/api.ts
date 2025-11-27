/**
 * API service for backend communication
 */

import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: `${API_BASE_URL}/api/v1`,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Run management
export const createRun = async (data: any) => {
  const response = await api.post('/runs', data);
  return response.data;
};

export const getRun = async (runId: string) => {
  const response = await api.get(`/runs/${runId}`);
  return response.data;
};

export const listRuns = async (userId?: string) => {
  const response = await api.get('/runs', {
    params: { user_id: userId },
  });
  return response.data;
};

// Problem statement
export const parseProblemStatement = async (data: any) => {
  const response = await api.post('/ps/parse', data);
  return response.data;
};

export const generateProblemStatements = async (data: any) => {
  const response = await api.post('/ps/generate', data);
  return response.data;
};

// Dataset operations
export const searchDatasets = async (data: any) => {
  const response = await api.post('/data/search', data);
  return response.data;
};

export const downloadDataset = async (data: any) => {
  const response = await api.post('/data/download', data);
  return response.data;
};

// Health check
export const healthCheck = async () => {
  const response = await axios.get(`${API_BASE_URL}/health`);
  return response.data;
};

// Run status and logs
export const getRunStatus = async (runId: string) => {
  const response = await api.get(`/runs/${runId}/status`);
  return response.data;
};

export const getRunLogs = async (runId: string, agentName?: string) => {
  const params = agentName ? { agent_name: agentName } : {};
  const response = await api.get(`/runs/${runId}/logs`, { params });
  return response.data;
};

export const getRunResults = async (runId: string) => {
  const response = await api.get(`/runs/${runId}/results`);
  return response.data;
};

export default api;
