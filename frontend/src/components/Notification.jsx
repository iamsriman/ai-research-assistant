import { AlertCircle, CheckCircle2, Info } from 'lucide-react';
import { cn } from '../utils/formatters';

const config = {
  error: {
    icon: AlertCircle,
    className: 'border-red-200 bg-red-50 text-red-800',
  },
  success: {
    icon: CheckCircle2,
    className: 'border-emerald-200 bg-emerald-50 text-emerald-800',
  },
  info: {
    icon: Info,
    className: 'border-sky-200 bg-sky-50 text-sky-800',
  },
};

export default function Notification({ type = 'info', children }) {
  if (!children) return null;

  const item = config[type] || config.info;
  const Icon = item.icon;

  return (
    <div className={cn('flex items-start gap-3 rounded-lg border px-4 py-3 text-sm', item.className)}>
      <Icon className="mt-0.5 h-4 w-4 flex-none" aria-hidden="true" />
      <div>{children}</div>
    </div>
  );
}
