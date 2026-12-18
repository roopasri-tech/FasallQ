import { AlertCircle, CheckCircle2, Loader2 } from 'lucide-react';

export function LoadingSpinner({ label = 'Loading data...' }) {
  return (
    <div className="flex flex-col items-center justify-center py-12 text-slate-500">
      <Loader2 className="h-7 w-7 animate-spin text-brand-700 mb-2.5" />
      <p className="text-sm font-medium">{label}</p>
    </div>
  );
}

export function PageHeader({ title, subtitle, actions }) {
  return (
    <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between mb-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 tracking-tight">{title}</h1>
        {subtitle && <p className="text-sm text-slate-500 mt-1">{subtitle}</p>}
      </div>
      {actions && <div className="flex flex-wrap items-center gap-2.5">{actions}</div>}
    </div>
  );
}

export function StatCard({ label, value, hint, icon: Icon, accent = 'brand' }) {
  const accentMap = {
    brand: 'bg-brand-50 text-brand-700',
    amber: 'bg-amber-50 text-amber-700',
    sky: 'bg-sky-50 text-sky-700',
    rose: 'bg-rose-50 text-rose-700',
    slate: 'bg-slate-100 text-slate-700',
  };
  return (
    <div className="card p-5">
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">{label}</p>
          <p className="mt-2 text-2xl font-bold text-slate-900">{value}</p>
          {hint && <p className="mt-1 text-xs text-slate-500">{hint}</p>}
        </div>
        {Icon && (
          <div className={`h-10 w-10 rounded-xl flex items-center justify-center shrink-0 ${accentMap[accent] || accentMap.brand}`}>
            <Icon className="h-5 w-5" />
          </div>
        )}
      </div>
    </div>
  );
}

export function RiskBadge({ level }) {
  const normalized = (level || '').toLowerCase();
  let styles = 'bg-slate-100 text-slate-700 border-slate-200';
  if (normalized === 'low') styles = 'bg-emerald-50 text-emerald-700 border-emerald-200';
  if (normalized === 'medium') styles = 'bg-amber-50 text-amber-700 border-amber-200';
  if (normalized === 'high') styles = 'bg-rose-50 text-rose-700 border-rose-200';
  return (
    <span className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold ${styles}`}>
      {level || 'Unknown'} Risk
    </span>
  );
}

export function AlertBanner({ type = 'error', message, onClose }) {
  if (!message) return null;
  const isSuccess = type === 'success';
  return (
    <div
      className={`flex items-start justify-between gap-3 rounded-xl border px-4 py-3 text-sm ${
        isSuccess
          ? 'border-emerald-200 bg-emerald-50 text-emerald-800'
          : 'border-rose-200 bg-rose-50 text-rose-800'
      }`}
    >
      <div className="flex items-start gap-2.5">
        {isSuccess ? (
          <CheckCircle2 className="h-4 w-4 text-emerald-600 shrink-0 mt-0.5" />
        ) : (
          <AlertCircle className="h-4 w-4 text-rose-600 shrink-0 mt-0.5" />
        )}
        <span>{message}</span>
      </div>
      {onClose && (
        <button
          type="button"
          onClick={onClose}
          className="text-xs font-semibold underline opacity-75 hover:opacity-100"
        >
          Dismiss
        </button>
      )}
    </div>
  );
}

export function EmptyState({ icon: Icon, title, description, action }) {
  return (
    <div className="card px-6 py-12 text-center">
      {Icon && (
        <div className="mx-auto mb-3 h-12 w-12 rounded-2xl bg-brand-50 text-brand-700 flex items-center justify-center">
          <Icon className="h-6 w-6" />
        </div>
      )}
      <h3 className="text-base font-bold text-slate-900">{title}</h3>
      <p className="mt-1 text-sm text-slate-500 max-w-md mx-auto">{description}</p>
      {action && <div className="mt-5">{action}</div>}
    </div>
  );
}
