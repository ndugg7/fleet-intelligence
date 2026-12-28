"""Relational database schema for Fleet Intelligence.

All operational entities represent clearly labeled synthetic data unless
explicitly tagged as verified public info or external BLS benchmarks.
"""
from datetime import date, datetime
from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Partner(Base):
    __tablename__ = "partners"

    partner_id: Mapped[str] = mapped_column(String(20), primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    primary_region: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    secondary_regions: Mapped[str] = mapped_column(String(160), default="")
    states_covered: Mapped[str] = mapped_column(String(160), default="")
    tier: Mapped[str] = mapped_column(String(20), nullable=False)  # Strategic, Core, Growth, Probation
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="Active")
    onboarded_date: Mapped[date] = mapped_column(Date, nullable=False)
    base_hourly_rate: Mapped[float] = mapped_column(Float, nullable=False)
    after_hours_multiplier: Mapped[float] = mapped_column(Float, default=1.35)
    travel_fee_flat: Mapped[float] = mapped_column(Float, default=120.0)
    monthly_deployment_capacity: Mapped[int] = mapped_column(Integer, nullable=False)
    training_program_score: Mapped[float] = mapped_column(Float, nullable=False)  # 0-100
    response_sla_hours: Mapped[int] = mapped_column(Integer, default=24)
    account_manager: Mapped[str] = mapped_column(String(80), nullable=False)
    hq_city: Mapped[str] = mapped_column(String(60), nullable=False)
    hq_state: Mapped[str] = mapped_column(String(4), nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="")
    data_provenance: Mapped[str] = mapped_column(String(30), default="synthetic")

    technicians: Mapped[list["Technician"]] = relationship(back_populates="partner")
    deployments: Mapped[list["Deployment"]] = relationship(back_populates="partner")
    agreements: Mapped[list["CommercialAgreement"]] = relationship(back_populates="partner")
    reviews: Mapped[list["PartnerReview"]] = relationship(back_populates="partner")


class Technician(Base):
    __tablename__ = "technicians"

    technician_id: Mapped[str] = mapped_column(String(20), primary_key=True)
    partner_id: Mapped[str] = mapped_column(ForeignKey("partners.partner_id"), nullable=False, index=True)
    full_name: Mapped[str] = mapped_column(String(100), nullable=False)
    region: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    home_state: Mapped[str] = mapped_column(String(4), nullable=False)
    home_city: Mapped[str] = mapped_column(String(60), nullable=False)
    experience_years: Mapped[float] = mapped_column(Float, nullable=False)
    experience_band: Mapped[str] = mapped_column(String(20), nullable=False)  # Junior, Mid, Senior, Lead
    hourly_cost_basis: Mapped[float] = mapped_column(Float, nullable=False)
    max_weekly_hours: Mapped[int] = mapped_column(Integer, default=40)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="Active")
    hire_date: Mapped[date] = mapped_column(Date, nullable=False)
    reliability_index: Mapped[float] = mapped_column(Float, nullable=False)  # baseline latent 0-1
    doc_discipline_index: Mapped[float] = mapped_column(Float, nullable=False)
    data_provenance: Mapped[str] = mapped_column(String(30), default="synthetic")

    partner: Mapped["Partner"] = relationship(back_populates="technicians")
    certifications: Mapped[list["CertificationRecord"]] = relationship(back_populates="technician")


class CertificationRecord(Base):
    __tablename__ = "certification_records"

    cert_id: Mapped[str] = mapped_column(String(24), primary_key=True)
    technician_id: Mapped[str] = mapped_column(ForeignKey("technicians.technician_id"), nullable=False, index=True)
    certification_name: Mapped[str] = mapped_column(String(80), nullable=False)
    issued_date: Mapped[date] = mapped_column(Date, nullable=False)
    expiration_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False)  # Valid, Expiring Soon, Expired
    training_score: Mapped[float] = mapped_column(Float, nullable=False)

    technician: Mapped["Technician"] = relationship(back_populates="certifications")


class TechnicianAvailability(Base):
    __tablename__ = "technician_availability"

    availability_id: Mapped[str] = mapped_column(String(28), primary_key=True)
    technician_id: Mapped[str] = mapped_column(ForeignKey("technicians.technician_id"), nullable=False, index=True)
    week_start: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    region: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    available_hours: Mapped[float] = mapped_column(Float, nullable=False)
    booked_hours: Mapped[float] = mapped_column(Float, nullable=False)
    utilization_pct: Mapped[float] = mapped_column(Float, nullable=False)
    pto_or_hold: Mapped[bool] = mapped_column(Boolean, default=False)


