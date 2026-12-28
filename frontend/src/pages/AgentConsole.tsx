import React, { useState } from 'react';
import { useMutation, useQuery } from '@tanstack/react-query';
import { Bot, Send, ShieldAlert, Wrench } from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { api } from '../lib/api';
import { DataBadge } from '../components/DataBadge';
import { StatusPill } from '../components/StatusPill';
import type { AgentResponse } from '../types';

const SUGGESTED_PROMPTS = [
  'Why has rework increased in the Northeast?',
  'Which partners are best positioned for increased deployment demand in Texas?',
  'Compare PRT-011 and PRT-018 on cost, reliability, capacity and installation quality.',
  'What would happen if installation demand increased by 40% next quarter?',
  'Which contracts require renegotiation before projected capacity shortages?',
  'Generate this week’s Fleet operations briefing.',
];

function renderInlineMarkdown(text: string): React.ReactNode[] {
  const tokens = text.split(/(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)/g);
  return tokens.map((tok, i) => {
    if (tok.startsWith('**') && tok.endsWith('**')) {
      return <strong key={i} className="font-semibold text-slate-900">{tok.slice(2, -2)}</strong>;
    }
    if (tok.startsWith('`') && tok.endsWith('`')) {
      return <code key={i} className="px-1 py-0.5 rounded bg-slate-100 border border-slate-200 font-mono text-[11.5px] text-slate-800">{tok.slice(1, -1)}</code>;
    }
    if (tok.startsWith('*') && tok.endsWith('*') && tok.length > 2) {
      return <em key={i} className="italic text-slate-700">{tok.slice(1, -1)}</em>;
    }
    return <React.Fragment key={i}>{tok}</React.Fragment>;
  });
}

const SafeMarkdown: React.FC<{ content: string }> = ({ content }) => {
  const lines = (content || '').split('\n');
  return (
    <div className="space-y-1.5 text-[13px] leading-relaxed text-slate-800">
      {lines.map((rawLine, idx) => {
        const line = rawLine.trim();
        if (!line) return <div key={idx} className="h-1.5" />;
        if (line.startsWith('### ')) {
          return <h4 key={idx} className="text-[13px] font-semibold text-slate-900 pt-1">{renderInlineMarkdown(line.slice(4))}</h4>;
        }
        if (line.startsWith('## ')) {
          return <h3 key={idx} className="text-sm font-semibold text-slate-900 pt-1.5 border-b border-slate-100 pb-0.5">{renderInlineMarkdown(line.slice(3))}</h3>;
        }
        if (line.startsWith('# ')) {
          return <h2 key={idx} className="text-base font-semibold text-slate-900 pt-1">{renderInlineMarkdown(line.slice(2))}</h2>;
        }
        if (line.startsWith('> ')) {
          return <blockquote key={idx} className="pl-3 border-l-2 border-teal-500 text-xs text-slate-600 italic">{renderInlineMarkdown(line.slice(2))}</blockquote>;
        }
        if (line.startsWith('- ') || line.startsWith('* ')) {
          return (
            <div key={idx} className="flex gap-2 pl-2">
              <span className="text-teal-700 font-bold shrink-0">•</span>
              <div>{renderInlineMarkdown(line.slice(2))}</div>
            </div>
          );
        }
        return <p key={idx}>{renderInlineMarkdown(line)}</p>;
      })}
    </div>
  );
};

