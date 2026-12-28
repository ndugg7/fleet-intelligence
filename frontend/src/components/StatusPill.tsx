import React from 'react';

export const StatusPill: React.FC<{ value: string }> = ({ value }) => {
  const v = (value || '').toLowerCase();
  let cls = 'bg-slate-100 text-slate-700 border-slate-200';
  if (['exemplary', 'healthy', 'valid', 'positive', 'active', 'meets', 'completed', 'strategic'].some((k) => v.includes(k))) {
    cls = 'bg-emerald-50 text-emerald-800 border-emerald-200';
  } else if (['meets standard', 'core', 'neutral', 'medium', 'expiring'].some((k) => v.includes(k))) {
    cls = 'bg-sky-50 text-sky-800 border-sky-200';
  } else if (['watchlist', 'elevated', 'renewal due', 'growth'].some((k) => v.includes(k))) {
    cls = 'bg-amber-50 text-amber-800 border-amber-200';
  } else if (['at risk', 'critical', 'high', 'expired', 'negative', 'probation', 'under review', 'blocked', 'pip'].some((k) => v.includes(k))) {
    cls = 'bg-rose-50 text-rose-800 border-rose-200';
  }
  return <span className={`inline-flex items-center px-2 py-0.5 rounded text-[11px] font-medium border ${cls}`}>{value}</span>;
};
