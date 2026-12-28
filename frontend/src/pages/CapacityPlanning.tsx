import React, { useEffect, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import {
  Area,
  CartesianGrid,
  ComposedChart,
  Legend,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { api } from '../lib/api';
import { DataBadge } from '../components/DataBadge';
import { StatusPill } from '../components/StatusPill';

export const CapacityPlanning: React.FC<{ region: string }> = ({ region }) => {
  const [demandGrowth, setDemandGrowth] = useState(0);
  const [capChange, setCapChange] = useState(0);
  const [availability, setAvailability] = useState(100);
  const [productivity, setProductivity] = useState(0);
  const [rateChange, setRateChange] = useState(0);
  const [addedSlots, setAddedSlots] = useState(0);

  useEffect(() => {
    setDemandGrowth(0);
    setCapChange(0);
    setAvailability(100);
    setProductivity(0);
    setRateChange(0);
    setAddedSlots(0);
  }, [region]);

  const fcQuery = useQuery({
    queryKey: ['forecast', region],
    queryFn: () => api.forecast(region),
  });

  const simQuery = useQuery({
    queryKey: ['scenario', region, demandGrowth, capChange, availability, productivity, rateChange, addedSlots],
    queryFn: () =>
      api.simulate({
        region,
        demand_growth_pct: demandGrowth,
        capacity_change_pct: capChange,
        tech_availability_pct: availability,
        productivity_gain_pct: productivity,
        rate_change_pct: rateChange,
        additional_monthly_partner_slots: addedSlots,
      }),
  });

  const fc = fcQuery.data;
  const sim = simQuery.data;

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold tracking-tight text-slate-900">Deployment & Capacity Planning</h1>
          <p className="text-sm text-slate-500 mt-0.5">
            Historical actuals vs. 6-month statistical demand forecast ({region}) and live scenario modeling.
          </p>
        </div>
        <div className="flex gap-2">
          <DataBadge kind="model" label="Forecast" />
          <DataBadge kind="scenario" label="What-If Simulator" />
        </div>
      </div>

      {/* Forecast Chart */}
      <div className="panel p-5">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h2 className="text-sm font-semibold text-slate-900">Demand vs. Available Capacity (18M Actual + 6M Forecast)</h2>
            <p className="text-xs text-slate-500">Texas embeds a seeded Q1–Q2 2027 enterprise expansion surge</p>
          </div>
        </div>
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <ComposedChart data={fc?.series || []} margin={{ top: 8, right: 16, left: -8, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis dataKey="month" tick={{ fontSize: 11, fill: '#64748b' }} />
              <YAxis tick={{ fontSize: 11, fill: '#64748b' }} />
              <Tooltip contentStyle={{ fontSize: 12, borderRadius: 6 }} />
              <Legend wrapperStyle={{ fontSize: 11 }} />
              <Area type="monotone" dataKey="upper_bound" name="Upper Band" stroke="#0d9488" strokeOpacity={0.35} strokeWidth={1} fill="#99f6e4" fillOpacity={0.28} />
              <Line type="monotone" dataKey="deployments_count" name="Demand (Actual/Forecast)" stroke="#0f766e" strokeWidth={2.2} dot={{ r: 2 }} />
              <Line type="monotone" dataKey="available_capacity" name="Available Capacity" stroke="#1e293b" strokeWidth={2} strokeDasharray="5 4" dot={false} />
            </ComposedChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Regional forecast table */}
      <div className="panel overflow-hidden">
        <div className="px-5 py-3.5 border-b border-slate-200 flex items-center justify-between">
          <h2 className="text-sm font-semibold text-slate-900">Next 6-Month Regional Capacity Gap & Holdout Error</h2>
          <span className="text-[11px] font-mono text-slate-500">3M holdout MAPE / RMSE</span>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr>
                <th className="table-th">Region</th>
                <th className="table-th text-right">6M Demand</th>
                <th className="table-th text-right">6M Capacity</th>
                <th className="table-th text-right">Min Mo. Gap</th>
                <th className="table-th text-right">Peak Util</th>
                <th className="table-th text-right">Shortage Mos.</th>
                <th className="table-th text-right">Holdout MAPE</th>
                <th className="table-th">Risk</th>
              </tr>
            </thead>
            <tbody>
              {(fc?.regional_summary || []).map((r: any) => (
                <tr key={r.region} className="hover:bg-slate-50">
                  <td className="table-td font-medium text-slate-900 text-xs">{r.region}</td>
                  <td className="table-td text-right text-xs tabular-nums">{r.next_6m_demand}</td>
                  <td className="table-td text-right text-xs tabular-nums">{r.next_6m_capacity}</td>
                  <td className={`table-td text-right text-xs tabular-nums font-medium ${r.min_monthly_gap < 0 ? 'text-rose-700' : 'text-emerald-700'}`}>
                    {r.min_monthly_gap > 0 ? `+${r.min_monthly_gap}` : r.min_monthly_gap}
                  </td>
                  <td className="table-td text-right text-xs tabular-nums">{r.peak_utilization_pct}%</td>
                  <td className="table-td text-right text-xs tabular-nums">{r.shortage_months}</td>
                  <td className="table-td text-right text-xs tabular-nums text-slate-500">{r.holdout_mape_pct}%</td>
                  <td className="table-td"><StatusPill value={r.risk_level} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Interactive Scenario Simulator */}
      <div className="panel p-5 space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-base font-semibold text-slate-900">Dynamic Scenario Simulator ({region})</h2>
            <p className="text-xs text-slate-500">Adjust planning assumptions to recalculate gap, utilization, rework elasticity, and spend live.</p>
          </div>
          <button
            onClick={() => {
              setDemandGrowth(0);
              setCapChange(0);
              setAvailability(100);
              setProductivity(0);
              setRateChange(0);
              setAddedSlots(0);
            }}
            className="text-xs px-3 py-1.5 border border-slate-200 rounded hover:bg-slate-50 text-slate-600"
          >
            Reset Baseline
          </button>
        </div>

        <div className="grid md:grid-cols-3 gap-5">
          {[
            { label: 'Demand Growth (%)', val: demandGrowth, set: setDemandGrowth, min: -25, max: 100, step: 5, fmt: (v: number) => `${v >= 0 ? '+' : ''}${v}%` },
            { label: 'Partner Capacity Change (%)', val: capChange, set: setCapChange, min: -25, max: 100, step: 5, fmt: (v: number) => `${v >= 0 ? '+' : ''}${v}%` },
            { label: 'Technician Availability (%)', val: availability, set: setAvailability, min: 70, max: 115, step: 1, fmt: (v: number) => `${v}%` },
            { label: 'Productivity Gain (%)', val: productivity, set: setProductivity, min: -15, max: 35, step: 1, fmt: (v: number) => `${v >= 0 ? '+' : ''}${v}%` },
            { label: 'Partner Rate Change (%)', val: rateChange, set: setRateChange, min: -20, max: 30, step: 1, fmt: (v: number) => `${v >= 0 ? '+' : ''}${v}%` },
            { label: 'Add Partner Slots / Mo', val: addedSlots, set: setAddedSlots, min: 0, max: 120, step: 5, fmt: (v: number) => `+${v}` },
          ].map((s) => (
            <div key={s.label} className="space-y-1.5">
              <div className="flex justify-between text-xs">
                <span className="font-medium text-slate-700">{s.label}</span>
                <span className="font-mono font-semibold text-teal-700">{s.fmt(s.val)}</span>
              </div>
              <input
                type="range"
                min={s.min}
                max={s.max}
                step={s.step}
                value={s.val}
                onChange={(e) => s.set(Number(e.target.value))}
                className="w-full accent-teal-700"
              />
            </div>
          ))}
        </div>

        {sim && (
          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-3 pt-2 border-t border-slate-100">
            {[
              ['Monthly Demand', `${sim.baseline.monthly_demand}`, `${sim.simulated.monthly_demand}`, 'neutral'],
              ['Monthly Capacity Gap', `${sim.baseline.monthly_gap > 0 ? '+' : ''}${sim.baseline.monthly_gap}`, `${sim.simulated.monthly_gap > 0 ? '+' : ''}${sim.simulated.monthly_gap}`, sim.simulated.monthly_gap < 0 ? 'bad' : 'good'],
              ['Utilization %', `${sim.baseline.utilization_pct}%`, `${sim.simulated.utilization_pct}%`, sim.simulated.utilization_pct > 92 ? 'warn' : 'good'],
              ['Est. Rework Rate', `${sim.baseline.rework_rate_pct}%`, `${sim.simulated.rework_rate_pct}%`, sim.simulated.rework_rate_pct >= 5 ? 'bad' : 'good'],
              ['Unit Cost / Deploy', `$${sim.baseline.avg_cost_per_deployment.toLocaleString()}`, `$${sim.simulated.avg_cost_per_deployment.toLocaleString()}`, 'neutral'],
              ['Monthly Total Spend', `$${(sim.baseline.monthly_total_spend / 1000).toFixed(0)}k`, `$${(sim.simulated.monthly_total_spend / 1000).toFixed(0)}k`, 'neutral'],
              ['Est. On-Time %', `${sim.baseline.on_time_arrival_pct}%`, `${sim.simulated.on_time_arrival_pct}%`, sim.simulated.on_time_arrival_pct < 95 ? 'warn' : 'good'],
              ['Extra Techs Needed', '0', `+${sim.deltas.estimated_additional_techs_needed}`, sim.deltas.estimated_additional_techs_needed > 0 ? 'bad' : 'good'],
            ].map(([label, base, next, st]) => (
              <div key={String(label)} className="bg-slate-50 border border-slate-200 rounded-md p-3">
                <div className="text-[10px] font-semibold uppercase tracking-wide text-slate-500">{label}</div>
                <div className="mt-1 flex items-baseline justify-between gap-2">
                  <span className="text-xs text-slate-400 line-through font-mono">{base}</span>
                  <span className={`text-base font-semibold font-mono ${st === 'bad' ? 'text-rose-700' : st === 'good' ? 'text-emerald-700' : st === 'warn' ? 'text-amber-700' : 'text-slate-900'}`}>
                    {next}
                  </span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
