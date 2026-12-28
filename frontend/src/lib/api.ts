const API_BASE = import.meta.env.VITE_API_BASE_URL || '';

async function fetchJson<T>(url: string, init?: RequestInit): Promise<T> {
  const resp = await fetch(`${API_BASE}${url}`, {
    headers: { 'Content-Type': 'application/json' },
    ...init,
  });
  if (!resp.ok) {
    const body = await resp.text().catch(() => '');
    throw new Error(`API ${resp.status}: ${body || resp.statusText}`);
  }
  return resp.json() as Promise<T>;
}

export const api = {
  health: () => fetchJson<any>('/api/health'),
  overview: (region?: string, months = 18) => {
    const qs = new URLSearchParams();
    if (region && region !== 'All Regions') qs.set('region', region);
    qs.set('months', String(months));
    return fetchJson<any>(`/api/overview?${qs.toString()}`);
  },
  partners: (params?: { region?: string; tier?: string; standing?: string; search?: string }) => {
    const qs = new URLSearchParams();
    if (params?.region && params.region !== 'All Regions') qs.set('region', params.region);
    if (params?.tier) qs.set('tier', params.tier);
    if (params?.standing) qs.set('standing', params.standing);
    if (params?.search) qs.set('search', params.search);
    return fetchJson<any>(`/api/partners?${qs.toString()}`);
  },
  partnerDetail: (partnerId: string) => fetchJson<any>(`/api/partners/${partnerId}`),
  technicians: (params?: { region?: string; experience_band?: string; search?: string }) => {
    const qs = new URLSearchParams();
    if (params?.region && params.region !== 'All Regions') qs.set('region', params.region);
    if (params?.experience_band) qs.set('experience_band', params.experience_band);
    if (params?.search) qs.set('search', params.search);
    return fetchJson<any>(`/api/technicians?${qs.toString()}`);
  },
  forecast: (region?: string) => {
    const qs = region && region !== 'All Regions' ? `?region=${encodeURIComponent(region)}` : '';
    return fetchJson<any>(`/api/deployments/forecast${qs}`);
  },
  upcoming: (region?: string) => {
    const qs = region && region !== 'All Regions' ? `?region=${encodeURIComponent(region)}` : '';
    return fetchJson<any>(`/api/deployments/upcoming${qs}`);
  },
  simulate: (payload: Record<string, any>) =>
    fetchJson<any>('/api/deployments/scenario', { method: 'POST', body: JSON.stringify(payload) }),
  commercial: (region?: string) => {
    const qs = region && region !== 'All Regions' ? `?region=${encodeURIComponent(region)}` : '';
    return fetchJson<any>(`/api/commercial${qs}`);
  },
  fieldSummary: (region?: string) => {
    const qs = region && region !== 'All Regions' ? `?region=${encodeURIComponent(region)}` : '';
    return fetchJson<any>(`/api/field-intel/summary${qs}`);
  },
  fieldSearch: (q: string, region?: string, sourceType?: string) => {
    const qs = new URLSearchParams({ q });
    if (region && region !== 'All Regions') qs.set('region', region);
    if (sourceType) qs.set('source_type', sourceType);
    return fetchJson<any>(`/api/field-intel/search?${qs.toString()}`);
  },
  agentStatus: () => fetchJson<any>('/api/agent/status'),
  agentQuery: (question: string) =>
    fetchJson<any>('/api/agent/query', { method: 'POST', body: JSON.stringify({ question }) }),
  knowledge: () => fetchJson<any>('/api/knowledge'),
  reportUrl: (kind: 'executive-briefing' | 'negotiation-brief' | 'partner', idOrRegion?: string) => {
    if (kind === 'partner' && idOrRegion) return `${API_BASE}/api/reports/partner-review/${idOrRegion}`;
    if (kind === 'negotiation-brief') return `${API_BASE}/api/reports/negotiation-brief`;
    const qs = idOrRegion && idOrRegion !== 'All Regions' ? `?region=${encodeURIComponent(idOrRegion)}` : '';
    return `${API_BASE}/api/reports/executive-briefing${qs}`;
  },
};
