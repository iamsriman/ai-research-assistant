import { Bot, Eraser, Send, UserRound } from 'lucide-react';
import { useEffect, useMemo, useRef, useState } from 'react';
import { askQuestion, clearConversationHistory, getConversationHistory } from '../api/chat';
import { getApiError } from '../api/client';
import EmptyState from '../components/EmptyState';
import LoadingState from '../components/LoadingState';
import Notification from '../components/Notification';
import PageHeader from '../components/PageHeader';
import StatusBadge from '../components/StatusBadge';
import { useDocuments } from '../hooks/useDocuments';
import { cn, createSessionId, formatDate } from '../utils/formatters';

const SESSION_KEY = 'research-assistant-session-id';
const MESSAGE_KEY = 'research-assistant-messages';

function getStoredSessionId() {
  const existing = sessionStorage.getItem(SESSION_KEY);
  if (existing) return existing;

  const created = createSessionId();
  sessionStorage.setItem(SESSION_KEY, created);
  return created;
}

function SourceList({ sources }) {
  if (!sources?.length) return null;

  return (
    <div className="mt-4 rounded-lg border border-line bg-white/70 p-3">
      <div className="text-xs font-semibold uppercase tracking-wide text-slate-500">Sources</div>
      <div className="mt-2 flex flex-wrap gap-2">
        {sources.map((source, index) => (
          <span
            key={`${source.document_id}-${source.page_number}-${index}`}
            className="rounded-full bg-mist px-3 py-1 text-xs text-slate-700 ring-1 ring-line"
          >
            {source.document || source.file_name || 'Document'} · page {source.page_number ?? 'n/a'}
          </span>
        ))}
      </div>
    </div>
  );
}

function ChatMessage({ message }) {
  const isUser = message.role === 'user';
  const Icon = isUser ? UserRound : Bot;

  return (
    <div className={cn('flex gap-3', isUser ? 'justify-end' : 'justify-start')}>
      {!isUser ? (
        <div className="mt-1 flex h-8 w-8 flex-none items-center justify-center rounded-full bg-pine text-white">
          <Icon className="h-4 w-4" aria-hidden="true" />
        </div>
      ) : null}

      <div className={cn('max-w-[86%] rounded-lg px-4 py-3 shadow-sm', isUser ? 'bg-pine text-white' : 'border border-line bg-white text-ink')}>
        <div className="whitespace-pre-wrap text-sm leading-6">{message.content}</div>
        {message.created_at ? (
          <div className={cn('mt-2 text-xs', isUser ? 'text-white/70' : 'text-slate-400')}>
            {formatDate(message.created_at)}
          </div>
        ) : null}
        <SourceList sources={message.sources} />
      </div>

      {isUser ? (
        <div className="mt-1 flex h-8 w-8 flex-none items-center justify-center rounded-full bg-coral text-white">
          <Icon className="h-4 w-4" aria-hidden="true" />
        </div>
      ) : null}
    </div>
  );
}

