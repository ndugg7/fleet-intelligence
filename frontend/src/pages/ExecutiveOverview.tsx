import React from 'react';
import { useQuery } from '@tanstack/react-query';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { AlertTriangle, Download, ArrowRight } from 'lucide-react';
import { api } from '../lib/api';
import { KpiCard } from '../components/KpiCard';
import { StatusPill } from '../components/StatusPill';
import { DataBadge } from '../components/DataBadge';
import type { NavPage, OverviewResponse } from '../types';

export const ExecutiveOverview: React.FC<{ region: string; onNavigate: (p: NavPage, partnerId?: string) => void }> = ({
  region,
  onNavigate,
}) => {
  const { data, isLoading, error } = useQuery<OverviewResponse>({
    queryKey: ['overview', region],
    queryFn: () => api.overview(region, 18),
  });

  if (isLoading) return <div className="panel p-8 text-sm text-slate-500">Loading operational overview from database...</div>;
  if (error || !data) return <div className="panel p-8 text-sm text-rose-700">Failed to load overview: {String(error)}</div>;

  const k = data.kpis;
  const d = data.deltas_recent_4m || {};

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <h1 className="text-xl font-semibold tracking-tight text-slate-900">Executive Overview</h1>
          <p className="text-sm text-slate-500 mt-0.5">
            {region} performance across 18 months of synthetic deployments anchored to public Fleet KPI targets.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <a
            href={api.reportUrl('executive-briefing', region)}
            className="inline-flex items-center gap-1.5 px-3 py-2 text-xs font-medium bg-white border border-slate-200 rounded-md hover:bg-slate-50 text-slate-700"
          >
            <Download className="w-3.5 h-3.5" />
            Export Briefing (.md)
          </a>
          <button
            onClick={() => onNavigate('agent')}
            className="inline-flex items-center gap-1.5 px-3 py-2 text-xs font-medium bg-teal-700 hover:bg-teal-800 text-white rounded-md"
          >
            Ask AI Agent
            <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      {/* Primary KPI Grid */}
      <div className="grid grid-cols-2 lg:grid-cols-5 gap-3.5">
        <KpiCard
          label="Completed Deploys"
          value={k.total_deployments.toLocaleString()}
          subtext={`${k.upcoming_deployments.toLocaleString()} upcoming scheduled`}
        />
        <KpiCard
          label="On-Time Arrival"
          value={`${k.on_time_arrival_pct}%`}
          target="≥95%"
          delta={d.on_time_delta !== undefined ? `${d.on_time_delta >= 0 ? '+' : ''}${d.on_time_delta} pts (4M)` : undefined}
          status={k.on_time_arrival_pct >= 95 ? 'good' : k.on_time_arrival_pct >= 92 ? 'warn' : 'bad'}
        />
        <KpiCard
          label="Doc Completeness"
          value={`${k.doc_completeness_pct}%`}
          target="100%"
          delta={d.doc_delta !== undefined ? `${d.doc_delta >= 0 ? '+' : ''}${d.doc_delta} pts (4M)` : undefined}
          status={k.doc_completeness_pct >= 99 ? 'good' : k.doc_completeness_pct >= 93 ? 'warn' : 'bad'}
        />
        <KpiCard
          label="Rework Rate"
          value={`${k.rework_rate_pct}%`}
          target="<5%"
          delta={d.rework_delta !== undefined ? `${d.rework_delta >= 0 ? '+' : ''}${d.rework_delta} pts (4M)` : undefined}
          status={k.rework_rate_pct < 5 ? 'good' : k.rework_rate_pct < 6.5 ? 'warn' : 'bad'}
        />
        <KpiCard
          label="Avg Cost / Deploy"
          value={`$${k.avg_cost_per_deployment.toLocaleString(undefined, { maximumFractionDigits: 0 })}`}
          subtext={`$${(k.total_rework_cost / 1000).toFixed(0)}k total rework cost`}
        />
      </div>

      {/* Secondary Operational Strip */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3.5">
        <KpiCard label="Active Partners" value={k.active_partners} subtext={`${k.active_technicians} technicians covered`} />
        <KpiCard label="Avg Utilization" value={`${k.capacity_utilization_pct}%`} status={k.capacity_utilization_pct > 90 ? 'warn' : 'neutral'} />
        <KpiCard
          label="At-Risk / Watchlist"
          value={k.at_risk_partners_count}
          status={k.at_risk_partners_count > 0 ? 'bad' : 'good'}
          subtext="Partners scoring <80"
        />
        <KpiCard
          label="Forecast Shortage Mos."
          value={k.forecast_shortage_months}
          status={k.forecast_shortage_months > 0 ? 'bad' : 'good'}
          subtext="Next 6M regional deficit"
        />
      </div>

      {/* Charts */}
      <div className="grid lg:grid-cols-12 gap-5">
        <div className="lg:col-span-7 panel p-5">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h2 className="text-sm font-semibold text-slate-900">SLA Quality Trends (Monthly Actuals)</h2>
              <p className="text-xs text-slate-500">On-time arrival and documentation completeness vs. targets</p>
            </div>
            <DataBadge kind="synthetic" />
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={data.trends} margin={{ top: 8, right: 12, left: -12, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="month" tick={{ fontSize: 11, fill: '#64748b' }} />
                <YAxis domain={[80, 100]} tick={{ fontSize: 11, fill: '#64748b' }} unit="%" />
                <Tooltip contentStyle={{ fontSize: 12, borderRadius: 6, borderColor: '#cbd5e1' }} />
                <Legend wrapperStyle={{ fontSize: 11 }} />
                <ReferenceLine y={95} stroke="#0f766e" strokeDasharray="4 4" label={{ value: '95% Goal', position: 'insideBottomRight', fontSize: 10, fill: '#0f766e' }} />
                <Line type="monotone" dataKey="on_time_pct" name="On-Time %" stroke="#0f766e" strokeWidth={2} dot={false} />
                <Line type="monotone" dataKey="doc_complete_pct" name="Doc Complete %" stroke="#334155" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="lg:col-span-5 panel p-5">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h2 className="text-sm font-semibold text-slate-900">Rework Rate Trend</h2>
              <p className="text-xs text-slate-500">Monthly rework incidence vs. 5% cap</p>
            </div>
            <DataBadge kind="model" label="Target <5%" />
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.trends} margin={{ top: 8, right: 8, left: -12, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="month" tick={{ fontSize: 11, fill: '#64748b' }} />
                <YAxis tick={{ fontSize: 11, fill: '#64748b' }} unit="%" />
                <Tooltip contentStyle={{ fontSize: 12, borderRadius: 6, borderColor: '#cbd5e1' }} />
                <ReferenceLine y={5} stroke="#be123c" strokeDasharray="4 4" label={{ value: '5% Cap', position: 'top', fontSize: 10, fill: '#be123c' }} />
                <Bar dataKey="rework_pct" name="Rework %" fill="#be123c" radius={[3, 3, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Regional Breakdown + Operational Alerts */}
      <div className="grid lg:grid-cols-12 gap-5">
        <div className="lg:col-span-7 panel overflow-hidden">
          <div className="px-5 py-3.5 border-b border-slate-200 flex items-center justify-between">
            <h2 className="text-sm font-semibold text-slate-900">Regional Performance Summary</h2>
            <span className="text-xs text-slate-500">18M Completed</span>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr>
                  <th className="table-th">Region</th>
                  <th className="table-th text-right">Deploys</th>
                  <th className="table-th text-right">On-Time</th>
                  <th className="table-th text-right">Doc %</th>
                  <th className="table-th text-right">Rework</th>
                  <th className="table-th text-right">Avg Cost</th>
                  <th className="table-th text-right">CSAT</th>
                </tr>
              </thead>
              <tbody>
                {data.regional_summary.map((r) => (
                  <tr key={r.region} className="hover:bg-slate-50/70">
                    <td className="table-td font-medium text-slate-900">{r.region}</td>
                    <td className="table-td text-right tabular-nums">{r.deployments.toLocaleString()}</td>
                    <td className={`table-td text-right tabular-nums ${r.on_time_pct < 95 ? 'text-rose-700 font-medium' : 'text-emerald-700'}`}>{r.on_time_pct}%</td>
                    <td className="table-td text-right tabular-nums">{r.doc_complete_pct}%</td>
                    <td className={`table-td text-right tabular-nums ${r.rework_pct >= 5 ? 'text-rose-700 font-medium' : 'text-emerald-700'}`}>{r.rework_pct}%</td>
                    <td className="table-td text-right tabular-nums">${r.avg_cost.toLocaleString(undefined, { maximumFractionDigits: 0 })}</td>
                    <td className="table-td text-right tabular-nums">{r.avg_csat}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="lg:col-span-5 space-y-4">
          <div className="panel p-4 space-y-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2 text-sm font-semibold text-slate-900">
                <AlertTriangle className="w-4 h-4 text-rose-600" />
                At-Risk / Watchlist Partners
              </div>
              <button onClick={() => onNavigate('partners')} className="text-xs text-teal-700 font-medium hover:underline">
                View all
              </button>
            </div>
            <div className="space-y-2">
              {data.at_risk_partners.slice(0, 4).map((p) => (
                <button
                  key={p.partner_id}
                  onClick={() => onNavigate('partners', p.partner_id)}
                  className="w-full text-left flex items-center justify-between gap-2 p-2.5 rounded border border-slate-100 hover:border-slate-300 hover:bg-slate-50 transition"
                >
                  <div className="min-w-0">
                    <div className="text-xs font-semibold text-slate-900 truncate">
                      {p.partner_id} · {p.name}
                    </div>
                    <div className="text-[11px] text-slate-500">
                      {p.region} · Rework {p.rework_pct}% · Doc {p.doc_complete_pct}%
                    </div>
                  </div>
                  <div className="flex items-center gap-2 shrink-0">
                    <span className="text-xs font-mono font-semibold text-slate-800">{p.composite_score}</span>
                    <StatusPill value={p.standing} />
                  </div>
                </button>
              ))}
            </div>
          </div>

          <div className="panel p-4 space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-semibold text-slate-900">Forecast Capacity Shortages</h2>
              <button onClick={() => onNavigate('capacity')} className="text-xs text-teal-700 font-medium hover:underline">
                Simulate
              </button>
            </div>
            {data.shortage_alerts.length === 0 ? (
              <p className="text-xs text-slate-500">No shortages projected in selected region over the next 6 months.</p>
            ) : (
              <div className="space-y-1.5">
                {data.shortage_alerts.slice(0, 4).map((s) => (
                  <div key={`${s.region}-${s.month}`} className="flex items-center justify-between text-xs py-1.5 border-b border-slate-100 last:border-0">
                    <span className="font-medium text-slate-800">
                      {s.region} · {s.month}
                    </span>
                    <span className="tabular-nums text-rose-700 font-medium">
                      {s.capacity_gap.toFixed(0)} gap ({s.utilization_pct}% util)
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
