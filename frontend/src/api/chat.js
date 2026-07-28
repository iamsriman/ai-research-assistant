import { api } from './client';

export async function askQuestion(payload) {
  const { data } = await api.post('/chat/ask', payload);
  return data;
}

export async function getConversationHistory(sessionId) {
  const { data } = await api.get(`/chat/history/${sessionId}`);
  return data;
}

export async function clearConversationHistory(sessionId) {
  const { data } = await api.delete(`/chat/history/${sessionId}`);
  return data;
}
