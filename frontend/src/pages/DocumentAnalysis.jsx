import { BarChart3, FileCheck2, GitCompareArrows, Sparkles } from 'lucide-react';
import { useMemo, useState } from 'react';
import { classifyDocument, compareDocuments, summarizeDocument } from '../api/analysis';
import { getApiError } from '../api/client';
import EmptyState from '../components/EmptyState';
import LoadingState from '../components/LoadingState';
import Notification from '../components/Notification';
import PageHeader from '../components/PageHeader';
import StatusBadge from '../components/StatusBadge';
import { useDocuments } from '../hooks/useDocuments';
import { cn, formatNumber } from '../utils/formatters';

const summaryTypes = [
  { value: 'executive', label: 'Executive' },
  { value: 'technical', label: 'Technical' },
  { value: 'bullet', label: 'Bullet' },
  { value: 'key_takeaways', label: 'Key Takeaways' },
];

const tabs = [
  { id: 'summary', label: 'Summarization', icon: Sparkles },
  { id: 'comparison', label: 'Comparison', icon: GitCompareArrows },
  { id: 'classification', label: 'Classification', icon: BarChart3 },
];

function DocumentSelect({ documents, value, onChange, multiple = false }) {
  if (multiple) {
    return (
      <div className="grid gap-2 sm:grid-cols-2">
        {documents.map((document) => (
          <label key={document.document_id} className="flex cursor-pointer items-start gap-3 rounded-lg border border-line p-3 hover:bg-mist">
            <input
              type="checkbox"
              checked={value.includes(document.document_id)}
              onChange={() =>
                onChange(
                  value.includes(document.document_id)
                    ? value.filter((id) => id !== document.document_id)
                    : [...value, document.document_id],
                )
              }
              className="mt-1 h-4 w-4 accent-pine"
            />
            <span className="min-w-0">
              <span className="block truncate text-sm font-medium text-ink">{document.file_name}</span>
              <span className="text-xs text-slate-500">
                {formatNumber(document.total_pages)} pages · {formatNumber(document.total_chunks)} chunks
              </span>
            </span>
          </label>
        ))}
      </div>
    );
  }

  return (
    <select
      value={value}
      onChange={(event) => onChange(event.target.value)}
      className="w-full rounded-lg border border-line bg-white px-3 py-2.5 text-sm outline-none focus:border-pine focus:ring-2 focus:ring-pine/15"
    >
      <option value="">Select a document</option>
      {documents.map((document) => (
        <option key={document.document_id} value={document.document_id}>
          {document.file_name}
        </option>
      ))}
    </select>
  );
}

function DocumentDetails({ document }) {
  if (!document) return null;

  return (
    <div className="grid gap-3 rounded-lg border border-line bg-mist p-4 text-sm sm:grid-cols-2 lg:grid-cols-5">
      <div>
        <div className="text-xs uppercase tracking-wide text-slate-500">Document ID</div>
        <div className="mt-1 break-all font-mono text-xs text-ink">{document.document_id}</div>
      </div>
      <div>
        <div className="text-xs uppercase tracking-wide text-slate-500">Filename</div>
        <div className="mt-1 font-medium text-ink">{document.file_name}</div>
      </div>
      <div>
        <div className="text-xs uppercase tracking-wide text-slate-500">Pages</div>
        <div className="mt-1 text-ink">{formatNumber(document.total_pages)}</div>
      </div>
      <div>
        <div className="text-xs uppercase tracking-wide text-slate-500">Chunks</div>
        <div className="mt-1 text-ink">{formatNumber(document.total_chunks)}</div>
      </div>
      <div>
        <div className="text-xs uppercase tracking-wide text-slate-500">Status</div>
        <div className="mt-1">
          <StatusBadge status={document.processing_status} />
        </div>
      </div>
    </div>
  );
}

