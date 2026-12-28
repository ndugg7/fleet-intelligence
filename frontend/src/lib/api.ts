const RAW_BASE = (import.meta.env.VITE_API_BASE_URL || '').trim();
const API_BASE = RAW_BASE.replace(/\/+$/, '');
const DEFAULT_TIMEOUT_MS = 45_000; // Tolerates Render free-tier cold starts

async function fetchJson<T>(url: string, init?: RequestInit, retries = 2): Promise<T> {
  const controller = new AbortController();
  const timer = window.setTimeout(() => controller.abort(), DEFAULT_TIMEOUT_MS);
  try {
    const resp = await fetch(`${API_BASE}${url}`, {
      headers: { 'Content-Type': 'application/json' },
      signal: controller.signal,
      ...init,
    });
    if (!resp.ok) {
      // Retry transient gateway / cold-start statuses on GET requests
      const isGet = !init?.method || init.method.toUpperCase() === 'GET';
      if (isGet && retries > 0 && [502, 503, 504].includes(resp.status)) {
        window.clearTimeout(timer);
        await new Promise((r) => setTimeout(r, 2500));
        return fetchJson<T>(url, init, retries - 1);
      }
      const body = await resp.text().catch(() => '');
      throw new Error(`API ${resp.status}: ${body || resp.statusText}`);
    }
    return (await resp.json()) as T;
  } catch (err) {
    const isGet = !init?.method || init.method.toUpperCase() === 'GET';
    const isNetworkOrAbort =
      err instanceof TypeError || (err instanceof DOMException && err.name === 'AbortError');
    if (isGet && retries > 0 && isNetworkOrAbort) {
      window.clearTimeout(timer);
      await new Promise((r) => setTimeout(r, 3000));
      return fetchJson<T>(url, init, retries - 1);
    }
    throw err;
  } finally {
    window.clearTimeout(timer);
  }
}

export const api = {
  health: () => fetchJson<any>('/api/health', undefined, 3),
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
    fetchJson<any>('/api/agent/query', { method: 'POST', body: JSON.stringify({ question }) }, 1),
  knowledge: () => fetchJson<any>('/api/knowledge'),
  reportUrl: (kind: 'executive-briefing' | 'negotiation-brief' | 'partner', idOrRegion?: string) => {
    if (kind === 'partner' && idOrRegion) return `${API_BASE}/api/reports/partner-review/${idOrRegion}`;
    if (kind === 'negotiation-brief') return `${API_BASE}/api/reports/negotiation-brief`;
    const qs = idOrRegion && idOrRegion !== 'All Regions' ? `?region=${encodeURIComponent(idOrRegion)}` : '';
    return `${API_BASE}/api/reports/executive-briefing${qs}`;
  },
};
