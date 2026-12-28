import React, { useEffect, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Download, Search } from 'lucide-react';
import { Line, LineChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { api } from '../lib/api';
import { StatusPill } from '../components/StatusPill';
import { DataBadge } from '../components/DataBadge';
import type { PartnerListItem } from '../types';

export const PartnerIntelligence: React.FC<{ region: string; initialPartnerId?: string }> = ({ region, initialPartnerId }) => {
  const [search, setSearch] = useState('');
  const [tier, setTier] = useState('');
  const [standing, setStanding] = useState('');
  const [selectedId, setSelectedId] = useState<string>(initialPartnerId || 'PRT-003');

  useEffect(() => {
    if (initialPartnerId) setSelectedId(initialPartnerId);
  }, [initialPartnerId]);

  const listQuery = useQuery({
    queryKey: ['partners', region, tier, standing, search],
    queryFn: () => api.partners({ region, tier: tier || undefined, standing: standing || undefined, search: search || undefined }),
  });

  const detailQuery = useQuery({
    queryKey: ['partner-detail', selectedId],
    queryFn: () => api.partnerDetail(selectedId),
    enabled: Boolean(selectedId),
  });

  const items: PartnerListItem[] = listQuery.data?.items || [];
  const d = detailQuery.data;

  return (
    <div className="space-y-5">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold tracking-tight text-slate-900">Partner Intelligence</h1>
          <p className="text-sm text-slate-500 mt-0.5">
            Transparent 30/25/25/20 weighted scorecard across {items.length} filtered installation partners.
          </p>
        </div>
        <DataBadge kind="model" label="Scorecard: 30% OT · 25% Doc · 25% Rework · 20% CSAT" />
      </div>

      {/* Filters */}
      <div className="panel p-3.5 flex flex-wrap items-center gap-3">
        <div className="relative flex-1 min-w-[200px]">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search partner name, ID (PRT-018), or city..."
            className="w-full pl-9 pr-3 py-1.5 text-sm border border-slate-200 rounded-md focus:outline-none focus:ring-2 focus:ring-teal-600/30"
          />
        </div>
        <select value={tier} onChange={(e) => setTier(e.target.value)} className="text-xs border border-slate-200 rounded-md px-2.5 py-2 bg-white">
          <option value="">All Tiers</option>
          <option value="Strategic">Strategic</option>
          <option value="Core">Core</option>
          <option value="Growth">Growth</option>
          <option value="Probation">Probation</option>
        </select>
        <select value={standing} onChange={(e) => setStanding(e.target.value)} className="text-xs border border-slate-200 rounded-md px-2.5 py-2 bg-white">
          <option value="">All Standings</option>
          <option value="Exemplary">Exemplary</option>
          <option value="Meets Standard">Meets Standard</option>
          <option value="Watchlist">Watchlist</option>
          <option value="At Risk">At Risk</option>
        </select>
      </div>

      <div className="grid lg:grid-cols-12 gap-5 items-start">
        {/* Directory table */}
        <div className="lg:col-span-7 panel overflow-hidden">
          <div className="max-h-[640px] overflow-y-auto">
            <table className="w-full text-left border-collapse">
              <thead className="sticky top-0 z-10">
                <tr>
                  <th className="table-th">Partner</th>
                  <th className="table-th">Region</th>
                  <th className="table-th text-right">On-Time</th>
                  <th className="table-th text-right">Doc %</th>
                  <th className="table-th text-right">Rework</th>
                  <th className="table-th text-right">$/Hr</th>
                  <th className="table-th text-right">Score</th>
                </tr>
              </thead>
              <tbody>
                {items.map((p) => {
                  const active = p.partner_id === selectedId;
                  return (
                    <tr
                      key={p.partner_id}
                      onClick={() => setSelectedId(p.partner_id)}
                      className={`cursor-pointer transition ${active ? 'bg-teal-50/70' : 'hover:bg-slate-50'}`}
                    >
                      <td className="table-td">
                        <div className="font-medium text-slate-900 text-xs">{p.name}</div>
                        <div className="text-[11px] font-mono text-slate-500">
                          {p.partner_id} · {p.tier}
                        </div>
                      </td>
                      <td className="table-td text-xs">{p.primary_region}</td>
                      <td className={`table-td text-right text-xs tabular-nums ${p.on_time_pct < 95 ? 'text-rose-700' : 'text-emerald-700'}`}>{p.on_time_pct}%</td>
                      <td className="table-td text-right text-xs tabular-nums">{p.doc_complete_pct}%</td>
                      <td className={`table-td text-right text-xs tabular-nums ${p.rework_pct >= 5 ? 'text-rose-700 font-medium' : 'text-emerald-700'}`}>{p.rework_pct}%</td>
                      <td className="table-td text-right text-xs tabular-nums">${p.base_hourly_rate.toFixed(0)}</td>
                      <td className="table-td text-right">
                        <div className="inline-flex items-center gap-1.5">
                          <span className="font-mono text-xs font-semibold text-slate-900">{p.composite_score}</span>
                          <StatusPill value={p.standing} />
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>

        {/* Detail profile */}
        <div className="lg:col-span-5 space-y-4">
          {detailQuery.isLoading || !d ? (
            <div className="panel p-6 text-sm text-slate-500">Select a partner to inspect full profile...</div>
          ) : (
            <>
              <div className="panel p-5 space-y-4">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <div className="text-xs font-mono text-slate-500">{d.partner.partner_id} · {d.partner.primary_region}</div>
                    <h2 className="text-lg font-semibold text-slate-900">{d.partner.name}</h2>
                    <p className="text-xs text-slate-500">{d.partner.hq_city}, {d.partner.hq_state} · AM: {d.partner.account_manager}</p>
                  </div>
                  <div className="text-right">
                    <div className="text-2xl font-semibold font-mono text-slate-900">{d.scorecard.composite_score}</div>
                    <StatusPill value={d.scorecard.standing} />
                  </div>
                </div>

                {/* Scorecard formula breakdown */}
                <div className="bg-slate-50 border border-slate-200 rounded-md p-3 space-y-1.5 text-xs">
                  <div className="font-semibold text-slate-700">Score Breakdown (Transparent Formula)</div>
                  <div className="grid grid-cols-2 gap-x-4 gap-y-1 text-slate-600">
                    <span>On-Time ({d.metrics.on_time_pct}% × 0.30)</span>
                    <span className="text-right font-mono">{d.scorecard.components.on_time_weighted} pts</span>
                    <span>Doc ({d.metrics.doc_complete_pct}% × 0.25)</span>
                    <span className="text-right font-mono">{d.scorecard.components.documentation_weighted} pts</span>
                    <span>Rework Control ({d.metrics.rework_pct}%)</span>
                    <span className="text-right font-mono">{d.scorecard.components.rework_control_weighted} pts</span>
                    <span>CSAT ({d.metrics.avg_csat}/5 × 0.20)</span>
                    <span className="text-right font-mono">{d.scorecard.components.csat_weighted} pts</span>
                  </div>
                </div>

                <div className="grid grid-cols-3 gap-2 text-center text-xs">
                  <div className="bg-white border border-slate-200 rounded p-2">
                    <div className="text-slate-500 text-[10px] uppercase">Deploys</div>
                    <div className="font-semibold text-slate-900 mt-0.5">{d.metrics.deployments}</div>
                  </div>
                  <div className="bg-white border border-slate-200 rounded p-2">
                    <div className="text-slate-500 text-[10px] uppercase">Rate / Hr</div>
                    <div className="font-semibold text-slate-900 mt-0.5">${d.partner.base_hourly_rate}</div>
                  </div>
                  <div className="bg-white border border-slate-200 rounded p-2">
                    <div className="text-slate-500 text-[10px] uppercase">Rework $</div>
                    <div className="font-semibold text-rose-700 mt-0.5">${(d.metrics.total_rework_cost / 1000).toFixed(1)}k</div>
                  </div>
                </div>

                {/* Monthly trend mini chart */}
                <div>
                  <div className="text-xs font-semibold text-slate-700 mb-2">Monthly Rework % & On-Time % Trend</div>
                  <div className="h-40">
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart data={d.monthly_trend} margin={{ top: 4, right: 6, left: -18, bottom: 0 }}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                        <XAxis dataKey="month" tick={{ fontSize: 10, fill: '#64748b' }} />
                        <YAxis tick={{ fontSize: 10, fill: '#64748b' }} />
                        <Tooltip contentStyle={{ fontSize: 11 }} />
                        <Legend wrapperStyle={{ fontSize: 11 }} />
                        <Line type="monotone" dataKey="on_time_pct" name="On-Time %" stroke="#0f766e" strokeWidth={1.8} dot={false} />
                        <Line type="monotone" dataKey="rework_pct" name="Rework %" stroke="#be123c" strokeWidth={1.8} dot={false} />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>
                </div>

                <a
                  href={api.reportUrl('partner', d.partner.partner_id)}
                  className="inline-flex items-center gap-1.5 text-xs font-medium text-teal-700 hover:underline"
                >
                  <Download className="w-3.5 h-3.5" />
                  Download Partner Review Report (.md)
                </a>
              </div>

              {/* Risk flags & interventions */}
              <div className="panel p-4 space-y-3">
                <div className="text-xs font-semibold uppercase tracking-wider text-slate-500">Risk Indicators & Interventions</div>
                {d.risk_flags.length > 0 && (
                  <ul className="space-y-1 text-xs text-rose-800 list-disc pl-4">
                    {d.risk_flags.map((f: string) => <li key={f}>{f}</li>)}
                  </ul>
                )}
                <ul className="space-y-1 text-xs text-slate-700 list-disc pl-4">
                  {d.recommended_interventions.map((a: string) => <li key={a}>{a}</li>)}
                </ul>
                {d.field_reports?.length > 0 && (
                  <div className="pt-2 border-t border-slate-100 space-y-1.5">
                    <div className="text-[11px] font-semibold text-slate-600">Recent Field Reports</div>
                    {d.field_reports.slice(0, 2).map((fr: any) => (
                      <div key={fr.report_id} className="text-[11px] bg-slate-50 p-2 rounded border border-slate-100">
                        <div className="font-medium text-slate-800">{fr.report_id} · {fr.title}</div>
                        <div className="text-slate-600 line-clamp-2 mt-0.5">{fr.body}</div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
};
