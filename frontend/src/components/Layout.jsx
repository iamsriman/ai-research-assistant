import {
  BarChart3,
  Bot,
  BrainCircuit,
  FileText,
  Menu,
  Search,
  X,
} from 'lucide-react';
import { useState } from 'react';
import { cn } from '../utils/formatters';

const navigation = [
  { id: 'dashboard', label: 'Dashboard', icon: BarChart3 },
  { id: 'documents', label: 'Documents', icon: FileText },
  { id: 'chat', label: 'Research Chat', icon: Bot },
  { id: 'analysis', label: 'Document Analysis', icon: BrainCircuit },
];

export default function Layout({ activePage, onPageChange, children }) {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const active = navigation.find((item) => item.id === activePage);

  const sidebar = (
    <aside className="flex h-full w-72 flex-col border-r border-line bg-white">
      <div className="flex h-16 items-center justify-between border-b border-line px-5">
        <div>
          <div className="text-sm font-semibold uppercase tracking-[0.18em] text-pine">Research AI</div>
          <div className="text-xs text-slate-500">Knowledge Assistant</div>
        </div>
        <button
          type="button"
          className="rounded-md p-2 text-slate-500 hover:bg-slate-100 lg:hidden"
          onClick={() => setSidebarOpen(false)}
          aria-label="Close navigation"
        >
          <X className="h-5 w-5" />
        </button>
      </div>

      <nav className="flex-1 space-y-1 px-3 py-4">
        {navigation.map((item) => {
          const Icon = item.icon;
          const selected = activePage === item.id;

          return (
            <button
              key={item.id}
              type="button"
              onClick={() => {
                onPageChange(item.id);
                setSidebarOpen(false);
              }}
              className={cn(
                'flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-left text-sm font-medium transition',
                selected
                  ? 'bg-pine text-white shadow-sm'
                  : 'text-slate-600 hover:bg-slate-100 hover:text-ink',
              )}
            >
              <Icon className="h-5 w-5" aria-hidden="true" />
              <span>{item.label}</span>
            </button>
          );
        })}
      </nav>

      <div className="border-t border-line p-4">
        <div className="rounded-lg bg-mist p-3 text-xs text-slate-600">
          Backend: <span className="font-medium text-ink">127.0.0.1:8000</span>
        </div>
      </div>
    </aside>
  );

  return (
    <div className="min-h-screen bg-mist">
      <div className="hidden lg:fixed lg:inset-y-0 lg:left-0 lg:block">{sidebar}</div>

      {sidebarOpen ? (
        <div className="fixed inset-0 z-40 lg:hidden">
          <button
            type="button"
            className="absolute inset-0 bg-ink/30"
            onClick={() => setSidebarOpen(false)}
            aria-label="Close navigation overlay"
          />
          <div className="relative h-full">{sidebar}</div>
        </div>
      ) : null}

      <div className="lg:pl-72">
        <header className="sticky top-0 z-30 border-b border-line bg-white/90 backdrop-blur">
          <div className="flex h-16 items-center justify-between gap-4 px-4 sm:px-6 lg:px-8">
            <div className="flex min-w-0 items-center gap-3">
              <button
                type="button"
                className="rounded-md p-2 text-slate-600 hover:bg-slate-100 lg:hidden"
                onClick={() => setSidebarOpen(true)}
                aria-label="Open navigation"
              >
                <Menu className="h-5 w-5" />
              </button>
              <div className="min-w-0">
                <div className="truncate text-sm text-slate-500">AI Research & Knowledge Assistant</div>
                <div className="truncate text-base font-semibold text-ink">{active?.label || 'Dashboard'}</div>
              </div>
            </div>

            <div className="hidden min-w-[260px] items-center gap-2 rounded-lg border border-line bg-mist px-3 py-2 text-sm text-slate-500 md:flex">
              <Search className="h-4 w-4" aria-hidden="true" />
              <span>Search, analyze, and cite your research library</span>
            </div>
          </div>
        </header>

        <main className="px-4 py-6 sm:px-6 lg:px-8">{children}</main>
      </div>
    </div>
  );
}