export default function DocumentAnalysis() {
  const { documents, loading, error, refreshDocuments } = useDocuments();
  const completedDocuments = useMemo(
    () => documents.filter((document) => document.processing_status === 'COMPLETED'),
    [documents],
  );
  const [activeTab, setActiveTab] = useState('summary');
  const [summaryDoc, setSummaryDoc] = useState('');
  const [summaryType, setSummaryType] = useState('executive');
  const [summaryResult, setSummaryResult] = useState(null);
  const [comparisonDocs, setComparisonDocs] = useState([]);
  const [comparisonResult, setComparisonResult] = useState(null);
  const [classificationDoc, setClassificationDoc] = useState('');
  const [classificationResult, setClassificationResult] = useState(null);
  const [working, setWorking] = useState(false);
  const [actionError, setActionError] = useState('');

  const selectedSummaryDoc = documents.find((document) => document.document_id === summaryDoc);
  const selectedClassificationDoc = documents.find((document) => document.document_id === classificationDoc);

  async function runSummary(event) {
    event.preventDefault();
    setWorking(true);
    setActionError('');
    setSummaryResult(null);

    try {
      setSummaryResult(await summarizeDocument({ document_id: summaryDoc, summary_type: summaryType }));
    } catch (err) {
      setActionError(getApiError(err));
    } finally {
      setWorking(false);
    }
  }

  async function runComparison(event) {
    event.preventDefault();
    setWorking(true);
    setActionError('');
    setComparisonResult(null);

    try {
      setComparisonResult(await compareDocuments({ document_ids: comparisonDocs }));
    } catch (err) {
      setActionError(getApiError(err));
    } finally {
      setWorking(false);
    }
  }

  async function runClassification(event) {
    event.preventDefault();
    setWorking(true);
    setActionError('');
    setClassificationResult(null);

    try {
      const result = await classifyDocument({ document_id: classificationDoc });
      setClassificationResult(result);
      await refreshDocuments();
    } catch (err) {
      setActionError(getApiError(err));
    } finally {
      setWorking(false);
    }
  }

  return (
    <div>
      <PageHeader
        title="Document Analysis"
        description="Summarize, compare, and classify completed research documents."
      />

      {error ? <Notification type="error">{error}</Notification> : null}

      <div className="rounded-lg border border-line bg-white shadow-sm">
        <div className="flex gap-1 overflow-x-auto border-b border-line p-2">
          {tabs.map((tab) => {
            const Icon = tab.icon;
            return (
              <button
                key={tab.id}
                type="button"
                onClick={() => {
                  setActiveTab(tab.id);
                  setActionError('');
                }}
                className={cn(
                  'inline-flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium transition',
                  activeTab === tab.id ? 'bg-pine text-white' : 'text-slate-600 hover:bg-mist hover:text-ink',
                )}
              >
                <Icon className="h-4 w-4" aria-hidden="true" />
                {tab.label}
              </button>
            );
          })}
        </div>

        <div className="p-5">
          {loading ? (
            <LoadingState label="Loading documents" />
          ) : !completedDocuments.length ? (
            <EmptyState title="No completed documents" description="Analysis tools become available after a PDF has completed processing." />
          ) : (
            <div className="space-y-5">
              <Notification type="error">{actionError}</Notification>

              {activeTab === 'summary' ? (
                <div className="space-y-5">
                  <form className="grid gap-4 lg:grid-cols-[1fr_220px_auto]" onSubmit={runSummary}>
                    <DocumentSelect documents={completedDocuments} value={summaryDoc} onChange={setSummaryDoc} />
                    <select
                      value={summaryType}
                      onChange={(event) => setSummaryType(event.target.value)}
                      className="rounded-lg border border-line bg-white px-3 py-2.5 text-sm outline-none focus:border-pine focus:ring-2 focus:ring-pine/15"
                    >
                      {summaryTypes.map((type) => (
                        <option key={type.value} value={type.value}>
                          {type.label}
                        </option>
                      ))}
                    </select>
                    <button
                      type="submit"
                      disabled={working || !summaryDoc}
                      className="inline-flex items-center justify-center gap-2 rounded-lg bg-pine px-4 py-2.5 text-sm font-semibold text-white disabled:cursor-not-allowed disabled:opacity-60"
                    >
                      <Sparkles className="h-4 w-4" aria-hidden="true" />
                      Summarize
                    </button>
                  </form>

                  <DocumentDetails document={selectedSummaryDoc} />

                  {working ? <LoadingState label="Generating summary" /> : null}
                  {summaryResult ? (
                    <section className="rounded-lg border border-line bg-mist p-5">
                      <div className="mb-4 flex flex-wrap items-center gap-3 text-sm text-slate-600">
                        <span className="font-semibold text-ink">{summaryResult.document}</span>
                        <span>{summaryResult.summary_type}</span>
                        <span>{formatNumber(summaryResult.chunks_processed)} chunks</span>
                      </div>
                      <div className="whitespace-pre-wrap text-sm leading-7 text-ink">{summaryResult.summary}</div>
                    </section>
                  ) : null}
                </div>
              ) : null}

              {activeTab === 'comparison' ? (
                <div className="space-y-5">
                  <form className="space-y-4" onSubmit={runComparison}>
                    <DocumentSelect documents={completedDocuments} value={comparisonDocs} onChange={setComparisonDocs} multiple />
                    <button
                      type="submit"
                      disabled={working || comparisonDocs.length < 2}
                      className="inline-flex items-center justify-center gap-2 rounded-lg bg-pine px-4 py-2.5 text-sm font-semibold text-white disabled:cursor-not-allowed disabled:opacity-60"
                    >
                      <GitCompareArrows className="h-4 w-4" aria-hidden="true" />
                      Compare Documents
                    </button>
                  </form>

                  {working ? <LoadingState label="Comparing documents" /> : null}
                  {comparisonResult ? (
                    <section className="rounded-lg border border-line bg-mist p-5">
                      <div className="mb-4 flex flex-wrap gap-2">
                        {comparisonResult.documents?.map((document) => (
                          <span key={document.document_id} className="rounded-full bg-white px-3 py-1 text-xs text-slate-700 ring-1 ring-line">
                            {document.document}
                          </span>
                        ))}
                      </div>
                      <div className="whitespace-pre-wrap text-sm leading-7 text-ink">{comparisonResult.comparison}</div>
                    </section>
                  ) : null}
                </div>
              ) : null}

              {activeTab === 'classification' ? (
                <div className="space-y-5">
                  <form className="grid gap-4 lg:grid-cols-[1fr_auto]" onSubmit={runClassification}>
                    <DocumentSelect documents={completedDocuments} value={classificationDoc} onChange={setClassificationDoc} />
                    <button
                      type="submit"
                      disabled={working || !classificationDoc}
                      className="inline-flex items-center justify-center gap-2 rounded-lg bg-pine px-4 py-2.5 text-sm font-semibold text-white disabled:cursor-not-allowed disabled:opacity-60"
                    >
                      <FileCheck2 className="h-4 w-4" aria-hidden="true" />
                      Classify
                    </button>
                  </form>

                  <DocumentDetails document={selectedClassificationDoc} />

                  {working ? <LoadingState label="Classifying document" /> : null}
                  {classificationResult ? (
                    <section className="grid gap-4 rounded-lg border border-line bg-mist p-5 sm:grid-cols-2">
                      <div>
                        <div className="text-xs uppercase tracking-wide text-slate-500">Predicted Category</div>
                        <div className="mt-2 text-2xl font-semibold text-ink">{classificationResult.category}</div>
                      </div>
                      <div>
                        <div className="text-xs uppercase tracking-wide text-slate-500">Confidence</div>
                        <div className="mt-2 text-2xl font-semibold text-ink">
                          {classificationResult.confidence != null
                            ? `${Math.round(Number(classificationResult.confidence) * 100)}%`
                            : 'Not returned'}
                        </div>
                      </div>
                    </section>
                  ) : null}
                </div>
              ) : null}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
