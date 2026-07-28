import { useCallback, useEffect, useState } from 'react';
import { getApiError } from '../api/client';
import { listDocuments } from '../api/documents';

export function useDocuments() {
  const [documents, setDocuments] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const refreshDocuments = useCallback(async () => {
    setLoading(true);
    setError('');

    try {
      const data = await listDocuments();
      setDocuments(data.documents || []);
      setTotal(data.total || 0);
    } catch (err) {
      setError(getApiError(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshDocuments();
  }, [refreshDocuments]);

  return { documents, total, loading, error, refreshDocuments };
}
