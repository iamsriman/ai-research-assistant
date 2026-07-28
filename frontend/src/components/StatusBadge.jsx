import { cn } from '../utils/formatters';

const styles = {
  COMPLETED: 'bg-emerald-50 text-emerald-700 ring-emerald-200',
  PROCESSING: 'bg-amber-50 text-amber-700 ring-amber-200',
  PENDING: 'bg-sky-50 text-sky-700 ring-sky-200',
  FAILED: 'bg-red-50 text-red-700 ring-red-200',
};

export default function StatusBadge({ status }) {
  const label = status || 'Unknown';

  return (
    <span
      className={cn(
        'inline-flex items-center rounded-full px-2.5 py-1 text-xs font-semibold ring-1',
        styles[label] || 'bg-slate-100 text-slate-700 ring-slate-200',
      )}
    >
      {label}
    </span>
  );
}
