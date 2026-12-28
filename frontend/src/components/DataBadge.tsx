import React from 'react';

type BadgeKind = 'synthetic' | 'public' | 'external' | 'model' | 'scenario';

const STYLES: Record<BadgeKind, { label: string; cls: string }> = {
  synthetic: { label: 'Synthetic Data', cls: 'bg-amber-50 text-amber-800 border-amber-200' },
  public: { label: 'Verified Public', cls: 'bg-emerald-50 text-emerald-800 border-emerald-200' },
  external: { label: 'External Benchmark', cls: 'bg-sky-50 text-sky-800 border-sky-200' },
  model: { label: 'Model Interpretation', cls: 'bg-slate-100 text-slate-700 border-slate-300' },
  scenario: { label: 'Scenario Assumption', cls: 'bg-teal-50 text-teal-800 border-teal-200' },
};

export const DataBadge: React.FC<{ kind: BadgeKind; label?: string }> = ({ kind, label }) => {
  const s = STYLES[kind] ?? STYLES.synthetic;
  return (
    <span className={`inline-flex items-center px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wide border rounded ${s.cls}`}>
      {label || s.label}
    </span>
  );
};
