import { api } from './client';

export async function getAnalyticsOverview() {
  const { data } = await api.get('/analytics/overview');
  return data;
}