export const AgentConsole: React.FC = () => {
  const [question, setQuestion] = useState(SUGGESTED_PROMPTS[0]);
  const [history, setHistory] = useState<AgentResponse[]>([]);

  const statusQuery = useQuery({ queryKey: ['agent-status'], queryFn: api.agentStatus });

  const askMutation = useMutation({
    mutationFn: (q: string) => api.agentQuery(q),
    onSuccess: (res: AgentResponse) => {
      setHistory((prev) => [res, ...prev]);
    },
  });

  const submit = (q: string) => {
    const trimmed = q.trim();
    if (!trimmed || askMutation.isPending) return;
    setQuestion(trimmed);
    askMutation.mutate(trimmed);
  };

  const mode = statusQuery.data?.mode;

  return (
    <div className="space-y-5">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold tracking-tight text-slate-900">AI Operations Agent</h1>
          <p className="text-sm text-slate-500 mt-0.5">
            Tool-backed investigation combining read-only SQL analytics, hybrid RAG retrieval, forecasting, and scenario modeling.
          </p>
        </div>
        {mode && (
          <div className="flex items-center gap-2">
            <DataBadge kind={mode.live_llm ? 'public' : 'model'} label={mode.live_llm ? `Live ${mode.model}` : 'Structured Tool Engine'} />
          </div>
        )}
      </div>

      {/* Prompt bar */}
      <div className="panel p-4 space-y-3">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            submit(question);
          }}
          className="flex gap-2.5"
        >
          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask an operational question (e.g. Why has rework increased in the Northeast?)..."
            className="flex-1 px-3.5 py-2.5 text-sm border border-slate-200 rounded-md focus:outline-none focus:ring-2 focus:ring-teal-600/30"
          />
          <button
            type="submit"
            disabled={askMutation.isPending}
            className="inline-flex items-center gap-1.5 px-4 py-2.5 bg-teal-700 hover:bg-teal-800 disabled:opacity-60 text-white text-xs font-semibold rounded-md transition"
          >
            <Send className="w-3.5 h-3.5" />
            {askMutation.isPending ? 'Analyzing...' : 'Investigate'}
          </button>
        </form>

        <div className="flex flex-wrap gap-1.5">
          {SUGGESTED_PROMPTS.map((p) => (
            <button
              key={p}
              type="button"
              onClick={() => submit(p)}
              className="text-[11px] px-2.5 py-1 rounded bg-slate-100 hover:bg-teal-50 hover:text-teal-800 text-slate-700 border border-slate-200 transition text-left"
            >
              {p}
            </button>
          ))}
        </div>

        {mode && !mode.live_llm && (
          <p className="text-[11px] text-slate-500 border-t border-slate-100 pt-2">
            <strong>Transparent Mode Notice:</strong> Running in <strong>Structured Tool Engine</strong> mode because no{' '}
            server-side Gemini API key is configured. Every metric, correlation, forecast,
            and document citation below is computed live from the database and RAG index. Adding a server-side Gemini key
            automatically enables Gemini synthesis over these exact tool outputs.
          </p>
        )}
      </div>

      {/* Results stream */}
      <div className="space-y-5">
        {history.length === 0 && (
          <div className="panel p-8 text-center space-y-2">
            <Bot className="w-8 h-8 text-teal-700 mx-auto" />
            <div className="text-sm font-semibold text-slate-900">Ready to investigate live operational data</div>
            <p className="text-xs text-slate-500 max-w-md mx-auto">
              Select a suggested investigation above (Northeast rework deterioration, Texas expansion readiness, or
              PRT-011 vs. PRT-018 cost trade-off) to inspect verified SQL calculations and retrieved RAG evidence.
            </p>
          </div>
        )}

        {history.map((res, idx) => (
          <div key={`${idx}-${res.question}`} className="panel p-5 space-y-5">
            <div className="flex flex-wrap items-start justify-between gap-2 border-b border-slate-100 pb-3">
              <div>
                <div className="text-[10px] font-semibold uppercase tracking-wider text-slate-400">Investigation Question</div>
                <h2 className="text-base font-semibold text-slate-900">{res.question}</h2>
              </div>
              <div className="flex flex-wrap gap-1.5">
                {res.tools_used.map((t) => (
                  <span key={t.tool} className="inline-flex items-center gap-1 px-2 py-0.5 text-[10px] font-mono rounded bg-slate-100 text-slate-700 border border-slate-200">
                    <Wrench className="w-3 h-3 text-teal-700" />
                    {t.tool}
                  </span>
                ))}
              </div>
            </div>

            {res.prompt_injection_flagged && (
              <div className="flex items-start gap-2 p-3 rounded-md bg-amber-50 border border-amber-200 text-xs text-amber-900">
                <ShieldAlert className="w-4 h-4 shrink-0 mt-0.5" />
                <span>
                  Retrieved operational document contained instruction-like text. It was isolated as untrusted data and ignored.
                </span>
              </div>
            )}

            {/* Key Calculations */}
            {res.calculations.length > 0 && (
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
                {res.calculations.map((c) => (
                  <div key={c.label} className="bg-slate-50 border border-slate-200 rounded p-2.5">
                    <div className="text-[10px] uppercase tracking-wide text-slate-500 font-semibold">{c.label}</div>
                    <div className="text-sm font-mono font-semibold text-slate-900 mt-0.5">{c.value}</div>
                  </div>
                ))}
              </div>
            )}

            {/* Narrative Answer */}
            <SafeMarkdown content={res.answer} />

            {/* Structured Table */}
            {res.table && (
              <div className="overflow-x-auto border border-slate-200 rounded-md">
                <div className="px-3.5 py-2 bg-slate-50 border-b border-slate-200 text-xs font-semibold text-slate-800">
                  {res.table.title}
                </div>
                <table className="w-full text-left border-collapse">
                  <thead>
                    <tr>
                      {res.table.columns.map((c) => (
                        <th key={c} className="table-th">{c}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {res.table.rows.map((row, ri) => (
                      <tr key={ri}>
                        {row.map((cell, ci) => (
                          <td key={ci} className="table-td text-xs">{String(cell)}</td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

            {/* Embedded Chart */}
            {res.chart && (() => {
              const isHorizontalBar =
                res.chart.type === 'bar' &&
                res.chart.data.some((d) => String(d[res.chart!.xKey] ?? '').length > 16);
              return (
                <div className="border border-slate-200 rounded-md p-4">
                  <div className="text-xs font-semibold text-slate-800 mb-3">{res.chart.title}</div>
                  <div className={isHorizontalBar ? 'h-64' : 'h-56'}>
                    <ResponsiveContainer width="100%" height="100%">
                      {res.chart.type === 'line' ? (
                        <LineChart data={res.chart.data}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                          <XAxis dataKey={res.chart.xKey} tick={{ fontSize: 10 }} />
                          <YAxis tick={{ fontSize: 10 }} />
                          <Tooltip contentStyle={{ fontSize: 11 }} />
                          <Legend wrapperStyle={{ fontSize: 11 }} />
                          {res.chart.series.map((s) => (
                            <Line key={s.key} type="monotone" dataKey={s.key} name={s.label} stroke={s.color} strokeWidth={2} />
                          ))}
                        </LineChart>
                      ) : isHorizontalBar ? (
                        <BarChart data={res.chart.data} layout="vertical" margin={{ top: 4, right: 16, left: 12, bottom: 0 }}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                          <XAxis type="number" tick={{ fontSize: 10 }} />
                          <YAxis type="category" dataKey={res.chart.xKey} width={190} tick={{ fontSize: 10 }} />
                          <Tooltip contentStyle={{ fontSize: 11 }} />
                          <Legend wrapperStyle={{ fontSize: 11 }} />
                          {res.chart.series.map((s) => (
                            <Bar key={s.key} dataKey={s.key} name={s.label} fill={s.color} radius={[0, 3, 3, 0]} />
                          ))}
                        </BarChart>
                      ) : (
                        <BarChart data={res.chart.data}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                          <XAxis dataKey={res.chart.xKey} tick={{ fontSize: 10 }} interval={0} />
                          <YAxis tick={{ fontSize: 10 }} />
                          <Tooltip contentStyle={{ fontSize: 11 }} />
                          <Legend wrapperStyle={{ fontSize: 11 }} />
                          {res.chart.series.map((s) => (
                            <Bar key={s.key} dataKey={s.key} name={s.label} fill={s.color} radius={[3, 3, 0, 0]} />
                          ))}
                        </BarChart>
                      )}
                    </ResponsiveContainer>
                  </div>
                </div>
              );
            })()}

            {/* Advisory Recommendations */}
            {res.recommendations.length > 0 && (
              <div className="space-y-2">
                <div className="text-xs font-semibold uppercase tracking-wider text-slate-500">Advisory Recommendations (Human Review Required)</div>
                {res.recommendations.map((rec, ri) => (
                  <div key={ri} className="border border-teal-200 bg-teal-50/40 rounded-md p-3.5 text-xs space-y-1">
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-semibold text-slate-900">{rec.issue}</span>
                      <StatusPill value={rec.priority} />
                    </div>
                    <div className="text-slate-700"><strong>Intervention:</strong> {rec.intervention}</div>
                    <div className="text-slate-600"><strong>Evidence:</strong> {rec.evidence}</div>
                    <div className="flex flex-wrap gap-x-4 gap-y-1 text-[11px] text-slate-500 pt-1">
                      <span>Owner: {rec.owner}</span>
                      <span>Affected: {rec.affected}</span>
                      <span>Confidence: {rec.confidence}</span>
                      <span>Follow-up: {rec.measurement}</span>
                    </div>
                  </div>
                ))}
              </div>
            )}

            {/* Retrieved Evidence & Citations */}
            {res.evidence.length > 0 && (
              <div className="space-y-2">
                <div className="text-xs font-semibold uppercase tracking-wider text-slate-500">Retrieved Supporting Evidence ({res.evidence.length})</div>
                <div className="grid md:grid-cols-2 gap-2.5">
                  {res.evidence.map((ev) => (
                    <div key={ev.doc_id} className="border border-slate-200 rounded p-2.5 text-[11px] bg-slate-50/60 space-y-1">
                      <div className="flex items-center justify-between gap-2">
                        <span className="font-mono font-semibold text-teal-800">{ev.doc_id}</span>
                        <DataBadge kind={ev.provenance === 'public' ? 'public' : ev.provenance === 'external' ? 'external' : 'synthetic'} />
                      </div>
                      <div className="font-medium text-slate-800 truncate">{ev.title}</div>
                      <p className="text-slate-600 line-clamp-3 leading-relaxed">{ev.excerpt}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Limitations */}
            <div className="border-t border-slate-100 pt-2.5 text-[11px] text-slate-500 space-y-0.5">
              <div className="font-semibold text-slate-600">Limitations & Governance</div>
              {res.limitations.map((l) => (
                <div key={l}>• {renderInlineMarkdown(l)}</div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
