import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { ExternalLink } from 'lucide-react';
import { api } from '../lib/api';
import { DataBadge } from '../components/DataBadge';

export const KnowledgeBase: React.FC = () => {
  const { data, isLoading } = useQuery({ queryKey: ['knowledge'], queryFn: api.knowledge });

  if (isLoading || !data) return <div className="panel p-8 text-sm text-slate-500">Loading knowledge registry & methodology...</div>;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold tracking-tight text-slate-900">Knowledge Base, Sources & Methodology</h1>
        <p className="text-sm text-slate-500 mt-0.5">
          Full transparency separating verified public facts, external BLS benchmarks, synthetic records, and retrieval assumptions.
        </p>
      </div>

      {/* Source Registry */}
      <div className="panel overflow-hidden">
        <div className="px-5 py-3.5 border-b border-slate-200">
          <h2 className="text-sm font-semibold text-slate-900">Source Registry</h2>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr>
                <th className="table-th">ID</th>
                <th className="table-th">Title & Summary</th>
                <th className="table-th">Provenance</th>
                <th className="table-th">Retrieved</th>
                <th className="table-th">URL</th>
              </tr>
            </thead>
            <tbody>
              {(data.sources || []).map((s: any) => (
                <tr key={s.source_id} className="hover:bg-slate-50">
                  <td className="table-td font-mono text-xs font-semibold text-slate-900 whitespace-nowrap">{s.source_id}</td>
                  <td className="table-td text-xs">
                    <div className="font-medium text-slate-900">{s.title}</div>
                    <div className="text-slate-500 mt-0.5">{s.summary}</div>
                  </td>
                  <td className="table-td whitespace-nowrap">
                    <DataBadge
                      kind={s.provenance.includes('Public') ? 'public' : s.provenance.includes('External') ? 'external' : 'synthetic'}
                      label={s.provenance}
                    />
                  </td>
                  <td className="table-td text-xs font-mono text-slate-500 whitespace-nowrap">{s.retrieval_date}</td>
                  <td className="table-td text-xs">
                    {s.url.startsWith('http') ? (
                      <a href={s.url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 text-teal-700 hover:underline">
                        Link <ExternalLink className="w-3 h-3" />
                      </a>
                    ) : (
                      <span className="font-mono text-slate-400">local</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* DB Counts + Document Breakdown */}
      <div className="grid lg:grid-cols-2 gap-5">
        <div className="panel p-5 space-y-3">
          <h2 className="text-sm font-semibold text-slate-900">Relational Database Counts (Synthetic Seed 20250901)</h2>
          <div className="grid grid-cols-2 gap-2 text-xs">
            {Object.entries(data.database_counts || {}).map(([tbl, cnt]) => (
              <div key={tbl} className="flex items-center justify-between border-b border-slate-100 py-1.5">
                <span className="font-mono text-slate-600">{tbl}</span>
                <span className="font-semibold text-slate-900 tabular-nums">{Number(cnt).toLocaleString()}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="panel p-5 space-y-3">
          <h2 className="text-sm font-semibold text-slate-900">Indexed RAG Corpus Breakdown</h2>
          <div className="space-y-2 text-xs">
            {(data.document_breakdown || []).map((d: any) => (
              <div key={`${d.source_type}-${d.provenance}`} className="flex items-center justify-between border-b border-slate-100 py-1.5">
                <div className="flex items-center gap-2">
                  <span className="font-medium text-slate-800">{d.source_type}</span>
                  <DataBadge kind={d.provenance === 'public' ? 'public' : d.provenance === 'external' ? 'external' : 'synthetic'} />
                </div>
                <span className="font-mono text-slate-700">{d.doc_count} docs · {d.chunk_count} chunks</span>
              </div>
            ))}
          </div>
          <div className="pt-2 text-xs text-slate-600 leading-relaxed bg-slate-50 border border-slate-200 rounded p-3">
            <strong>Retrieval Pipeline:</strong> {data.retrieval_methodology}
          </div>
        </div>
      </div>

      {/* KPI Definitions */}
      <div className="panel overflow-hidden">
        <div className="px-5 py-3.5 border-b border-slate-200">
          <h2 className="text-sm font-semibold text-slate-900">KPI Definitions & Formulas</h2>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr>
                <th className="table-th">KPI</th>
                <th className="table-th">Target</th>
                <th className="table-th">Formula</th>
                <th className="table-th">Source</th>
              </tr>
            </thead>
            <tbody>
              {(data.kpi_definitions || []).map((k: any) => (
                <tr key={k.kpi}>
                  <td className="table-td text-xs font-semibold text-slate-900">{k.kpi}</td>
                  <td className="table-td text-xs font-mono text-teal-800">{k.target}</td>
                  <td className="table-td text-xs font-mono text-slate-600">{k.formula}</td>
                  <td className="table-td text-xs text-slate-500">{k.source}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Known Limitations */}
      <div className="panel p-5 space-y-2">
        <h2 className="text-sm font-semibold text-slate-900">Known Limitations & Governance Notes</h2>
        <ul className="list-disc pl-5 space-y-1 text-xs text-slate-600 leading-relaxed">
          {(data.limitations || []).map((l: string) => <li key={l}>{l}</li>)}
        </ul>
      </div>
    </div>
  );
};
