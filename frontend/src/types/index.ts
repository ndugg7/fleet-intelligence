export type NavPage =
  | 'landing'
  | 'overview'
  | 'partners'
  | 'technicians'
  | 'capacity'
  | 'commercial'
  | 'field'
  | 'agent'
  | 'knowledge';

export interface OverviewResponse {
  kpis: {
    total_deployments: number;
    upcoming_deployments: number;
    active_partners: number;
    active_technicians: number;
    on_time_arrival_pct: number;
    doc_completeness_pct: number;
    rework_rate_pct: number;
    avg_cost_per_deployment: number;
    total_rework_cost: number;
    avg_csat: number;
    capacity_utilization_pct: number;
    at_risk_partners_count: number;
    forecast_shortage_months: number;
  };
  targets: {
    on_time_arrival_pct: number;
    doc_completeness_pct: number;
    rework_rate_pct: number;
  };
  deltas_recent_4m: {
    on_time_delta?: number;
    doc_delta?: number;
    rework_delta?: number;
    cost_delta?: number;
  };
  trends: Array<{
    month: string;
    deployments: number;
    on_time_pct: number;
    doc_complete_pct: number;
    rework_pct: number;
    avg_cost: number;
    avg_utilization: number;
  }>;
  regional_summary: Array<{
    region: string;
    deployments: number;
    on_time_pct: number;
    doc_complete_pct: number;
    rework_pct: number;
    avg_cost: number;
    avg_csat: number;
    avg_utilization: number;
    total_rework_cost: number;
  }>;
  at_risk_partners: Array<{
    partner_id: string;
    name: string;
    region: string;
    tier: string;
    deployments: number;
    on_time_pct: number;
    doc_complete_pct: number;
    rework_pct: number;
    avg_cost: number;
    avg_csat: number;
    composite_score: number;
    standing: string;
  }>;
  shortage_alerts: Array<{
    region: string;
    month: string;
    forecast_demand: number;
    available_capacity: number;
    capacity_gap: number;
    utilization_pct: number;
  }>;
  provenance: string;
}

export interface PartnerListItem {
  partner_id: string;
  name: string;
  primary_region: string;
  hq_city: string;
  hq_state: string;
  tier: string;
  status: string;
  account_manager: string;
  tech_count: number;
  monthly_capacity: number;
  avg_monthly_volume: number;
  utilization_pct: number;
  base_hourly_rate: number;
  training_program_score: number;
  deployments: number;
  on_time_pct: number;
  doc_complete_pct: number;
  rework_pct: number;
  avg_csat: number;
  avg_base_cost: number;
  avg_total_cost: number;
  total_rework_cost: number;
  effective_clean_cost: number;
  composite_score: number;
  standing: string;
  renewal_date: string;
  contract_status: string;
}

export interface AgentResponse {
  question: string;
  answer: string;
  tools_used: Array<{ tool: string; status: string; detail: string }>;
  calculations: Array<{ label: string; value: string }>;
  evidence: Array<{
    doc_id: string;
    title: string;
    source_type: string;
    provenance: string;
    region: string | null;
    partner_id: string | null;
    doc_date: string;
    score: number;
    excerpt: string;
    source_url: string | null;
    untrusted_instruction_flagged?: boolean;
  }>;
  citations: Array<{ id: string; label: string; provenance: string; source_url: string | null }>;
  recommendations: Array<{
    issue: string;
    evidence: string;
    affected: string;
    impact: string;
    confidence: string;
    intervention: string;
    owner: string;
    priority: string;
    measurement: string;
  }>;
  chart: {
    type: 'bar' | 'line';
    title: string;
    xKey: string;
    series: Array<{ key: string; label: string; color: string }>;
    data: Array<Record<string, string | number>>;
  } | null;
  table: {
    title: string;
    columns: string[];
    rows: Array<Array<string | number>>;
  } | null;
  limitations: string[];
  mode: {
    provider: string;
    model: string;
    mode_label: string;
    live_llm: boolean;
  };
  prompt_injection_flagged: boolean;
}
