# Data Dictionary

All operational tables represent **synthetic fictional data (`SYN-001`)** unless noted otherwise.

## Schema Diagram
```mermaid
erDiagram
    PARTNERS ||--o{ TECHNICIANS : employs
    PARTNERS ||--o{ COMMERCIAL_AGREEMENTS : signs
    PARTNERS ||--o{ PARTNER_REVIEWS : receives
    PARTNERS ||--o{ DEPLOYMENTS : executes
    TECHNICIANS ||--o{ CERTIFICATION_RECORDS : holds
    TECHNICIANS ||--o{ TECHNICIAN_AVAILABILITY : schedules
    TECHNICIANS ||--o{ DEPLOYMENTS : assigned_to
    DEPLOYMENTS ||--o{ DOCUMENTATION_RECORDS : audited_by
    DEPLOYMENTS ||--o{ OPERATIONAL_COSTS : billed_in
    DEPLOYMENTS ||--o{ FIELD_REPORTS : documented_by
    DEPLOYMENTS ||--o{ CUSTOMER_FEEDBACK : rated_by
    DEPLOYMENTS ||--o{ INCIDENT_REPORTS : logs
    KNOWLEDGE_DOCUMENTS ||--o{ KNOWLEDGE_CHUNKS : chunked_into
```

| Table | Rows (Seed `20250901`) | Key Columns & Purpose | Provenance |
|---|---:|---|---|
| `partners` | 40 | `partner_id`, `name`, `primary_region`, `tier`, `base_hourly_rate`, `monthly_deployment_capacity`, `training_program_score` | Synthetic |
| `technicians` | 600 | `technician_id`, `partner_id`, `full_name`, `region`, `experience_years`, `experience_band`, `hourly_cost_basis` (no protected demographics) | Synthetic |
| `certification_records` | 2,538 | `cert_id`, `technician_id`, `certification_name`, `issued_date`, `expiration_date`, `status` | Synthetic |
| `technician_availability` | 4,800 | Next 8 weeks × 600 techs: `available_hours`, `booked_hours`, `utilization_pct`, `pto_or_hold` | Synthetic |
| `commercial_agreements` | 40 | `agreement_id`, `partner_id`, `renewal_date`, `status`, `contracted_hourly_rate`, `flat_small_site_rate`, `rework_liability_clause` | Synthetic |
| `deployments` | 10,500 | 10,000 `Completed` (Jul 2025–Dec 2026) + 500 `Scheduled` (Jan–Apr 2027). Tracks `site_prep_score`, `on_time_arrival`, `documentation_complete`, `rework_required`, `customer_csat`, `labor_cost`, `rework_cost`, `total_cost` | Synthetic |
| `documentation_records` | 10,000 | Closeout checklist completeness (`rack_photos_uploaded`, `cable_test_results_attached`, `as_built_diagram_verified`) | Synthetic |
| `operational_costs` | 10,000 | Cost ledger: `base_labor_cost`, `overtime_cost`, `travel_cost`, `rework_cost`, `sla_credit_applied`, `bls_benchmark_hourly` | Synthetic + BLS anchor |
| `field_reports` | 2,000 | Unstructured technician field notes linked to deployments (`FR-1999` contains a benign prompt-injection test fixture) | Synthetic |
| `customer_feedback` | 1,000 | `csat_score` (1–5), `sentiment`, `theme`, `comment` | Synthetic |
| `incident_reports` | 800 | `incident_type`, `root_cause_category`, `severity`, `resolution_hours`, `estimated_cost`, `corrective_action` | Synthetic |
| `partner_reviews` | 40 | Q4 2026 scorecard reviews computed from actual partner deployment history | Synthetic |
| `regional_demand_forecasts` | 120 | 5 regions × (18 actual + 6 forecast months) with bounds, capacity, gap, and utilization | Synthetic + Model |
| `knowledge_documents` | 728 | Public Meter summaries, BLS reference, illustrative SOPs, meeting notes, and sampled operational docs | Mixed (`public`/`external`/`synthetic`) |
| `knowledge_chunks` | 728 | Sentence-aware chunks with metadata (`region`, `partner_id`, `source_type`, `provenance`, `doc_date`) | Mixed |
| `source_registry` | 9 | Verified provenance registry (`PUB-001..006`, `EXT-001..002`, `SYN-001`) | Public + External + Synthetic |
| `external_wage_benchmarks` | 7 | Official BLS OEWS SOC 49-2022 national (May 2023) and state mean (May 2022) hourly wages | External Benchmark |