class CommercialAgreement(Base):
    __tablename__ = "commercial_agreements"

    agreement_id: Mapped[str] = mapped_column(String(24), primary_key=True)
    partner_id: Mapped[str] = mapped_column(ForeignKey("partners.partner_id"), nullable=False, index=True)
    contract_title: Mapped[str] = mapped_column(String(140), nullable=False)
    effective_date: Mapped[date] = mapped_column(Date, nullable=False)
    renewal_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(24), nullable=False)  # Active, Renewal Due, Under Review
    contracted_hourly_rate: Mapped[float] = mapped_column(Float, nullable=False)
    flat_small_site_rate: Mapped[float] = mapped_column(Float, nullable=False)
    committed_monthly_deployments: Mapped[int] = mapped_column(Integer, nullable=False)
    volume_discount_pct: Mapped[float] = mapped_column(Float, default=0.0)
    rework_liability_clause: Mapped[str] = mapped_column(String(60), nullable=False)
    sla_on_time_target: Mapped[float] = mapped_column(Float, default=0.95)
    sla_doc_target: Mapped[float] = mapped_column(Float, default=1.00)
    sla_rework_cap: Mapped[float] = mapped_column(Float, default=0.05)
    penalty_per_sla_miss: Mapped[float] = mapped_column(Float, default=150.0)
    terms_summary: Mapped[str] = mapped_column(Text, default="")

    partner: Mapped["Partner"] = relationship(back_populates="agreements")


class Deployment(Base):
    __tablename__ = "deployments"
    __table_args__ = (
        Index("ix_deployments_region_date", "region", "scheduled_date"),
        Index("ix_deployments_partner_status", "partner_id", "status"),
    )

    deployment_id: Mapped[str] = mapped_column(String(24), primary_key=True)
    partner_id: Mapped[str] = mapped_column(ForeignKey("partners.partner_id"), nullable=False, index=True)
    technician_id: Mapped[str] = mapped_column(ForeignKey("technicians.technician_id"), nullable=False, index=True)
    site_code: Mapped[str] = mapped_column(String(24), nullable=False)
    customer_name: Mapped[str] = mapped_column(String(100), nullable=False)
    customer_industry: Mapped[str] = mapped_column(String(50), nullable=False)
    region: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    state: Mapped[str] = mapped_column(String(4), nullable=False)
    city: Mapped[str] = mapped_column(String(60), nullable=False)
    deployment_type: Mapped[str] = mapped_column(String(40), nullable=False)  # New Build, Retrofit, Expansion, Service Call
    complexity: Mapped[str] = mapped_column(String(20), nullable=False)  # Low, Medium, High, Enterprise
    site_size_sqft: Mapped[int] = mapped_column(Integer, nullable=False)
    required_certifications: Mapped[str] = mapped_column(String(160), default="")
    has_required_cert: Mapped[bool] = mapped_column(Boolean, default=True)
    site_prep_score: Mapped[float] = mapped_column(Float, nullable=False)  # 0-100
    weather_disruption: Mapped[bool] = mapped_column(Boolean, default=False)
    scheduled_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    scheduled_arrival: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    actual_arrival: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    arrival_delay_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    on_time_arrival: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    completion_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(String(24), nullable=False, index=True)  # Completed, Scheduled, In Progress, Cancelled
    estimated_hours: Mapped[float] = mapped_column(Float, nullable=False)
    actual_hours: Mapped[float | None] = mapped_column(Float, nullable=True)
    tech_utilization_at_booking: Mapped[float] = mapped_column(Float, nullable=False)  # 0-120%
    documentation_complete: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    documentation_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    rework_required: Mapped[bool] = mapped_column(Boolean, default=False)
    rework_reason: Mapped[str | None] = mapped_column(String(80), nullable=True)
    customer_csat: Mapped[float | None] = mapped_column(Float, nullable=True)  # 1-5
    labor_cost: Mapped[float] = mapped_column(Float, nullable=False)
    travel_cost: Mapped[float] = mapped_column(Float, nullable=False)
    materials_cost: Mapped[float] = mapped_column(Float, nullable=False)
    rework_cost: Mapped[float] = mapped_column(Float, default=0.0)
    total_cost: Mapped[float] = mapped_column(Float, nullable=False)
    data_provenance: Mapped[str] = mapped_column(String(30), default="synthetic")

    partner: Mapped["Partner"] = relationship(back_populates="deployments")


