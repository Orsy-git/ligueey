from datetime import datetime, timezone
from enum import StrEnum
from uuid import UUID, uuid4

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    JSON,
    Numeric,
    String,
    Text,
    Uuid,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Role(StrEnum):
    applicant = "applicant"
    admin = "admin"
    super_admin = "super_admin"


class ProfileType(StrEnum):
    entrepreneur = "entrepreneur"
    job_seeker = "job_seeker"
    recruiter = "recruiter"


class ApplicantSex(StrEnum):
    female = "Femme"
    male = "Homme"
    prefer_not_to_say = "Préfère ne pas répondre"


class SenegalRegion(StrEnum):
    dakar = "Dakar"
    diourbel = "Diourbel"
    fatick = "Fatick"
    kaffrine = "Kaffrine"
    kaolack = "Kaolack"
    kedougou = "Kédougou"
    kolda = "Kolda"
    louga = "Louga"
    matam = "Matam"
    saint_louis = "Saint-Louis"
    sedhiou = "Sédhiou"
    tambacounda = "Tambacounda"
    thies = "Thiès"
    ziguinchor = "Ziguinchor"


class ProfessionalSituation(StrEnum):
    entrepreneur = "Entrepreneur / indépendant"
    employee = "Salarié"
    student = "Étudiant"
    unemployed = "Sans emploi"
    other = "Autre"


class AdminPermission(StrEnum):
    finance = "finance"
    support = "support"
    users = "users"


class ProjectStatus(StrEnum):
    draft = "draft"
    submitted = "submitted"
    review = "review"
    needs_info = "needs_info"
    approved = "approved"
    transmitted = "transmitted"
    rejected = "rejected"


class SupportStatus(StrEnum):
    received = "received"
    qualification = "qualification"
    in_progress = "in_progress"
    ready = "ready"
    transferred = "transferred"
    closed = "closed"
    rejected = "rejected"


class SupportKind(StrEnum):
    creation = "creation"
    strategy = "strategy"
    both = "both"
    job_search = "job_search"


class User(Base):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[Role] = mapped_column(Enum(Role, name="user_role"), default=Role.applicant)
    profile_type: Mapped[str] = mapped_column(String(30), default=ProfileType.entrepreneur.value)
    recruiter_approved: Mapped[bool] = mapped_column(default=False)
    admin_permissions: Mapped[list[str]] = mapped_column(JSON, default=list)
    must_change_password: Mapped[bool] = mapped_column(default=False)
    full_name: Mapped[str] = mapped_column(String(200), default="")
    phone: Mapped[str | None] = mapped_column(String(40))
    sex: Mapped[str | None] = mapped_column(String(40))
    birth_year: Mapped[int | None] = mapped_column(Integer)
    address: Mapped[str | None] = mapped_column(String(500))
    region: Mapped[str | None] = mapped_column(String(60))
    city: Mapped[str | None] = mapped_column(String(120))
    neighborhood: Mapped[str | None] = mapped_column(String(120))
    professional_situation: Mapped[str | None] = mapped_column(String(60))
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    company: Mapped["Company | None"] = relationship(back_populates="owner", cascade="all, delete-orphan", uselist=False)
    candidate_profile: Mapped["CandidateProfile | None"] = relationship(back_populates="owner", cascade="all, delete-orphan", uselist=False)
    recruiter_profile: Mapped["RecruiterProfile | None"] = relationship(back_populates="owner", cascade="all, delete-orphan", uselist=False)


class CandidateProfile(Base):
    __tablename__ = "candidate_profiles"

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    employment_domain: Mapped[str] = mapped_column(String(150))
    desired_job_title: Mapped[str] = mapped_column(String(150))
    skills: Mapped[str] = mapped_column(Text, default="")
    experience_level: Mapped[str] = mapped_column(String(40), default="no_experience")
    availability: Mapped[str] = mapped_column(String(40), default="immediate")
    published: Mapped[bool] = mapped_column(default=False)
    cv_path: Mapped[str | None] = mapped_column(String(1000))
    cv_name: Mapped[str | None] = mapped_column(String(255))
    cv_mime_type: Mapped[str | None] = mapped_column(String(100))
    cv_size_bytes: Mapped[int | None] = mapped_column(BigInteger)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=lambda: datetime.now(timezone.utc))
    owner: Mapped[User] = relationship(back_populates="candidate_profile")


class RecruiterProfile(Base):
    __tablename__ = "recruiter_profiles"

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    company_name: Mapped[str] = mapped_column(String(250))
    sector: Mapped[str] = mapped_column(String(150))
    website: Mapped[str | None] = mapped_column(String(500))
    owner: Mapped[User] = relationship(back_populates="recruiter_profile")


