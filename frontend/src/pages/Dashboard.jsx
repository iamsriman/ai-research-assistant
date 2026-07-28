import { useEffect, useMemo, useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { Database, FileStack, HelpCircle, Layers3 } from 'lucide-react';
import { getAnalyticsOverview } from '../api/analytics';
import { getApiError } from '../api/client';
import EmptyState from '../components/EmptyState';
import LoadingState from '../components/LoadingState';
import Notification from '../components/Notification';
import PageHeader from '../components/PageHeader';
import { formatNumber } from '../utils/formatters';

const chartColors = ['#17615a', '#d96c4f', '#6e5aa8', '#d79b31', '#3977a6', '#699b54'];

function MetricCard({ label, value, icon: Icon, tone }) {
  return (
    <div className="rounded-lg border border-line bg-white p-5 shadow-sm">
      <div className="flex items-center justify-between gap-4">
        <div>
          <p className="text-sm text-slate-500">{label}</p>
          <p className="mt-2 text-3xl font-semibold text-ink">{formatNumber(value)}</p>
        </div>
        <div className={`rounded-lg p-3 ${tone}`}>
          <Icon className="h-6 w-6" aria-hidden="true" />
        </div>
      </div>
    </div>
  );
}

export default function Dashboard() {
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    async function loadAnalytics() {
      setLoading(true);
      setError('');

      try {
        setAnalytics(await getAnalyticsOverview());
      } catch (err) {
        setError(getApiError(err));
      } finally {
        setLoading(false);
      }
    }

    loadAnalytics();
  }, []);

  const categoryData = useMemo(
    () =>
      Object.entries(analytics?.category_distribution || {}).map(([name, value]) => ({
        name,
        value,
      })),
    [analytics],
  );

  const queriedData = analytics?.most_queried_documents || [];

  return (
    <div>
      <PageHeader
        title="Dashboard"
        description="A live view of your research library, embeddings, and question activity."
      />

      {error ? <Notification type="error">{error}</Notification> : null}

      {loading ? (
        <div className="rounded-lg border border-line bg-white p-6">
          <LoadingState label="Loading analytics" />
        </div>
      ) : (
        <div className="space-y-6">
          <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
            <MetricCard
              label="Total documents"
              value={analytics?.total_documents}
              icon={FileStack}
              tone="bg-emerald-50 text-pine"
            />
            <MetricCard
              label="Total chunks"
              value={analytics?.total_chunks}
              icon={Layers3}
              tone="bg-amber-50 text-amber"
            />
            <MetricCard
              label="Embeddings"
              value={analytics?.total_chunks}
              icon={Database}
              tone="bg-violet-50 text-violet"
            />
            <MetricCard
              label="Questions answered"
              value={analytics?.total_questions_answered}
              icon={HelpCircle}
              tone="bg-coral/10 text-coral"
            />
          </div>

          <div className="grid gap-6 xl:grid-cols-2">
            <section className="rounded-lg border border-line bg-white p-5 shadow-sm">
              <div className="mb-4">
                <h2 className="text-base font-semibold text-ink">Category Distribution</h2>
                <p className="text-sm text-slate-500">Documents grouped by stored classification.</p>
              </div>

              {categoryData.length ? (
                <div className="h-80">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie data={categoryData} dataKey="value" nameKey="name" outerRadius={105} label>
                        {categoryData.map((entry, index) => (
                          <Cell key={entry.name} fill={chartColors[index % chartColors.length]} />
                        ))}
                      </Pie>
                      <Tooltip />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              ) : (
                <EmptyState title="No categories yet" description="Classify documents to build this chart." />
              )}
            </section>

            <section className="rounded-lg border border-line bg-white p-5 shadow-sm">
              <div className="mb-4">
                <h2 className="text-base font-semibold text-ink">Most Queried Documents</h2>
                <p className="text-sm text-slate-500">The top documents referenced by chat questions.</p>
              </div>

              {queriedData.length ? (
                <div className="h-80">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={queriedData} layout="vertical" margin={{ left: 24, right: 16 }}>
                      <CartesianGrid strokeDasharray="3 3" horizontal={false} />
                      <XAxis type="number" allowDecimals={false} />
                      <YAxis
                        dataKey="file_name"
                        type="category"
                        width={140}
                        tick={{ fontSize: 12 }}
                      />
                      <Tooltip />
                      <Bar dataKey="query_count" fill="#17615a" radius={[0, 6, 6, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              ) : (
                <EmptyState title="No query activity" description="Ask questions in Research Chat to populate this list." />
              )}
            </section>
          </div>
        </div>
      )}
    </div>
  );
}