class DocumentationRecord(Base):
    __tablename__ = "documentation_records"

    doc_record_id: Mapped[str] = mapped_column(String(28), primary_key=True)
    deployment_id: Mapped[str] = mapped_column(ForeignKey("deployments.deployment_id"), nullable=False, index=True)
    partner_id: Mapped[str] = mapped_column(ForeignKey("partners.partner_id"), nullable=False, index=True)
    checklist_total_items: Mapped[int] = mapped_column(Integer, nullable=False)
    checklist_completed_items: Mapped[int] = mapped_column(Integer, nullable=False)
    rack_photos_uploaded: Mapped[bool] = mapped_column(Boolean, nullable=False)
    cable_test_results_attached: Mapped[bool] = mapped_column(Boolean, nullable=False)
    as_built_diagram_verified: Mapped[bool] = mapped_column(Boolean, nullable=False)
    completeness_pct: Mapped[float] = mapped_column(Float, nullable=False)
    missing_item_category: Mapped[str | None] = mapped_column(String(80), nullable=True)
    reviewed_date: Mapped[date] = mapped_column(Date, nullable=False)


class OperationalCost(Base):
    __tablename__ = "operational_costs"

    cost_id: Mapped[str] = mapped_column(String(28), primary_key=True)
    deployment_id: Mapped[str] = mapped_column(ForeignKey("deployments.deployment_id"), nullable=False, index=True)
    partner_id: Mapped[str] = mapped_column(ForeignKey("partners.partner_id"), nullable=False, index=True)
    region: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    month: Mapped[str] = mapped_column(String(7), nullable=False, index=True)  # YYYY-MM
    base_labor_cost: Mapped[float] = mapped_column(Float, nullable=False)
    overtime_cost: Mapped[float] = mapped_column(Float, default=0.0)
    travel_cost: Mapped[float] = mapped_column(Float, default=0.0)
    hardware_prep_cost: Mapped[float] = mapped_column(Float, default=0.0)
    rework_cost: Mapped[float] = mapped_column(Float, default=0.0)
    sla_credit_applied: Mapped[float] = mapped_column(Float, default=0.0)
    net_cost: Mapped[float] = mapped_column(Float, nullable=False)
    bls_benchmark_hourly: Mapped[float] = mapped_column(Float, nullable=False)


class FieldReport(Base):
    __tablename__ = "field_reports"

    report_id: Mapped[str] = mapped_column(String(24), primary_key=True)
    deployment_id: Mapped[str] = mapped_column(ForeignKey("deployments.deployment_id"), nullable=False, index=True)
    partner_id: Mapped[str] = mapped_column(ForeignKey("partners.partner_id"), nullable=False, index=True)
    technician_id: Mapped[str] = mapped_column(ForeignKey("technicians.technician_id"), nullable=False, index=True)
    region: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    report_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    severity: Mapped[str] = mapped_column(String(20), nullable=False)  # Low, Medium, High
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    tags: Mapped[str] = mapped_column(String(180), default="")


class CustomerFeedback(Base):
    __tablename__ = "customer_feedback"

    feedback_id: Mapped[str] = mapped_column(String(24), primary_key=True)
    deployment_id: Mapped[str] = mapped_column(ForeignKey("deployments.deployment_id"), nullable=False, index=True)
    partner_id: Mapped[str] = mapped_column(ForeignKey("partners.partner_id"), nullable=False, index=True)
    region: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    feedback_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    csat_score: Mapped[int] = mapped_column(Integer, nullable=False)  # 1-5
    sentiment: Mapped[str] = mapped_column(String(20), nullable=False)  # Positive, Neutral, Negative
    theme: Mapped[str] = mapped_column(String(60), nullable=False)
    comment: Mapped[str] = mapped_column(Text, nullable=False)


