# Source Registry

**Independent Proof-of-Concept Notice:** Fleet Intelligence is an independent project by Nandlal Duggirala. It combines verified public information with clearly labeled synthetic operational records. It is not an official Meter product and does not contain proprietary Meter data.

**Retrieval Date for Web Research:** 2026-12-28 (via public search summaries; no authentication bypass or restricted scraping performed).

| Source ID | Title | URL | Provenance | Verification Status | Summary of Public Facts Used |
|---|---|---|---|---|---|
| `PUB-001` | Meter — Homepage / Full-Stack Enterprise Networking | https://www.meter.com | Public company site | Verified public info (search summary) | Vertically integrated Network-as-a-Service (NaaS) covering custom hardware (firewalls, switches, access points), ISP procurement, software management, and deployment operations. |
| `PUB-002` | Meter Fleet — Global Installation Ecosystem | https://www.meter.com/fleet | Public company site | Verified public info (search summary) | Network of vetted, owner-operated low-voltage installation partners and technicians trained on Meter hardware, tools, and standardized deployment workflows. Covers initial rollouts plus service calls/maintenance, typically scheduling local techs 24–48 hours in advance. |
| `PUB-003` | Meter Network — Hardware & Software Stack | https://www.meter.com/network | Public company site | Verified public info (search summary) | Enterprise networking stack including F-Series firewalls (F1/F2/F3), S-Series multi-gigabit switches (S1/S2/S3, PoE++), A-Series Wi-Fi 7 access points, Meter Cellular, and Meter Command (natural-language network management UI). |
| `PUB-004` | Meter Partners Ecosystem | https://www.meter.com/partners | Public company site | Verified public info (search summary) | Collaboration network connecting integration partners, technology providers, and local installation contractors supporting multi-site enterprise deployments. |
| `PUB-005` | Meter Job Posting — Fleet Partnerships | https://jobs.ashbyhq.com/meter/9bb3ea7b-f633-418e-a570-4ab4d9055b90 | Public hiring posting | Verified public info (search summary) | Defines core Fleet Partnerships goals: >=95% on-time arrival, 100% documentation completeness, <5% rework rate, proactive capacity forecasting vs. demand, commercial rate/agreement negotiation, partner performance reviews, improvement plans, and technician incentives. |
| `PUB-006` | Meter Series C Announcement ($170M) | https://www.meter.com (Series C press announcement, June 2025) | Public company announcement | Verified public info (search summary) | Announced June 2025: $170M Series C led by General Catalyst at $1B valuation with Baillie Gifford, J.P. Morgan, Microsoft, Sequoia Capital, Tishman Speyer, and others to scale vertically integrated enterprise networking infrastructure. |
| `EXT-001` | BLS OEWS — SOC 49-2022 National Estimates (May 2023) | https://www.bls.gov/oes/ | U.S. Bureau of Labor Statistics | Verified external dataset | Telecommunications Equipment Installers and Repairers, Except Line Installers (SOC 49-2022): May 2023 national median hourly wage $29.46 ($61,270 annual), mean hourly $30.77 ($64,010 annual), employment 159,670; 25th pct $23.01, 75th pct $37.61, 90th pct $44.10. |
| `EXT-002` | BLS OEWS — SOC 49-2022 State Hourly Mean Wages (May 2022) | https://www.bls.gov/oes/ | U.S. Bureau of Labor Statistics | Verified external dataset | State mean hourly benchmarks used as illustrative regional labor-cost anchors: Massachusetts $38.41, California $34.23, New York $31.50, Illinois $29.58, Texas $25.25. Note: May 2022 state release used because it was directly returned; current labor rates in synthetic data also include contractor overhead, travel, and markup. |
| `SYN-001` | Fleet Intelligence Synthetic Operational Database | Local generated (`backend/scripts/seed_data.py`, seed `20250901`) | Synthetic operational data | Synthetic (fictional) | 100% fictional partners, technicians, deployments, agreements, field reports, customer feedback, incidents, certifications, availability, forecasts, documentation records, partner reviews, and operational costs. |

## Data Provenance Labels Used in Application
- **Verified Public**: Facts sourced from public Meter webpages, job postings, or announcements (`PUB-*`).
- **External Benchmark**: Public government statistical data such as BLS OEWS wage tables (`EXT-*`).
- **Synthetic Data**: Deterministically generated fictional operational records (`SYN-*`).
- **Model Interpretation**: Statistical associations, forecasts, or recommendations computed by analytical engines or LLM synthesis.
- **Scenario Assumption**: User-modified what-if parameters in the Scenario Simulator.

## Known External Data Limitations
- Live BLS API calls are not executed at runtime (sandbox has no outbound network access); verified historical BLS OEWS reference figures are embedded with explicit release dates (May 2022 state mean, May 2023 national).
- NOAA/Weather API and U.S. Census API integrations are intentionally omitted from runtime dependency so the platform remains reliable offline; regional weather-disruption flags are modeled synthetically inside the seeded dataset.
- Direct scraping of live `meter.com` HTML was not performed; only publicly indexed search summaries were retrieved to respect access restrictions.
