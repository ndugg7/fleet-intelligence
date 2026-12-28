import React from 'react';
import { useQuery } from '@tanstack/react-query';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
  ZAxis,
} from 'recharts';
import { Download } from 'lucide-react';
import { api } from '../lib/api';
import { KpiCard } from '../components/KpiCard';
import { DataBadge } from '../components/DataBadge';
import { StatusPill } from '../components/StatusPill';

export const CommercialIntelligence: React.FC<{ region: string }> = ({ region }) => {
  const { data, isLoading } = useQuery({
    queryKey: ['commercial', region],
    queryFn: () => api.commercial(region),
  });

  if (isLoading || !data) return <div className="panel p-8 text-sm text-slate-500">Loading commercial analytics...</div>;
  const s = data.summary;

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold tracking-tight text-slate-900">Commercial Intelligence</h1>
          <p className="text-sm text-slate-500 mt-0.5">
            Total-cost-to-serve, rate-vs-quality trade-offs, BLS SOC 49-2022 benchmarks, and upcoming MSA renewals.
          </p>
        </div>
        <a
          href={api.reportUrl('negotiation-brief')}
          className="inline-flex items-center gap-1.5 px-3 py-2 text-xs font-medium bg-white border border-slate-200 rounded-md hover:bg-slate-50 text-slate-700"
        >
          <Download className="w-3.5 h-3.5" />
          Negotiation Brief (.md)
        </a>
      </div>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3.5">
        <KpiCard label="18M Total Spend" value={`$${(s.total_18m_spend / 1_000_000).toFixed(2)}M`} subtext="Synthetic deployments" />
        <KpiCard label="18M Rework Spend" value={`$${(s.total_18m_rework_cost / 1000).toFixed(0)}k`} status="bad" subtext={`${s.rework_share_of_spend_pct}% of total spend`} />
        <KpiCard label="Avg Partner Rate" value={`$${s.avg_partner_rate.toFixed(2)}/hr`} subtext="Includes overhead & margin" />
        <KpiCard label="Renewals Due ≤90d" value={s.renewals_due_90d} status={s.renewals_due_90d > 0 ? 'warn' : 'good'} subtext="Contracts requiring review" />
      </div>

      <div className="grid lg:grid-cols-12 gap-5">
        <div className="lg:col-span-6 panel p-5">
          <div className="flex items-center justify-between mb-3">
            <div>
              <h2 className="text-sm font-semibold text-slate-900">Quality vs. Hourly Rate Trade-Off</h2>
              <p className="text-xs text-slate-500">Cheapest rate (PRT-011) vs. high-quality strategic partner (PRT-018)</p>
            </div>
            <DataBadge kind="synthetic" />
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <ScatterChart margin={{ top: 10, right: 16, left: -12, bottom: 4 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis type="number" dataKey="base_hourly_rate" name="Base $/hr" tickFormatter={(v) => `$${v}`} domain={[70, 125]} tick={{ fontSize: 11 }} />
                <YAxis type="number" dataKey="composite_score" name="Score" domain={[55, 100]} tick={{ fontSize: 11 }} />
                <ZAxis type="number" dataKey="total_rework_cost" range={[50, 420]} name="Rework $" />
                <Tooltip
                  cursor={{ strokeDasharray: '3 3' }}
                  formatter={(v: any, name: any) => (name === 'Rework $' ? `$${Number(v).toLocaleString()}` : v)}
                  labelFormatter={() => ''}
                  content={({ payload }) => {
                    if (!payload?.length) return null;
                    const p = payload[0].payload;
                    return (
                      <div className="bg-white border border-slate-200 rounded shadow-sm p-2.5 text-xs space-y-0.5">
                        <div className="font-semibold text-slate-900">{p.partner_id} · {p.name}</div>
                        <div>Base Rate: ${p.base_hourly_rate}/hr | Score: {p.composite_score}</div>
                        <div>Rework: {p.rework_pct}% (${p.total_rework_cost.toLocaleString()})</div>
                        <div>Effective Clean Cost: ${p.effective_clean_cost.toLocaleString()}</div>
                      </div>
                    );
                  }}
                />
                <Scatter name="Partners" data={data.rate_vs_quality} fill="#0f766e" fillOpacity={0.78} />
              </ScatterChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="lg:col-span-6 panel p-5">
          <div className="flex items-center justify-between mb-3">
            <div>
              <h2 className="text-sm font-semibold text-slate-900">Partner Bill Rate vs. BLS SOC 49-2022 Base Wage</h2>
              <p className="text-xs text-slate-500">Contractor rates include overhead, insurance, tools, dispatch & margin</p>
            </div>
            <DataBadge kind="external" label="BLS OEWS" />
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.regional_cost_comparison} margin={{ top: 10, right: 12, left: -12, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="region" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} tickFormatter={(v) => `$${v}`} />
                <Tooltip contentStyle={{ fontSize: 12 }} />
                <Legend wrapperStyle={{ fontSize: 11 }} />
                <Bar dataKey="bls_hourly_benchmark" name="BLS W-2 Base Wage ($/hr)" fill="#0284c7" radius={[3, 3, 0, 0]} />
                <Bar dataKey="avg_partner_bill_rate" name="Synthetic Bill Rate ($/hr)" fill="#334155" radius={[3, 3, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Contract Renewals Table */}
      <div className="panel overflow-hidden">
        <div className="px-5 py-3.5 border-b border-slate-200 flex items-center justify-between">
          <h2 className="text-sm font-semibold text-slate-900">Commercial Agreements & Renewal Pipeline</h2>
          <span className="text-xs text-slate-500">Sorted by earliest renewal date</span>
        </div>
        <div className="overflow-x-auto max-h-96 overflow-y-auto">
          <table className="w-full text-left border-collapse">
            <thead className="sticky top-0">
              <tr>
                <th className="table-th">Partner</th>
                <th className="table-th">Region</th>
                <th className="table-th">Renewal</th>
                <th className="table-th">Status</th>
                <th className="table-th text-right">Hourly Rate</th>
                <th className="table-th text-right">Committed / Mo</th>
                <th className="table-th">Rework Liability Clause</th>
              </tr>
            </thead>
            <tbody>
              {(data.agreements || []).slice(0, 20).map((a: any) => (
                <tr key={a.agreement_id} className="hover:bg-slate-50">
                  <td className="table-td text-xs font-medium text-slate-900">{a.partner_id} · {a.partner_name}</td>
                  <td className="table-td text-xs">{a.region}</td>
                  <td className="table-td text-xs font-mono">{a.renewal_date}</td>
                  <td className="table-td"><StatusPill value={a.status} /></td>
                  <td className="table-td text-right text-xs tabular-nums">${a.contracted_hourly_rate.toFixed(2)}</td>
                  <td className="table-td text-right text-xs tabular-nums">{a.committed_monthly_deployments}</td>
                  <td className="table-td text-xs text-slate-600">{a.rework_liability_clause}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
