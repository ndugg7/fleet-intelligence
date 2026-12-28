import React from 'react';
import { ArrowRight, BarChart3, Bot, Database, FileText, ShieldCheck, Video } from 'lucide-react';
import type { NavPage } from '../types';
import { DataBadge } from '../components/DataBadge';

export const LandingPage: React.FC<{ onNavigate: (p: NavPage) => void }> = ({ onNavigate }) => {
  return (
    <div className="min-h-screen bg-[#f7f8fa] text-slate-900">
      {/* Top Bar */}
      <header className="bg-white border-b border-slate-200">
        <div className="max-w-6xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-7 h-7 rounded bg-teal-700 flex items-center justify-center text-xs font-bold text-white">FI</div>
            <div>
              <div className="font-semibold text-[15px] tracking-tight text-slate-900">Fleet Intelligence</div>
              <div className="text-[10px] text-slate-500 uppercase tracking-wider">Independent Case Study · Nandlal Duggirala</div>
            </div>
          </div>
          <button
            onClick={() => onNavigate('overview')}
            className="inline-flex items-center gap-1.5 bg-teal-700 hover:bg-teal-800 text-white text-xs font-semibold px-4 py-2 rounded-md transition"
          >
            Open Interactive Demo
            <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-6 py-12 space-y-12">
        {/* Hero */}
        <section className="grid lg:grid-cols-12 gap-8 items-start">
          <div className="lg:col-span-8 space-y-5">
            <div className="flex flex-wrap items-center gap-2">
              <DataBadge kind="synthetic" label="Independent Proof of Concept" />
              <DataBadge kind="public" label="Informed by Public Meter Info" />
            </div>
            <h1 className="text-3xl sm:text-4xl font-semibold tracking-tight text-slate-900 leading-[1.15]">
              AI-Powered Partner Operations & Deployment Intelligence Platform
            </h1>
            <p className="text-[15px] text-slate-600 leading-relaxed max-w-2xl">
              Built by <strong>Nandlal Duggirala</strong> as an independent operational prototype exploring how a
              vertically integrated enterprise networking deployment ecosystem (such as Meter Fleet) can monitor
              partner quality, forecast regional capacity gaps, balance rate-versus-rework trade-offs, and investigate
              field evidence with a tool-backed AI agent.
            </p>
            <div className="flex flex-wrap gap-3 pt-1">
              <button
                onClick={() => onNavigate('overview')}
                className="inline-flex items-center gap-2 bg-slate-900 hover:bg-slate-800 text-white text-sm font-medium px-5 py-2.5 rounded-md transition"
              >
                Open Interactive Demo
                <ArrowRight className="w-4 h-4" />
              </button>
              <button
                onClick={() => onNavigate('agent')}
                className="inline-flex items-center gap-2 bg-white hover:bg-slate-50 border border-slate-300 text-slate-800 text-sm font-medium px-5 py-2.5 rounded-md transition"
              >
                <Bot className="w-4 h-4 text-teal-700" />
                Try AI Operations Agent
              </button>
              <button
                onClick={() => onNavigate('knowledge')}
                className="inline-flex items-center gap-2 bg-white hover:bg-slate-50 border border-slate-300 text-slate-700 text-sm font-medium px-5 py-2.5 rounded-md transition"
              >
                Source Registry & Methodology
              </button>
            </div>
          </div>

          <div className="lg:col-span-4 panel p-5 space-y-4">
            <div className="text-xs font-semibold uppercase tracking-wider text-slate-500">Operational Benchmarks Modeled</div>
            <div className="space-y-3 text-sm">
              <div className="flex items-center justify-between border-b border-slate-100 pb-2">
                <span className="text-slate-600">On-Time Arrival Target</span>
                <span className="font-mono font-semibold text-slate-900">≥ 95.0%</span>
              </div>
              <div className="flex items-center justify-between border-b border-slate-100 pb-2">
                <span className="text-slate-600">Documentation Completeness</span>
                <span className="font-mono font-semibold text-slate-900">100.0%</span>
              </div>
              <div className="flex items-center justify-between border-b border-slate-100 pb-2">
                <span className="text-slate-600">Installation Rework Cap</span>
                <span className="font-mono font-semibold text-slate-900">&lt; 5.0%</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-slate-600">Synthetic Records</span>
                <span className="font-mono font-semibold text-slate-900">10,500 deploys</span>
              </div>
            </div>
            <p className="text-[11px] text-slate-500 leading-relaxed pt-1 border-t border-slate-100">
              <strong>Disclaimer:</strong> Fleet Intelligence is not an official Meter product and implies no affiliation,
              endorsement, or employment with Meter. No proprietary Meter data, internal contracts, or customer records are used.
            </p>
          </div>
        </section>

        {/* Problem / Solution */}
        <section className="grid md:grid-cols-2 gap-6">
          <div className="panel p-6 space-y-2.5">
            <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-500">The Business Problem</h2>
            <p className="text-sm text-slate-700 leading-relaxed">
              Scaling physical enterprise network deployments across hundreds of distributed sites creates four compounding
              challenges: rising rework caused by site-prep and documentation gaps, regional capacity shortages ahead of
              pipeline surges, hidden total-cost penalties from selecting lowest-rate partners, and unstructured field reports
              disconnected from KPI dashboards.
            </p>
          </div>
          <div className="panel p-6 space-y-2.5">
            <h2 className="text-sm font-semibold uppercase tracking-wider text-teal-700">The Proposed Solution</h2>
            <p className="text-sm text-slate-700 leading-relaxed">
              Fleet Intelligence unifies relational operational analytics, statistical capacity forecasting, transparent
              scenario simulation, and hybrid BM25 + semantic RAG retrieval inside a single decision-support console —
              answering <strong>what is happening</strong>, <strong>why</strong>, <strong>what comes next</strong>, and
              <strong> what actions a partnership manager should review</strong>.
            </p>
          </div>
        </section>

        {/* Capabilities */}
        <section className="space-y-4">
          <h2 className="text-lg font-semibold tracking-tight text-slate-900">Core Capabilities</h2>
          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {[
              { icon: BarChart3, title: 'Partner & KPI Scorecards', desc: 'Transparent 30/25/25/20 weighted scoring across 40 partners and 600 technicians with root-cause alerts.' },
              { icon: Database, title: 'Forecasting & Scenarios', desc: '6-month regional demand vs. capacity forecast with holdout MAPE/RMSE and interactive what-if simulation.' },
              { icon: Bot, title: 'Tool-Backed AI Agent', desc: 'Read-only SQL guard, hybrid RAG citations, cost trade-off tables, and prompt-injection isolation.' },
              { icon: ShieldCheck, title: 'Full Provenance & Audit', desc: 'Every metric and snippet tagged as Synthetic Data, Verified Public, External BLS, or Model Interpretation.' },
            ].map(({ icon: Icon, title, desc }) => (
              <div key={title} className="panel p-5 space-y-2">
                <Icon className="w-5 h-5 text-teal-700" />
                <div className="text-sm font-semibold text-slate-900">{title}</div>
                <p className="text-xs text-slate-600 leading-relaxed">{desc}</p>
              </div>
            ))}
          </div>
        </section>

        {/* Architecture */}
        <section className="panel p-6 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-500">System Architecture Overview</h2>
            <span className="text-[11px] font-mono text-slate-400">React + FastAPI + SQLAlchemy + Hybrid RAG</span>
          </div>
          <div className="grid sm:grid-cols-4 gap-3 text-xs">
            {[
              ['1. Data & Knowledge', '40 partners · 600 techs · 10k hist + 500 upcoming · 728 indexed KB docs · BLS SOC 49-2022 benchmarks'],
              ['2. Storage & Retrieval', 'SQLite local default (PostgreSQL/pgvector Docker ready) + BM25Okapi & TF-IDF/SVD hybrid RRF index'],
              ['3. Analytics & Agent', 'FastAPI · KPI Engine · Forecasting · Scenario Simulator · Read-Only SQL Guard · Gemini API / Tool Engine'],
              ['4. Decision UI', 'React 18 · TypeScript · Tailwind · Recharts · TanStack Query · 8 operational consoles + MD reports'],
            ].map(([h, b]) => (
              <div key={h} className="bg-slate-50 border border-slate-200 rounded-md p-3.5 space-y-1">
                <div className="font-semibold text-slate-800">{h}</div>
                <div className="text-slate-600 leading-relaxed">{b}</div>
              </div>
            ))}
          </div>
        </section>

        {/* Placeholders for future assets */}
        <section className="grid md:grid-cols-3 gap-4">
          <div className="panel p-5 border-dashed border-slate-300 bg-slate-50/50 space-y-1.5">
            <div className="flex items-center gap-2 text-xs font-semibold text-slate-700">
              <FileText className="w-4 h-4 text-slate-400" />
              Executive Brief
            </div>
            <p className="text-xs text-slate-500">To be populated after final review. Live downloadable briefings are available inside the demo.</p>
          </div>
          <div className="panel p-5 border-dashed border-slate-300 bg-slate-50/50 space-y-1.5">
            <div className="flex items-center gap-2 text-xs font-semibold text-slate-700">
              <Video className="w-4 h-4 text-slate-400" />
              Video Walkthrough
            </div>
            <p className="text-xs text-slate-500">Placeholder — walkthrough recording to be linked here once published.</p>
          </div>
          <div className="panel p-5 space-y-1.5">
            <div className="flex items-center justify-between gap-2">
              <div className="text-xs font-semibold text-slate-700">GitHub Repository</div>
              <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-slate-100 text-slate-600 border border-slate-200">Private</span>
            </div>
            <a
              href="https://github.com/ndugg7/fleet-intelligence"
              target="_blank"
              rel="noreferrer"
              className="text-xs font-medium text-teal-700 hover:underline break-all"
            >
              github.com/ndugg7/fleet-intelligence
            </a>
            <p className="text-[11px] text-slate-500">Standalone private repository; visibility remains private until approved.</p>
          </div>
        </section>
      </main>
    </div>
  );
};
