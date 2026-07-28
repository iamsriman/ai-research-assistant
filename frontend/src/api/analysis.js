import { api } from './client';

export async function summarizeDocument(payload) {
  const { data } = await api.post('/analysis/summarize', payload);
  return data;
}

export async function compareDocuments(payload) {
  const { data } = await api.post('/analysis/compare', payload);
  return data;
}

export async function classifyDocument(payload) {
  const { data } = await api.post('/analysis/classify', payload);
  return data;
}