class IncidentReport(Base):
    __tablename__ = "incident_reports"

    incident_id: Mapped[str] = mapped_column(String(24), primary_key=True)
    deployment_id: Mapped[str] = mapped_column(ForeignKey("deployments.deployment_id"), nullable=False, index=True)
    partner_id: Mapped[str] = mapped_column(ForeignKey("partners.partner_id"), nullable=False, index=True)
    technician_id: Mapped[str] = mapped_column(ForeignKey("technicians.technician_id"), nullable=False, index=True)
    region: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    incident_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    incident_type: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    root_cause_category: Mapped[str] = mapped_column(String(60), nullable=False)
    severity: Mapped[str] = mapped_column(String(20), nullable=False)  # Low, Medium, High, Critical
    rework_required: Mapped[bool] = mapped_column(Boolean, default=True)
    resolution_hours: Mapped[float] = mapped_column(Float, nullable=False)
    estimated_cost: Mapped[float] = mapped_column(Float, nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    corrective_action: Mapped[str] = mapped_column(Text, nullable=False)


class PartnerReview(Base):
    __tablename__ = "partner_reviews"

    review_id: Mapped[str] = mapped_column(String(24), primary_key=True)
    partner_id: Mapped[str] = mapped_column(ForeignKey("partners.partner_id"), nullable=False, index=True)
    review_quarter: Mapped[str] = mapped_column(String(12), nullable=False)  # e.g. 2026-Q3
    review_date: Mapped[date] = mapped_column(Date, nullable=False)
    on_time_rate: Mapped[float] = mapped_column(Float, nullable=False)
    doc_completeness: Mapped[float] = mapped_column(Float, nullable=False)
    rework_rate: Mapped[float] = mapped_column(Float, nullable=False)
    composite_score: Mapped[float] = mapped_column(Float, nullable=False)
    standing: Mapped[str] = mapped_column(String(30), nullable=False)
    strengths: Mapped[str] = mapped_column(Text, nullable=False)
    improvement_areas: Mapped[str] = mapped_column(Text, nullable=False)
    action_plan: Mapped[str] = mapped_column(Text, nullable=False)

    partner: Mapped["Partner"] = relationship(back_populates="reviews")


class RegionalDemandForecast(Base):
    __tablename__ = "regional_demand_forecasts"

    forecast_id: Mapped[str] = mapped_column(String(28), primary_key=True)
    region: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    month: Mapped[str] = mapped_column(String(7), nullable=False, index=True)  # YYYY-MM
    record_type: Mapped[str] = mapped_column(String(20), nullable=False)  # actual | forecast
    deployments_count: Mapped[float] = mapped_column(Float, nullable=False)
    lower_bound: Mapped[float] = mapped_column(Float, nullable=False)
    upper_bound: Mapped[float] = mapped_column(Float, nullable=False)
    available_capacity: Mapped[float] = mapped_column(Float, nullable=False)
    capacity_gap: Mapped[float] = mapped_column(Float, nullable=False)  # capacity - demand (negative = shortage)
    utilization_pct: Mapped[float] = mapped_column(Float, nullable=False)
    methodology: Mapped[str] = mapped_column(String(80), nullable=False)


class KnowledgeDocument(Base):
    __tablename__ = "knowledge_documents"

    doc_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    source_type: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    provenance: Mapped[str] = mapped_column(String(30), nullable=False, index=True)  # public | external | synthetic
    verification_status: Mapped[str] = mapped_column(String(40), nullable=False)
    source_url: Mapped[str | None] = mapped_column(String(300), nullable=True)
    partner_id: Mapped[str | None] = mapped_column(String(20), nullable=True, index=True)
    technician_id: Mapped[str | None] = mapped_column(String(20), nullable=True, index=True)
    deployment_id: Mapped[str | None] = mapped_column(String(24), nullable=True, index=True)
    region: Mapped[str | None] = mapped_column(String(40), nullable=True, index=True)
    operational_category: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    doc_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    chunk_count: Mapped[int] = mapped_column(Integer, default=1)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class KnowledgeChunk(Base):
    __tablename__ = "knowledge_chunks"

    chunk_id: Mapped[str] = mapped_column(String(40), primary_key=True)
    doc_id: Mapped[str] = mapped_column(ForeignKey("knowledge_documents.doc_id"), nullable=False, index=True)
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    source_type: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    provenance: Mapped[str] = mapped_column(String(30), nullable=False, index=True)
    partner_id: Mapped[str | None] = mapped_column(String(20), nullable=True, index=True)
    region: Mapped[str | None] = mapped_column(String(40), nullable=True, index=True)
    operational_category: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    doc_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    token_count: Mapped[int] = mapped_column(Integer, default=0)


class SourceRegistryEntry(Base):
    __tablename__ = "source_registry"

    source_id: Mapped[str] = mapped_column(String(20), primary_key=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    url: Mapped[str] = mapped_column(String(300), nullable=False)
    provenance: Mapped[str] = mapped_column(String(40), nullable=False)
    verification_status: Mapped[str] = mapped_column(String(60), nullable=False)
    retrieval_date: Mapped[date] = mapped_column(Date, nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)


class ExternalWageBenchmark(Base):
    __tablename__ = "external_wage_benchmarks"

    benchmark_id: Mapped[str] = mapped_column(String(24), primary_key=True)
    soc_code: Mapped[str] = mapped_column(String(16), nullable=False)
    occupation_title: Mapped[str] = mapped_column(String(120), nullable=False)
    geography: Mapped[str] = mapped_column(String(60), nullable=False)
    region_mapping: Mapped[str] = mapped_column(String(40), nullable=False)
    release_period: Mapped[str] = mapped_column(String(24), nullable=False)
    metric_type: Mapped[str] = mapped_column(String(40), nullable=False)
    hourly_wage_usd: Mapped[float] = mapped_column(Float, nullable=False)
    source_url: Mapped[str] = mapped_column(String(200), nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="")