export default function ResearchChat() {
  const { documents, loading: loadingDocuments, error: documentError } = useDocuments();
  const completedDocuments = useMemo(
    () => documents.filter((document) => document.processing_status === 'COMPLETED'),
    [documents],
  );
  const [sessionId, setSessionId] = useState('');
  const [messages, setMessages] = useState([]);
  const [selectedIds, setSelectedIds] = useState([]);
  const [question, setQuestion] = useState('');
  const [topK, setTopK] = useState(5);
  const [loadingHistory, setLoadingHistory] = useState(true);
  const [asking, setAsking] = useState(false);
  const [error, setError] = useState('');
  const bottomRef = useRef(null);

  useEffect(() => {
    const id = getStoredSessionId();
    setSessionId(id);

    const localMessages = JSON.parse(sessionStorage.getItem(MESSAGE_KEY) || '[]');
    if (localMessages.length) {
      setMessages(localMessages);
      setLoadingHistory(false);
      return;
    }

    async function loadHistory() {
      setLoadingHistory(true);

      try {
        const history = await getConversationHistory(id);
        setMessages(history.messages || []);
      } catch {
        setMessages([]);
      } finally {
        setLoadingHistory(false);
      }
    }

    loadHistory();
  }, []);

  useEffect(() => {
    if (messages.length) {
      sessionStorage.setItem(MESSAGE_KEY, JSON.stringify(messages));
    }
  }, [messages]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, asking]);

  function toggleDocument(documentId) {
    setSelectedIds((current) =>
      current.includes(documentId)
        ? current.filter((id) => id !== documentId)
        : [...current, documentId],
    );
  }

  async function handleSubmit(event) {
    event.preventDefault();

    const trimmedQuestion = question.trim();
    if (!trimmedQuestion || asking) return;

    const userMessage = {
      role: 'user',
      content: trimmedQuestion,
      created_at: new Date().toISOString(),
    };

    setMessages((current) => [...current, userMessage]);
    setQuestion('');
    setAsking(true);
    setError('');

    try {
      const response = await askQuestion({
        session_id: sessionId,
        question: trimmedQuestion,
        document_ids: selectedIds.length ? selectedIds : null,
        top_k: Number(topK),
      });

      setMessages((current) => [
        ...current,
        {
          role: 'assistant',
          content: response.answer || 'No answer returned.',
          sources: response.sources || [],
          created_at: new Date().toISOString(),
        },
      ]);
    } catch (err) {
      setError(getApiError(err));
      setMessages((current) => [
        ...current,
        {
          role: 'assistant',
          content: 'I could not complete that request. Check the error message above and try again.',
          sources: [],
          created_at: new Date().toISOString(),
        },
      ]);
    } finally {
      setAsking(false);
    }
  }

  async function handleClear() {
    setMessages([]);
    sessionStorage.removeItem(MESSAGE_KEY);
    setError('');

    if (sessionId) {
      try {
        await clearConversationHistory(sessionId);
      } catch {
        // The local session still clears even if the backend history was already gone.
      }
    }
  }

  return (
    <div>
      <PageHeader
        title="Research Chat"
        description="Ask grounded follow-up questions with source citations from your indexed PDFs."
        actions={
          <button
            type="button"
            onClick={handleClear}
            className="inline-flex items-center gap-2 rounded-lg border border-line bg-white px-3 py-2 text-sm font-medium text-slate-700 shadow-sm hover:bg-slate-50"
          >
            <Eraser className="h-4 w-4" aria-hidden="true" />
            Clear
          </button>
        }
      />

      <div className="grid min-h-[calc(100vh-160px)] gap-6 xl:grid-cols-[340px_1fr]">
        <aside className="rounded-lg border border-line bg-white p-5 shadow-sm">
          <div>
            <h2 className="text-base font-semibold text-ink">Retrieval Scope</h2>
            <p className="mt-1 text-sm text-slate-500">Select documents or leave all unchecked to search the full index.</p>
          </div>

          <label className="mt-5 block text-sm font-medium text-ink">
            Top K results
            <input
              type="range"
              min="1"
              max="20"
              value={topK}
              onChange={(event) => setTopK(event.target.value)}
              className="mt-3 w-full accent-pine"
            />
            <span className="mt-1 block text-xs text-slate-500">{topK} chunks</span>
          </label>

          <div className="mt-5 border-t border-line pt-5">
            {documentError ? <Notification type="error">{documentError}</Notification> : null}

            {loadingDocuments ? (
              <LoadingState label="Loading documents" />
            ) : completedDocuments.length ? (
              <div className="space-y-2">
                {completedDocuments.map((document) => (
                  <label
                    key={document.document_id}
                    className="flex cursor-pointer items-start gap-3 rounded-lg border border-line p-3 hover:bg-mist"
                  >
                    <input
                      type="checkbox"
                      checked={selectedIds.includes(document.document_id)}
                      onChange={() => toggleDocument(document.document_id)}
                      className="mt-1 h-4 w-4 rounded border-line text-pine accent-pine"
                    />
                    <span className="min-w-0">
                      <span className="block truncate text-sm font-medium text-ink">{document.file_name}</span>
                      <span className="mt-1 flex flex-wrap items-center gap-2 text-xs text-slate-500">
                        <StatusBadge status={document.processing_status} />
                        {document.total_chunks || 0} chunks
                      </span>
                    </span>
                  </label>
                ))}
              </div>
            ) : (
              <EmptyState title="No ready documents" description="Upload and process a PDF before narrowing chat retrieval." />
            )}
          </div>

          <div className="mt-5 rounded-lg bg-mist p-3 text-xs text-slate-600">
            Session ID:
            <div className="mt-1 break-all font-mono text-ink">{sessionId}</div>
          </div>
        </aside>

        <section className="flex min-h-[620px] flex-col rounded-lg border border-line bg-white shadow-sm">
          <div className="border-b border-line px-5 py-4">
            <h2 className="text-base font-semibold text-ink">Conversation</h2>
            <p className="text-sm text-slate-500">Follow-ups use backend conversation history for context.</p>
          </div>

          <div className="flex-1 space-y-4 overflow-y-auto bg-mist/60 p-5">
            {error ? <Notification type="error">{error}</Notification> : null}

            {loadingHistory ? (
              <LoadingState label="Loading conversation history" />
            ) : messages.length ? (
              messages.map((message, index) => <ChatMessage key={`${message.role}-${index}`} message={message} />)
            ) : (
              <EmptyState
                title="Start a research conversation"
                description="Ask a question about your documents. The assistant will cite document filenames and page numbers when sources are returned."
              />
            )}

            {asking ? (
              <div className="flex items-center gap-3 rounded-lg border border-line bg-white px-4 py-3 text-sm text-slate-500">
                <span className="h-4 w-4 animate-spin rounded-full border-2 border-slate-300 border-t-pine" />
                Generating grounded answer
              </div>
            ) : null}
            <div ref={bottomRef} />
          </div>

          <form className="border-t border-line bg-white p-4" onSubmit={handleSubmit}>
            <div className="flex flex-col gap-3 md:flex-row">
              <textarea
                value={question}
                onChange={(event) => setQuestion(event.target.value)}
                rows={2}
                placeholder="Ask about methodology, findings, limitations, or compare ideas across papers..."
                className="min-h-[52px] flex-1 resize-none rounded-lg border border-line px-3 py-3 text-sm outline-none focus:border-pine focus:ring-2 focus:ring-pine/15"
              />
              <button
                type="submit"
                disabled={asking || !question.trim()}
                className="inline-flex items-center justify-center gap-2 rounded-lg bg-pine px-5 py-3 text-sm font-semibold text-white shadow-sm hover:bg-pine/90 disabled:cursor-not-allowed disabled:opacity-60"
              >
                <Send className="h-4 w-4" aria-hidden="true" />
                Send
              </button>
            </div>
          </form>
        </section>
      </div>
    </div>
  );
}
