import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Award, Search } from 'lucide-react';
import { api } from '../lib/api';
import { KpiCard } from '../components/KpiCard';
import { StatusPill } from '../components/StatusPill';

export const TechnicianIntelligence: React.FC<{ region: string }> = ({ region }) => {
  const [search, setSearch] = useState('');
  const [band, setBand] = useState('');

  const { data, isLoading } = useQuery({
    queryKey: ['technicians', region, band, search],
    queryFn: () => api.technicians({ region, experience_band: band || undefined, search: search || undefined }),
  });

  if (isLoading || !data) return <div className="panel p-8 text-sm text-slate-500">Loading technician metrics...</div>;

  const certMap: Record<string, number> = {};
  (data.certification_status || []).forEach((c: any) => {
    certMap[c.status] = c.cnt;
  });

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-xl font-semibold tracking-tight text-slate-900">Technician Intelligence</h1>
        <p className="text-sm text-slate-500 mt-0.5">
          Operational metrics only (certifications, availability, workload, quality) — no protected demographics collected.
        </p>
      </div>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3.5">
        <KpiCard label="Total Technicians" value={data.summary?.total_techs || 0} subtext={`Avg ${data.summary?.avg_experience_years || 0} yrs experience`} />
        <KpiCard label="Valid Certifications" value={(certMap['Valid'] || 0).toLocaleString()} status="good" />
        <KpiCard label="Expiring Soon (≤60d)" value={(certMap['Expiring Soon'] || 0).toLocaleString()} status="warn" />
        <KpiCard label="Expired Certifications" value={(certMap['Expired'] || 0).toLocaleString()} status={(certMap['Expired'] || 0) > 0 ? 'bad' : 'good'} />
      </div>

      <div className="grid lg:grid-cols-12 gap-5">
        <div className="lg:col-span-7 panel overflow-hidden">
          <div className="px-5 py-3.5 border-b border-slate-200 flex items-center gap-2">
            <Award className="w-4 h-4 text-teal-700" />
            <h2 className="text-sm font-semibold text-slate-900">Recognition & Incentive Candidates (≥14 Deploys)</h2>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr>
                  <th className="table-th">Technician</th>
                  <th className="table-th">Region</th>
                  <th className="table-th text-right">Deploys</th>
                  <th className="table-th text-right">On-Time</th>
                  <th className="table-th text-right">Doc %</th>
                  <th className="table-th text-right">Rework</th>
                </tr>
              </thead>
              <tbody>
                {(data.recognition_candidates || []).slice(0, 8).map((t: any) => (
                  <tr key={t.technician_id} className="hover:bg-slate-50">
                    <td className="table-td">
                      <div className="text-xs font-medium text-slate-900">{t.full_name}</div>
                      <div className="text-[11px] font-mono text-slate-500">{t.technician_id} · {t.partner_id}</div>
                    </td>
                    <td className="table-td text-xs">{t.region}</td>
                    <td className="table-td text-right text-xs tabular-nums">{t.deployments}</td>
                    <td className="table-td text-right text-xs tabular-nums text-emerald-700">{t.on_time_pct}%</td>
                    <td className="table-td text-right text-xs tabular-nums">{t.doc_complete_pct}%</td>
                    <td className="table-td text-right text-xs tabular-nums text-emerald-700 font-medium">{t.rework_pct}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="lg:col-span-5 panel overflow-hidden flex flex-col">
          <div className="px-5 py-3.5 border-b border-slate-200 flex items-center justify-between">
            <h2 className="text-sm font-semibold text-slate-900">Certification Renewals Needed</h2>
            <span className="text-[11px] font-mono text-slate-500">{(data.training_renewals || []).length} shown</span>
          </div>
          <div className="flex-1 max-h-[410px] overflow-y-auto divide-y divide-slate-100">
            {(data.training_renewals || []).slice(0, 20).map((c: any) => (
              <div key={c.cert_id} className="px-4 py-2.5 flex items-center justify-between gap-2 text-xs">
                <div className="min-w-0">
                  <div className="font-medium text-slate-900 truncate">{c.full_name} ({c.partner_id})</div>
                  <div className="text-[11px] text-slate-500 truncate">{c.certification_name} · Exp {c.expiration_date}</div>
                </div>
                <StatusPill value={c.status} />
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Directory */}
      <div className="panel overflow-hidden">
        <div className="p-3.5 border-b border-slate-200 flex flex-wrap items-center gap-3">
          <div className="relative flex-1 min-w-[200px]">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search technician name, ID, or partner ID..."
              className="w-full pl-9 pr-3 py-1.5 text-sm border border-slate-200 rounded-md"
            />
          </div>
          <select value={band} onChange={(e) => setBand(e.target.value)} className="text-xs border border-slate-200 rounded-md px-2.5 py-2 bg-white">
            <option value="">All Experience Bands</option>
            <option value="Junior">Junior</option>
            <option value="Mid">Mid</option>
            <option value="Senior">Senior</option>
            <option value="Lead">Lead</option>
          </select>
        </div>
        <div className="overflow-x-auto max-h-96 overflow-y-auto">
          <table className="w-full text-left border-collapse">
            <thead className="sticky top-0">
              <tr>
                <th className="table-th">Technician</th>
                <th className="table-th">Partner</th>
                <th className="table-th">Region</th>
                <th className="table-th">Band</th>
                <th className="table-th text-right">Deploys</th>
                <th className="table-th text-right">On-Time</th>
                <th className="table-th text-right">Rework</th>
                <th className="table-th text-right">Avg Util</th>
              </tr>
            </thead>
            <tbody>
              {(data.items || []).map((t: any) => (
                <tr key={t.technician_id} className="hover:bg-slate-50">
                  <td className="table-td text-xs font-medium text-slate-900">{t.full_name} <span className="font-mono text-slate-400">{t.technician_id}</span></td>
                  <td className="table-td text-xs">{t.partner_id}</td>
                  <td className="table-td text-xs">{t.region}</td>
                  <td className="table-td text-xs">{t.experience_band} ({t.experience_years}y)</td>
                  <td className="table-td text-right text-xs tabular-nums">{t.deployments}</td>
                  <td className="table-td text-right text-xs tabular-nums">{t.on_time_pct}%</td>
                  <td className={`table-td text-right text-xs tabular-nums ${t.rework_pct >= 6 ? 'text-rose-700' : ''}`}>{t.rework_pct}%</td>
                  <td className={`table-td text-right text-xs tabular-nums ${t.avg_utilization > 92 ? 'text-amber-700 font-medium' : ''}`}>{t.avg_utilization}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
