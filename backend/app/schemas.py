from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator

from .models import (
    AdminPermission,
    ApplicantSex,
    ProfileType,
    ProjectStatus,
    ProfessionalSituation,
    SenegalRegion,
    SupportKind,
    SupportStatus,
)
from .locations import city_belongs_to_region


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    email: EmailStr
    role: str
    profile_type: str = ProfileType.entrepreneur.value
    recruiter_approved: bool = False
    admin_permissions: list[str] = Field(default_factory=list)
    must_change_password: bool = False
    is_active: bool = True
    roles: list[str] = Field(default_factory=list)
    full_name: str
    phone: str | None
    sex: ApplicantSex | None = None
    birth_year: int | None = None
    region: SenegalRegion | None = None
    city: str | None = None
    neighborhood: str | None = None
    professional_situation: ProfessionalSituation | None = None
    created_at: datetime


class AuthInput(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(default="", max_length=200)
    phone: str | None = Field(default=None, max_length=40)


class SignupInput(AuthInput):
    full_name: str = Field(min_length=1, max_length=200)
    phone: str = Field(min_length=7, max_length=40)
    confirm_password: str = Field(min_length=8, max_length=128)
    profile_type: ProfileType = ProfileType.entrepreneur
    sex: ApplicantSex | None = None
    birth_year: int | None = Field(default=None, ge=1940, le=2008)
    region: SenegalRegion | None = None
    city: str = Field(min_length=2, max_length=120)
    neighborhood: str = Field(min_length=2, max_length=120)
    professional_situation: ProfessionalSituation | None = None
    employment_domain: str | None = Field(default=None, min_length=2, max_length=150)
    desired_job_title: str | None = Field(default=None, min_length=2, max_length=150)
    skills: str | None = Field(default=None, max_length=3000)
    experience_level: str | None = Field(default=None, max_length=40)
    availability: str | None = Field(default=None, max_length=40)
    publish_profile: bool = False
    recruiter_company: str | None = Field(default=None, min_length=2, max_length=250)
    recruiter_sector: str | None = Field(default=None, min_length=2, max_length=150)

    @field_validator(
        "full_name", "phone", "city", "neighborhood", "employment_domain",
        "desired_job_title", "skills", "recruiter_company", "recruiter_sector",
        mode="before",
    )
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        if isinstance(value, str):
            return value.strip()
        return value

    @model_validator(mode="after")
    def passwords_must_match(self) -> "SignupInput":
        if self.password != self.confirm_password:
            raise ValueError("Les deux mots de passe ne correspondent pas.")
        if self.region and not city_belongs_to_region(self.region.value, self.city):
            raise ValueError("La ville sélectionnée ne correspond pas à la région.")
        if self.profile_type == ProfileType.entrepreneur and (
            self.sex is None
            or self.birth_year is None
            or self.professional_situation is None
        ):
            raise ValueError("Complétez les informations de votre profil entrepreneur.")
        if self.profile_type == ProfileType.job_seeker and (
            not self.employment_domain or not self.desired_job_title
        ):
            raise ValueError("Indiquez votre domaine et le poste recherché.")
        if self.profile_type == ProfileType.recruiter and (
            not self.recruiter_company or not self.recruiter_sector
        ):
            raise ValueError("Indiquez votre entreprise et son secteur d'activité.")
        return self


class CandidateProfileInput(BaseModel):
    employment_domain: str = Field(min_length=2, max_length=150)
    desired_job_title: str = Field(min_length=2, max_length=150)
    skills: str = Field(default="", max_length=3000)
    experience_level: str = Field(pattern="^(no_experience|beginner|junior|intermediate|experienced)$")
    availability: str = Field(pattern="^(immediate|one_month|flexible)$")
    published: bool

    @field_validator("employment_domain", "desired_job_title", "skills", mode="before")
    @classmethod
    def strip_candidate_text(cls, value: str) -> str:
        return value.strip() if isinstance(value, str) else value


class RecruiterApprovalInput(BaseModel):
    approved: bool


class ChangePasswordInput(BaseModel):
    current_password: str | None = Field(default=None, min_length=8, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)


class AdminAccountInput(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=1, max_length=200)
    phone: str | None = Field(default=None, max_length=40)
    admin_permissions: list[AdminPermission] = Field(min_length=1)


class AdminAccountUpdate(BaseModel):
    admin_permissions: list[AdminPermission] = Field(min_length=1)
    is_active: bool = True


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class ProfileUpdate(BaseModel):
    full_name: str = Field(min_length=1, max_length=200)
    phone: str | None = Field(default=None, max_length=40)
    sex: ApplicantSex | None = None
    birth_year: int | None = Field(default=None, ge=1940, le=2008)
    region: SenegalRegion | None = None
    city: str | None = Field(default=None, min_length=2, max_length=120)
    neighborhood: str | None = Field(default=None, min_length=2, max_length=120)
    professional_situation: ProfessionalSituation | None = None

    @field_validator("city", "neighborhood", mode="before")
    @classmethod
    def strip_location_text(cls, value: str | None) -> str | None:
        if isinstance(value, str):
            return value.strip() or None
        return value


class CompanyUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=250)
    ninea: str | None = Field(default=None, max_length=100)
    rccm: str | None = Field(default=None, max_length=100)
    sector: str | None = Field(default=None, max_length=150)
    address: str | None = Field(default=None, max_length=500)
    staff_count: int | None = Field(default=None, ge=0)


class ProjectInput(BaseModel):
    title: str = Field(min_length=1, max_length=250)
    sector: str | None = Field(default=None, max_length=150)
    summary: str = Field(default="", max_length=20000)
    objectives: str | None = Field(default=None, max_length=20000)
    amount_requested: Decimal = Field(ge=0, max_digits=15, decimal_places=2)
    equity_amount: Decimal = Field(default=Decimal(0), ge=0, max_digits=15, decimal_places=2)
    funding_need: str = Field(default="equipment", pattern="^(equipment|working_capital|both|other)$")
    company_id: UUID | None = None


class ProjectReviewInput(BaseModel):
    status: ProjectStatus
    score: int | None = Field(default=None, ge=0, le=100)
    internal_review: str | None = Field(default=None, max_length=20000)
    message: str | None = Field(default=None, max_length=10000)


class SupportInput(BaseModel):
    support_type: SupportKind
    sector: str | None = Field(default=None, max_length=150)
    related_project_id: UUID | None = None
    details: dict[str, str | list[str] | bool | None] = Field(default_factory=dict)
    project_description: str = Field(min_length=1, max_length=20000)
    needs: str = Field(min_length=1, max_length=20000)
    available_documents: str | None = Field(default=None, max_length=20000)


class SupportReviewInput(BaseModel):
    status: SupportStatus
    support_type: SupportKind
    internal_notes: str | None = Field(default=None, max_length=20000)
    message: str | None = Field(default=None, max_length=10000)


class MessageInput(BaseModel):
    project_id: UUID | None = None
    support_request_id: UUID | None = None
    subject: str | None = Field(default=None, max_length=250)
    body: str = Field(min_length=1, max_length=10000)
