import React from 'react';

interface KpiCardProps {
  label: string;
  value: string | number;
  target?: string;
  delta?: string;
  status?: 'good' | 'warn' | 'bad' | 'neutral';
  subtext?: string;
}

const ACCENT = {
  good: 'border-l-emerald-600',
  warn: 'border-l-amber-500',
  bad: 'border-l-rose-600',
  neutral: 'border-l-slate-300',
};

const DELTA_CLS = {
  good: 'text-emerald-700',
  warn: 'text-amber-700',
  bad: 'text-rose-700',
  neutral: 'text-slate-500',
};

export const KpiCard: React.FC<KpiCardProps> = ({ label, value, target, delta, status = 'neutral', subtext }) => (
  <div className={`panel p-4 border-l-[3px] ${ACCENT[status]}`}>
    <div className="flex items-center justify-between gap-2">
      <span className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">{label}</span>
      {target && <span className="text-[10px] font-mono text-slate-400">Goal {target}</span>}
    </div>
    <div className="mt-1.5 flex items-baseline justify-between gap-2">
      <span className="text-2xl font-semibold tracking-tight text-slate-900 tabular-nums">{value}</span>
      {delta && <span className={`text-xs font-medium tabular-nums ${DELTA_CLS[status]}`}>{delta}</span>}
    </div>
    {subtext && <p className="mt-1 text-xs text-slate-500">{subtext}</p>}
  </div>
);
