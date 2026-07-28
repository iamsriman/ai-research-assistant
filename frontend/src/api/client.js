import axios from 'axios';

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000',
  timeout: 120000,
});

export function getApiError(error) {
  const detail = error?.response?.data?.detail;

  if (typeof detail === 'string') {
    return detail;
  }

  if (detail?.message) {
    const documents = Array.isArray(detail.documents)
      ? ` ${detail.documents.join(', ')}`
      : '';
    return `${detail.message}${documents}`;
  }

  if (Array.isArray(detail)) {
    return detail.map((item) => item.msg || JSON.stringify(item)).join(', ');
  }

  return error?.message || 'Something went wrong.';
}
