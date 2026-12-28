import React from 'react';
import {
  Activity,
  BarChart3,
  BookOpen,
  Bot,
  Briefcase,
  Building2,
  FileSearch,
  Home,
  Menu,
  Users,
  X,
} from 'lucide-react';
import type { NavPage } from '../types';
import { DataBadge } from './DataBadge';

interface LayoutProps {
  page: NavPage;
  onNavigate: (p: NavPage) => void;
  region: string;
  onRegionChange: (r: string) => void;
  children: React.ReactNode;
}

const NAV_ITEMS: Array<{ id: NavPage; label: string; icon: React.ComponentType<{ className?: string }> }> = [
  { id: 'overview', label: 'Executive Overview', icon: Activity },
  { id: 'partners', label: 'Partner Intelligence', icon: Building2 },
  { id: 'technicians', label: 'Technician Intelligence', icon: Users },
  { id: 'capacity', label: 'Capacity & Scenarios', icon: BarChart3 },
  { id: 'commercial', label: 'Commercial Intelligence', icon: Briefcase },
  { id: 'field', label: 'Field Intelligence', icon: FileSearch },
  { id: 'agent', label: 'AI Operations Agent', icon: Bot },
  { id: 'knowledge', label: 'Knowledge & Methodology', icon: BookOpen },
];

const REGIONS = ['All Regions', 'Northeast', 'West', 'Midwest', 'Southeast', 'Texas'];

export const Layout: React.FC<LayoutProps> = ({ page, onNavigate, region, onRegionChange, children }) => {
  const [mobileOpen, setMobileOpen] = React.useState(false);

  const navContent = (
    <div className="flex flex-col h-full bg-[#0f172a] text-slate-200">
      <div className="px-5 py-4 border-b border-slate-800 flex items-center justify-between">
        <button onClick={() => onNavigate('landing')} className="text-left group">
          <div className="flex items-center gap-2">
            <div className="w-6 h-6 rounded bg-teal-600 flex items-center justify-center text-[11px] font-bold text-white tracking-tight">
              FI
            </div>
            <span className="font-semibold text-[15px] text-white tracking-tight">Fleet Intelligence</span>
          </div>
          <p className="mt-1 text-[10px] text-slate-400 uppercase tracking-wider">Partner Ops Decision Platform</p>
        </button>
        <button className="lg:hidden text-slate-400" onClick={() => setMobileOpen(false)}>
          <X className="w-5 h-5" />
        </button>
      </div>

      <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
        <button
          onClick={() => {
            onNavigate('landing');
            setMobileOpen(false);
          }}
          className={`w-full flex items-center gap-2.5 px-3 py-2 rounded-md text-[13px] font-medium transition ${
            page === 'landing' ? 'bg-slate-800 text-white' : 'text-slate-400 hover:bg-slate-800/60 hover:text-slate-100'
          }`}
        >
          <Home className="w-4 h-4 shrink-0" />
          Case Study Overview
        </button>
        <div className="pt-3 pb-1 px-3 text-[10px] font-semibold uppercase tracking-wider text-slate-500">
          Operations Console
        </div>
        {NAV_ITEMS.map(({ id, label, icon: Icon }) => {
          const active = page === id;
          return (
            <button
              key={id}
              onClick={() => {
                onNavigate(id);
                setMobileOpen(false);
              }}
              className={`w-full text-left flex items-center gap-2.5 px-3 py-2 rounded-md text-[13px] font-medium transition ${
                active
                  ? 'bg-teal-700/25 text-teal-300 border border-teal-600/30'
                  : 'text-slate-300 hover:bg-slate-800/70 hover:text-white border border-transparent'
              }`}
            >
              <Icon className="w-4 h-4 shrink-0" />
              <span className="truncate">{label}</span>
            </button>
          );
        })}
      </nav>

      <div className="px-4 py-3.5 border-t border-slate-800 text-[11px] text-slate-400 leading-relaxed">
        <div className="font-medium text-slate-300">Independent PoC</div>
        <div>Author: Nandlal Duggirala</div>
        <div className="mt-1 text-[10px] text-slate-500">Not affiliated with or endorsed by Meter. Uses synthetic operational data.</div>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen flex bg-[#f7f8fa]">
      {/* Desktop sidebar */}
      <aside className="hidden lg:block w-64 shrink-0 fixed inset-y-0 left-0 z-30">{navContent}</aside>

      {/* Mobile drawer */}
      {mobileOpen && (
        <div className="lg:hidden fixed inset-0 z-50 flex">
          <div className="fixed inset-0 bg-slate-900/50" onClick={() => setMobileOpen(false)} />
          <div className="relative w-64 max-w-[85vw] h-full">{navContent}</div>
        </div>
      )}

      {/* Main content */}
      <div className="flex-1 lg:pl-64 flex flex-col min-w-0">
        <header className="sticky top-0 z-20 bg-white/95 backdrop-blur border-b border-slate-200 px-4 sm:px-6 h-14 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3 min-w-0">
            <button className="lg:hidden p-1.5 rounded hover:bg-slate-100" onClick={() => setMobileOpen(true)}>
              <Menu className="w-5 h-5 text-slate-700" />
            </button>
            <DataBadge kind="synthetic" label="Synthetic Dataset · Seed 20250901" />
            <span className="hidden md:inline text-xs text-slate-500 truncate">
              Public Meter facts (`PUB-*`) & BLS wages (`EXT-*`) tagged separately
            </span>
          </div>
          <div className="flex items-center gap-2 shrink-0">
            <label htmlFor="region-select" className="hidden sm:inline text-[11px] font-medium text-slate-500 uppercase tracking-wide whitespace-nowrap">
              Region
            </label>
            <select
              id="region-select"
              value={region}
              onChange={(e) => onRegionChange(e.target.value)}
              className="text-xs font-medium text-slate-700 bg-slate-50 border border-slate-200 rounded-md px-2.5 py-1.5 whitespace-nowrap focus:outline-none focus:ring-2 focus:ring-teal-600/30"
            >
              {REGIONS.map((r) => (
                <option key={r} value={r}>
                  {r}
                </option>
              ))}
            </select>
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 max-w-[1440px] w-full mx-auto">{children}</main>
      </div>
    </div>
  );
};
