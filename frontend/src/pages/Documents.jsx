import { RefreshCw, UploadCloud } from 'lucide-react';
import { useRef, useState } from 'react';
import { getApiError } from '../api/client';
import { uploadDocument } from '../api/documents';
import EmptyState from '../components/EmptyState';
import LoadingState from '../components/LoadingState';
import Notification from '../components/Notification';
import PageHeader from '../components/PageHeader';
import StatusBadge from '../components/StatusBadge';
import { useDocuments } from '../hooks/useDocuments';
import { formatDate, formatNumber } from '../utils/formatters';

export default function Documents() {
  const { documents, total, loading, error, refreshDocuments } = useDocuments();
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState('');
  const [success, setSuccess] = useState('');
  const inputRef = useRef(null);

  async function handleUpload(event) {
    event.preventDefault();

    if (!selectedFile) {
      setUploadError('Choose a PDF before uploading.');
      return;
    }

    setUploading(true);
    setUploadError('');
    setSuccess('');

    try {
      const response = await uploadDocument(selectedFile);
      setSuccess(response.message || 'Document uploaded successfully.');
      setSelectedFile(null);
      if (inputRef.current) inputRef.current.value = '';
      await refreshDocuments();
    } catch (err) {
      setUploadError(getApiError(err));
    } finally {
      setUploading(false);
    }
  }

  return (
    <div>
      <PageHeader
        title="Documents"
        description="Upload PDFs and monitor the metadata used by retrieval and analysis."
        actions={
          <button
            type="button"
            onClick={refreshDocuments}
            className="inline-flex items-center gap-2 rounded-lg border border-line bg-white px-3 py-2 text-sm font-medium text-slate-700 shadow-sm hover:bg-slate-50"
          >
            <RefreshCw className="h-4 w-4" aria-hidden="true" />
            Refresh
          </button>
        }
      />

      <div className="grid gap-6 xl:grid-cols-[380px_1fr]">
        <section className="rounded-lg border border-line bg-white p-5 shadow-sm">
          <h2 className="text-base font-semibold text-ink">Upload PDF</h2>
          <p className="mt-1 text-sm text-slate-500">Files are processed immediately into chunks and vector embeddings.</p>

          <form className="mt-5 space-y-4" onSubmit={handleUpload}>
            <label className="block rounded-lg border border-dashed border-line bg-mist p-5 text-center hover:border-pine">
              <UploadCloud className="mx-auto h-9 w-9 text-pine" aria-hidden="true" />
              <span className="mt-3 block text-sm font-medium text-ink">
                {selectedFile ? selectedFile.name : 'Choose a PDF file'}
              </span>
              <span className="mt-1 block text-xs text-slate-500">Only PDF uploads are supported.</span>
              <input
                ref={inputRef}
                type="file"
                accept="application/pdf,.pdf"
                className="sr-only"
                onChange={(event) => setSelectedFile(event.target.files?.[0] || null)}
              />
            </label>

            <button
              type="submit"
              disabled={uploading}
              className="inline-flex w-full items-center justify-center gap-2 rounded-lg bg-pine px-4 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-pine/90 disabled:cursor-not-allowed disabled:opacity-60"
            >
              {uploading ? <span className="h-4 w-4 animate-spin rounded-full border-2 border-white/40 border-t-white" /> : <UploadCloud className="h-4 w-4" />}
              {uploading ? 'Uploading and processing' : 'Upload Document'}
            </button>
          </form>

          <div className="mt-4 space-y-3">
            <Notification type="success">{success}</Notification>
            <Notification type="error">{uploadError}</Notification>
          </div>
        </section>

        <section className="rounded-lg border border-line bg-white shadow-sm">
          <div className="flex items-center justify-between border-b border-line px-5 py-4">
            <div>
              <h2 className="text-base font-semibold text-ink">Document Library</h2>
              <p className="text-sm text-slate-500">{formatNumber(total)} documents indexed</p>
            </div>
          </div>

          <div className="p-5">
            {error ? <Notification type="error">{error}</Notification> : null}

            {loading ? (
              <LoadingState label="Loading documents" />
            ) : documents.length ? (
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-line text-left text-sm">
                  <thead>
                    <tr className="text-xs uppercase tracking-wide text-slate-500">
                      <th className="py-3 pr-4 font-semibold">Filename</th>
                      <th className="px-4 py-3 font-semibold">Upload Date</th>
                      <th className="px-4 py-3 font-semibold">Pages</th>
                      <th className="px-4 py-3 font-semibold">Chunks</th>
                      <th className="px-4 py-3 font-semibold">Status</th>
                      <th className="py-3 pl-4 font-semibold">Category</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-line">
                    {documents.map((document) => (
                      <tr key={document.document_id} className="align-top">
                        <td className="max-w-xs py-4 pr-4">
                          <div className="font-medium text-ink">{document.file_name}</div>
                          <div className="mt-1 break-all text-xs text-slate-500">{document.document_id}</div>
                        </td>
                        <td className="px-4 py-4 text-slate-600">{formatDate(document.upload_timestamp)}</td>
                        <td className="px-4 py-4 text-slate-600">{formatNumber(document.total_pages)}</td>
                        <td className="px-4 py-4 text-slate-600">{formatNumber(document.total_chunks)}</td>
                        <td className="px-4 py-4">
                          <StatusBadge status={document.processing_status} />
                        </td>
                        <td className="py-4 pl-4 text-slate-600">{document.category || 'Unclassified'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <EmptyState
                title="No documents uploaded"
                description="Upload your first PDF to make it available for RAG chat, summarization, comparison, and classification."
              />
            )}
          </div>
        </section>
      </div>
    </div>
  );
}