class Company(Base):
    __tablename__ = "companies"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    owner_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True)
    name: Mapped[str | None] = mapped_column(String(250))
    ninea: Mapped[str | None] = mapped_column(String(100))
    rccm: Mapped[str | None] = mapped_column(String(100))
    sector: Mapped[str | None] = mapped_column(String(150))
    address: Mapped[str | None] = mapped_column(String(500))
    staff_count: Mapped[int | None] = mapped_column(Integer)
    owner: Mapped[User] = relationship(back_populates="company")


class Project(Base):
    __tablename__ = "projects"
    __table_args__ = (
        CheckConstraint("amount_requested >= 0", name="ck_project_amount_nonnegative"),
        CheckConstraint("equity_amount >= 0", name="ck_project_equity_nonnegative"),
        CheckConstraint("score IS NULL OR score BETWEEN 0 AND 100", name="ck_project_score_range"),
    )

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    owner_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    company_id: Mapped[UUID | None] = mapped_column(ForeignKey("companies.id", ondelete="SET NULL"))
    source_support_id: Mapped[UUID | None] = mapped_column(ForeignKey("support_requests.id", ondelete="SET NULL"), unique=True)
    title: Mapped[str] = mapped_column(String(250))
    sector: Mapped[str | None] = mapped_column(String(150))
    summary: Mapped[str] = mapped_column(Text, default="")
    objectives: Mapped[str | None] = mapped_column(Text)
    amount_requested: Mapped[float] = mapped_column(Numeric(15, 2), default=0)
    equity_amount: Mapped[float] = mapped_column(Numeric(15, 2), default=0)
    funding_need: Mapped[str] = mapped_column(String(40), default="equipment")
    status: Mapped[ProjectStatus] = mapped_column(Enum(ProjectStatus, name="project_status"), default=ProjectStatus.draft, index=True)
    score: Mapped[int | None] = mapped_column(Integer)
    internal_review: Mapped[str | None] = mapped_column(Text)
    assigned_to: Mapped[UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=lambda: datetime.now(timezone.utc))
    owner: Mapped[User] = relationship(foreign_keys=[owner_id])
    company: Mapped[Company | None] = relationship()
    documents: Mapped[list["ProjectDocument"]] = relationship(cascade="all, delete-orphan")


class SupportRequest(Base):
    __tablename__ = "support_requests"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    owner_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    related_project_id: Mapped[UUID | None] = mapped_column(Uuid(as_uuid=True), index=True)
    support_type: Mapped[SupportKind] = mapped_column(Enum(SupportKind, name="support_kind"))
    status: Mapped[SupportStatus] = mapped_column(Enum(SupportStatus, name="support_status"), default=SupportStatus.received, index=True)
    sector: Mapped[str | None] = mapped_column(String(150))
    project_description: Mapped[str] = mapped_column(Text)
    needs: Mapped[str] = mapped_column(Text)
    available_documents: Mapped[str | None] = mapped_column(Text)
    details: Mapped[dict] = mapped_column(JSON, default=dict)
    internal_notes: Mapped[str | None] = mapped_column(Text)
    assigned_to: Mapped[UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=lambda: datetime.now(timezone.utc))
    owner: Mapped[User] = relationship(foreign_keys=[owner_id])
    documents: Mapped[list["SupportDocument"]] = relationship(cascade="all, delete-orphan")


class ProjectDocument(Base):
    __tablename__ = "project_documents"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"), index=True)
    owner_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(255))
    category: Mapped[str | None] = mapped_column(String(50))
    storage_path: Mapped[str] = mapped_column(String(1000), unique=True)
    mime_type: Mapped[str] = mapped_column(String(100))
    size_bytes: Mapped[int] = mapped_column(BigInteger)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class SupportDocument(Base):
    __tablename__ = "support_documents"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    support_request_id: Mapped[UUID] = mapped_column(ForeignKey("support_requests.id", ondelete="CASCADE"), index=True)
    owner_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(255))
    storage_path: Mapped[str] = mapped_column(String(1000), unique=True)
    mime_type: Mapped[str] = mapped_column(String(100))
    size_bytes: Mapped[int] = mapped_column(BigInteger)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Message(Base):
    __tablename__ = "messages"
    __table_args__ = (CheckConstraint("(project_id IS NULL) <> (support_request_id IS NULL)", name="ck_message_has_parent"),)

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    project_id: Mapped[UUID | None] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"), index=True)
    support_request_id: Mapped[UUID | None] = mapped_column(ForeignKey("support_requests.id", ondelete="CASCADE"), index=True)
    sender_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    recipient_id: Mapped[UUID | None] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    subject: Mapped[str | None] = mapped_column(String(250))
    body: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    sender: Mapped[User] = relationship(foreign_keys=[sender_id])


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    actor_id: Mapped[UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    entity_type: Mapped[str] = mapped_column(String(40))
    entity_id: Mapped[UUID]
    action: Mapped[str] = mapped_column(String(80))
    old_values: Mapped[str | None] = mapped_column(Text)
    new_values: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
