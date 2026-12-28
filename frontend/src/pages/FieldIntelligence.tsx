import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Search } from 'lucide-react';
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { api } from '../lib/api';
import { DataBadge } from '../components/DataBadge';
import { StatusPill } from '../components/StatusPill';

export const FieldIntelligence: React.FC<{ region: string }> = ({ region }) => {
  const [searchInput, setSearchInput] = useState('site preparation Fluke cable test rework');
  const [activeQuery, setActiveQuery] = useState('site preparation Fluke cable test rework');
  const [sourceType, setSourceType] = useState('');

  const summaryQuery = useQuery({
    queryKey: ['field-summary', region],
    queryFn: () => api.fieldSummary(region),
  });

  const searchQuery = useQuery({
    queryKey: ['field-search', activeQuery, region, sourceType],
    queryFn: () => api.fieldSearch(activeQuery, region, sourceType || undefined),
    enabled: activeQuery.trim().length >= 2,
  });

  const s = summaryQuery.data;

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold tracking-tight text-slate-900">Field Intelligence & Document Search</h1>
          <p className="text-sm text-slate-500 mt-0.5">
            Hybrid BM25 + semantic LSA search across field reports, incidents, customer feedback, reviews, and public docs.
          </p>
        </div>
        <DataBadge kind="synthetic" />
      </div>

      {/* Hybrid Search Panel */}
      <div className="panel p-5 space-y-4">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            setActiveQuery(searchInput);
          }}
          className="flex flex-wrap gap-2.5"
        >
          <div className="relative flex-1 min-w-[240px]">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
            <input
              type="text"
              value={searchInput}
              onChange={(e) => setSearchInput(e.target.value)}
              placeholder="Search operational issues, partner notes, SOPs..."
              className="w-full pl-9 pr-3 py-2 text-sm border border-slate-200 rounded-md focus:outline-none focus:ring-2 focus:ring-teal-600/30"
            />
          </div>
          <select value={sourceType} onChange={(e) => setSourceType(e.target.value)} className="text-xs border border-slate-200 rounded-md px-2.5 py-2 bg-white">
            <option value="">All Source Types</option>
            <option value="public_company">Public Company Info</option>
            <option value="external_benchmark">External Benchmarks</option>
            <option value="sop">SOPs</option>
            <option value="meeting_note">Meeting Notes</option>
            <option value="field_report">Field Reports</option>
            <option value="incident_report">Incident Reports</option>
            <option value="customer_feedback">Customer Feedback</option>
            <option value="partner_review">Partner Reviews</option>
            <option value="commercial_agreement">Commercial Agreements</option>
          </select>
          <button type="submit" className="px-4 py-2 text-xs font-semibold bg-teal-700 hover:bg-teal-800 text-white rounded-md">
            Retrieve Evidence
          </button>
        </form>

        <div className="space-y-2.5">
          {searchQuery.isLoading ? (
            <div className="text-xs text-slate-500">Searching hybrid index...</div>
          ) : (
            (searchQuery.data?.results || []).map((r: any) => (
              <div key={r.chunk_id} className="border border-slate-200 rounded-md p-3.5 bg-slate-50/50 space-y-1.5">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-[11px] font-semibold text-teal-800">{r.doc_id}</span>
                    <span className="text-xs font-semibold text-slate-900">{r.title}</span>
                  </div>
                  <div className="flex items-center gap-1.5">
                    <DataBadge kind={r.provenance === 'public' ? 'public' : r.provenance === 'external' ? 'external' : 'synthetic'} />
                    <span className="text-[10px] font-mono text-slate-500">score {r.score}</span>
                  </div>
                </div>
                <p className="text-xs text-slate-700 leading-relaxed">{r.text}</p>
                <div className="text-[11px] text-slate-500 flex flex-wrap gap-3">
                  <span>Type: {r.source_type}</span>
                  {r.region && <span>Region: {r.region}</span>}
                  {r.partner_id && <span>Partner: {r.partner_id}</span>}
                  <span>Date: {r.doc_date}</span>
                </div>
              </div>
            ))
          )}
        </div>
      </div>

      {/* Incident Themes + Contributing Factor Correlations */}
      {s && (
        <div className="grid lg:grid-cols-12 gap-5">
          <div className="lg:col-span-6 panel p-5">
            <h2 className="text-sm font-semibold text-slate-900 mb-3">Top Incident & Rework Categories ({region})</h2>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={(s.incident_types || []).slice(0, 7)} layout="vertical" margin={{ top: 4, right: 16, left: 20, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis type="number" tick={{ fontSize: 11 }} />
                  <YAxis type="category" dataKey="incident_type" width={195} tick={{ fontSize: 10 }} />
                  <Tooltip contentStyle={{ fontSize: 12 }} />
                  <Bar dataKey="cnt" name="Incidents" fill="#be123c" radius={[0, 3, 3, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="lg:col-span-6 panel p-5 space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-semibold text-slate-900">Root Cause Correlation Signals</h2>
              <DataBadge kind="model" label="Association ≠ Causation" />
            </div>
            <div className="space-y-2">
              {(s.root_cause?.factors || []).slice(0, 6).map((f: any) => (
                <div key={f.factor} className="flex items-start justify-between gap-3 border-b border-slate-100 pb-2 text-xs">
                  <div>
                    <div className="font-medium text-slate-900">{f.factor}</div>
                    <div className="text-[11px] text-slate-500">{f.interpretation}</div>
                  </div>
                  <div className="text-right shrink-0">
                    <div className={`font-mono font-semibold ${f.pearson_r > 0 ? 'text-rose-700' : 'text-emerald-700'}`}>
                      r = {f.pearson_r}
                    </div>
                    <StatusPill value={f.strength} />
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
