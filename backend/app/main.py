import asyncio
import io
import json
import logging
import re
import secrets
import smtplib
import zipfile
from contextlib import asynccontextmanager
from datetime import date, datetime, timedelta, timezone
from email.message import EmailMessage
from pathlib import Path
from uuid import UUID, uuid4

from fastapi import Depends, FastAPI, File, Form, HTTPException, Query, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas
from sqlalchemy import case, extract, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from .database import ensure_database_schema, get_db
from .locations import location_options_by_city, region_for_city
from .models import (
    AuditLog,
    AdminPermission,
    CandidateProfile,
    Company,
    Message,
    Project,
    ProjectDocument,
    ProjectStatus,
    ProfileType,
    Role,
    RecruiterProfile,
    SupportDocument,
    SupportKind,
    SupportRequest,
    SupportStatus,
    User,
)
from .schemas import (
    AuthInput,
    AdminAccountInput,
    AdminAccountUpdate,
    ChangePasswordInput,
    CandidateProfileInput,
    CompanyUpdate,
    MessageInput,
    ProjectInput,
    ProjectReviewInput,
    ProfileUpdate,
    RecruiterApprovalInput,
    SignupInput,
    SupportInput,
    SupportReviewInput,
    TokenOut,
    UserOut,
)
from .security import (
    create_access_token,
    get_authenticated_user,
    get_current_user,
    hash_password,
    has_permission,
    require_permission,
    require_super_admin,
    verify_password,
)
from .settings import settings

@asynccontextmanager
async def lifespan(_: FastAPI):
    if settings.jwt_secret_key == "development-only-change-this-secret" or len(settings.jwt_secret_key) < 32:
        raise RuntimeError("JWT_SECRET_KEY doit contenir au moins 32 caractères aléatoires.")
    await ensure_database_schema()
    yield


app = FastAPI(title="LIGUËËY API", version="1.0.0", lifespan=lifespan)
PROJECT_ROOT = Path(__file__).resolve().parents[2]
app.mount("/img", StaticFiles(directory=PROJECT_ROOT / "img"), name="public-images")
logger = logging.getLogger(__name__)
PROJECT_DOCUMENT_CATEGORIES = {
    "identity", "business_plan", "rccm", "ninea", "company_statutes",
    "financial_statements", "quotes", "other",
}
REQUIRED_PROJECT_DOCUMENT_CATEGORIES = (
    "identity", "business_plan", "rccm", "ninea", "company_statutes",
    "financial_statements",
)
PROJECT_DOCUMENT_CATEGORY_LABELS = {
    "identity": "Pièce d'identité (CNI)",
    "business_plan": "Business plan",
    "rccm": "RCCM",
    "ninea": "NINEA",
    "company_statutes": "Statuts de l'entreprise",
    "financial_statements": "Documents financiers",
}
EMPLOYMENT_SECTORS = {
    "Administration / gestion", "Agriculture / agroalimentaire", "Artisanat",
    "Bâtiment et travaux publics", "Commerce / vente", "Éducation / formation",
    "Finance / assurance", "Hôtellerie / restauration", "Industrie",
    "Numérique / télécommunications", "Santé / social", "Transport / logistique",
    "Autre",
}
JOB_SEARCH_SUPPORT_NEEDS = {
    "Créer ou améliorer mon CV", "Rédiger une lettre de motivation",
    "Trouver des offres d'emploi", "Préparer un entretien",
    "Identifier une formation", "Définir mon projet professionnel",
    "Autre",
}
BUSINESS_STAGES = {"idea", "preparation", "existing"}
CREATION_SUPPORT_NEEDS = {
    "Formalités de création", "Choix du statut juridique", "Étude de marché",
    "Business plan", "Recherche de financement",
}
STRATEGY_SUPPORT_NEEDS = {
    "Business plan", "Recherche de financement", "Commercial et marketing",
    "Gestion administrative et comptable", "Numérique", "Ressources humaines",
}
EXPERIENCE_LEVELS = {"beginner", "junior", "intermediate", "experienced", "no_experience"}
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

STATUS_LABELS = {
    "draft": "Brouillon", "submitted": "Soumis", "review": "En instruction",
    "needs_info": "Complément requis", "approved": "Validé", "transmitted": "Transmis",
    "rejected": "Refusé", "received": "Reçue", "qualification": "En qualification",
    "in_progress": "En accompagnement", "ready": "Dossier prêt", "transferred": "Convertie",
    "closed": "Clôturée",
}


@app.get("/", include_in_schema=False)
async def serve_frontend() -> FileResponse:
    return FileResponse(PROJECT_ROOT / "index.html")


@app.get("/styles.css", include_in_schema=False)
async def serve_styles() -> FileResponse:
    return FileResponse(PROJECT_ROOT / "styles.css", media_type="text/css")


@app.get("/t.jfif", include_in_schema=False)
async def serve_auth_background() -> FileResponse:
    return FileResponse(PROJECT_ROOT / "t.jfif", media_type="image/jpeg")


@app.get("/config.js", include_in_schema=False)
async def serve_frontend_config() -> FileResponse:
    return FileResponse(PROJECT_ROOT / "config.js", media_type="text/javascript")


@app.get("/src/app.js", include_in_schema=False)
async def serve_app_script() -> FileResponse:
    return FileResponse(PROJECT_ROOT / "src" / "app.js", media_type="text/javascript")


@app.get("/src/api.js", include_in_schema=False)
async def serve_api_script() -> FileResponse:
    return FileResponse(PROJECT_ROOT / "src" / "api.js", media_type="text/javascript")
SUPPORT_LABELS = {
    "creation": "Création d'entreprise",
    "strategy": "Accompagnement stratégique",
    "both": "Création + stratégie",
}
ALLOWED_MIME_TYPES = {"application/pdf", "image/jpeg", "image/png", "image/webp"}
ALLOWED_PROJECT_TRANSITIONS = {
    ProjectStatus.draft: {ProjectStatus.submitted},
    ProjectStatus.submitted: {ProjectStatus.review, ProjectStatus.needs_info, ProjectStatus.approved, ProjectStatus.rejected},
    ProjectStatus.review: {ProjectStatus.needs_info, ProjectStatus.approved, ProjectStatus.rejected},
    ProjectStatus.needs_info: {ProjectStatus.review, ProjectStatus.submitted, ProjectStatus.approved, ProjectStatus.rejected},
    ProjectStatus.approved: {ProjectStatus.transmitted},
    ProjectStatus.transmitted: set(),
    ProjectStatus.rejected: set(),
}
ALLOWED_SUPPORT_TRANSITIONS = {
    SupportStatus.received: {SupportStatus.qualification, SupportStatus.rejected},
    SupportStatus.qualification: {SupportStatus.in_progress, SupportStatus.rejected},
    SupportStatus.in_progress: {SupportStatus.ready, SupportStatus.closed, SupportStatus.rejected},
    SupportStatus.ready: {SupportStatus.transferred, SupportStatus.in_progress, SupportStatus.closed},
    SupportStatus.transferred: {SupportStatus.closed},
    SupportStatus.closed: set(),
    SupportStatus.rejected: set(),
}


def user_payload(user: User) -> dict:
    payload = UserOut.model_validate(user).model_dump(mode="json")
    if user.role == Role.super_admin:
        payload["roles"] = ["super_admin"]
    elif user.role == Role.admin:
        payload["roles"] = list(user.admin_permissions or [])
    else:
        payload["roles"] = [user.profile_type or ProfileType.entrepreneur.value]
    return payload


def is_admin_role(user: User) -> bool:
    return user.role in (Role.admin, Role.super_admin)


def require_entrepreneur_access(user: User) -> None:
    if user.role == Role.applicant and user.profile_type != ProfileType.entrepreneur.value:
        raise HTTPException(status_code=403, detail="Cette fonctionnalité est réservée aux profils entrepreneurs.")


def company_payload(company: Company | None) -> dict | None:
    if company is None:
        return None
    return {
        "id": str(company.id), "name": company.name, "ninea": company.ninea,
        "rccm": company.rccm, "sector": company.sector, "address": company.address,
        "staff_count": company.staff_count,
    }


def document_payload(document: ProjectDocument | SupportDocument) -> dict:
    return {
        "id": str(document.id), "name": document.name,
        "category": getattr(document, "category", None),
        "storage_path": str(document.id),
        "mime_type": document.mime_type, "size_bytes": document.size_bytes,
        "created_at": document.created_at.isoformat() if document.created_at else None,
    }


def available_project_statuses(status: ProjectStatus) -> list[str]:
    allowed = ALLOWED_PROJECT_TRANSITIONS[status]
    return [candidate.value for candidate in ProjectStatus if candidate == status or candidate in allowed]


def available_support_statuses(status: SupportStatus) -> list[str]:
    allowed = ALLOWED_SUPPORT_TRANSITIONS[status]
    return [candidate.value for candidate in SupportStatus if candidate == status or candidate in allowed]


def project_payload(project: Project, *, details: bool = False, admin: bool = False) -> dict:
    payload = {
        "id": str(project.id), "owner_id": str(project.owner_id),
        "company_id": str(project.company_id) if project.company_id else None,
        "title": project.title, "sector": project.sector, "summary": project.summary,
        "objectives": project.objectives, "amount_requested": float(project.amount_requested),
        "equity_amount": float(project.equity_amount), "funding_need": project.funding_need,
        "status": project.status.value, "created_at": project.created_at.isoformat(),
        "updated_at": project.updated_at.isoformat(),
        "companies": {"name": project.company.name} if project.company else None,
        "profiles": {"full_name": project.owner.full_name} if project.owner else None,
    }
    if details:
        payload["project_documents"] = [document_payload(document) for document in project.documents]
    if admin:
        payload["score"] = project.score
        payload["internal_review"] = project.internal_review
        payload["available_statuses"] = available_project_statuses(project.status)
    return payload


def missing_project_document_categories(documents) -> list[str]:
    uploaded_categories = {document.category for document in documents}
    return [
        category for category in REQUIRED_PROJECT_DOCUMENT_CATEGORIES
        if category not in uploaded_categories
    ]


def support_payload(item: SupportRequest, *, details: bool = False, admin: bool = False) -> dict:
    payload = {
        "id": str(item.id), "owner_id": str(item.owner_id),
        "related_project_id": str(item.related_project_id) if item.related_project_id else None,
        "support_type": item.support_type.value, "status": item.status.value,
        "sector": item.sector, "project_description": item.project_description,
        "needs": item.needs, "available_documents": item.available_documents,
        "details": item.details or {},
        "created_at": item.created_at.isoformat(), "updated_at": item.updated_at.isoformat(),
        "profiles": {"full_name": item.owner.full_name, "phone": item.owner.phone} if item.owner else None,
    }
    if details:
        payload["support_documents"] = [document_payload(document) for document in item.documents]
    if admin:
        payload["internal_notes"] = item.internal_notes
        payload["available_statuses"] = available_support_statuses(item.status)
    return payload


async def load_project(db: AsyncSession, project_id: UUID, user: User, *, details: bool = False) -> Project:
    require_entrepreneur_access(user)
    if user.role == Role.admin and not has_permission(user, AdminPermission.finance):
        raise HTTPException(status_code=403, detail="Votre rôle ne permet pas d'accéder aux dossiers de financement.")
    statement = select(Project).where(Project.id == project_id).options(
        selectinload(Project.company), selectinload(Project.owner)
    )
    if details:
        statement = statement.options(selectinload(Project.documents))
    if not is_admin_role(user):
        statement = statement.where(Project.owner_id == user.id)
    project = await db.scalar(statement)
    if project is None:
        raise HTTPException(status_code=404, detail="Dossier introuvable.")
    return project


async def load_support(db: AsyncSession, support_id: UUID, user: User, *, details: bool = False) -> SupportRequest:
    require_entrepreneur_access(user)
    if user.role == Role.admin and not has_permission(user, AdminPermission.support):
        raise HTTPException(status_code=403, detail="Votre rôle ne permet pas d'accéder aux accompagnements.")
    statement = select(SupportRequest).where(SupportRequest.id == support_id).options(selectinload(SupportRequest.owner))
    if details:
        statement = statement.options(selectinload(SupportRequest.documents))
    if not is_admin_role(user):
        statement = statement.where(SupportRequest.owner_id == user.id)
    item = await db.scalar(statement)
    if item is None:
        raise HTTPException(status_code=404, detail="Demande d'accompagnement introuvable.")
    return item


async def add_message(
    db: AsyncSession, sender: User, *, project_id: UUID | None = None,
    support_request_id: UUID | None = None, recipient_id: UUID | None = None,
    subject: str | None = None, body: str,
) -> Message:
    message = Message(
        sender_id=sender.id, recipient_id=recipient_id, project_id=project_id,
        support_request_id=support_request_id, subject=subject, body=body,
    )
    db.add(message)
    return message


async def send_status_email(recipient: str, subject: str, message: str) -> str:
    if not all((settings.smtp_host, settings.smtp_from)):
        return "not_configured"
    email = EmailMessage()
    email["Subject"] = subject
    email["From"] = settings.smtp_from
    email["To"] = recipient
    email.set_content(message)

    def send() -> None:
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=10) as server:
            if settings.smtp_use_tls:
                server.starttls()
            if settings.smtp_username:
                server.login(settings.smtp_username, settings.smtp_password)
            server.send_message(email)

    try:
        await asyncio.to_thread(send)
        return "sent"
    except (OSError, smtplib.SMTPException):
        logger.exception("Status email could not be delivered to %s", recipient)
        return "failed"


@app.get("/api/health")
async def health(db: AsyncSession = Depends(get_db)) -> dict:
    await db.execute(select(1))
    return {"status": "ok", "database": "sqlite"}


@app.post("/api/auth/signup", response_model=TokenOut, status_code=status.HTTP_201_CREATED)
async def signup(payload: SignupInput, db: AsyncSession = Depends(get_db)) -> dict:
    email = str(payload.email).lower()
    if await db.scalar(select(User.id).where(User.email == email)):
        raise HTTPException(status_code=409, detail="Cette adresse e-mail possède déjà un compte.")
    user = User(
        email=email,
        password_hash=hash_password(payload.password),
        profile_type=payload.profile_type.value,
        full_name=payload.full_name,
        phone=payload.phone,
        sex=payload.sex.value if payload.sex else None,
        birth_year=payload.birth_year,
        region=payload.region.value if payload.region else region_for_city(payload.city),
        city=payload.city,
        neighborhood=payload.neighborhood,
        professional_situation=(
            payload.professional_situation.value if payload.professional_situation else None
        ),
    )
    db.add(user)
    if payload.profile_type == ProfileType.job_seeker:
        db.add(CandidateProfile(
            owner=user,
            employment_domain=payload.employment_domain or "",
            desired_job_title=payload.desired_job_title or "",
            skills=payload.skills or "",
            experience_level=payload.experience_level or "no_experience",
            availability=payload.availability or "immediate",
            published=payload.publish_profile,
        ))
    elif payload.profile_type == ProfileType.recruiter:
        db.add(RecruiterProfile(
            owner=user,
            company_name=payload.recruiter_company or "",
            sector=payload.recruiter_sector or "",
        ))
    await db.commit()
    await db.refresh(user)
    return {"access_token": create_access_token(user.id), "user": user_payload(user)}


@app.post("/api/auth/login", response_model=TokenOut)
async def login(payload: AuthInput, db: AsyncSession = Depends(get_db)) -> dict:
    user = await db.scalar(select(User).where(User.email == str(payload.email).lower()))
    if user is None or not verify_password(payload.password, user.password_hash) or not user.is_active:
        raise HTTPException(status_code=401, detail="Adresse e-mail ou mot de passe incorrect.")
    return {"access_token": create_access_token(user.id), "user": user_payload(user)}


@app.get("/api/auth/me")
async def auth_me(user: User = Depends(get_authenticated_user), db: AsyncSession = Depends(get_db)) -> dict:
    await db.refresh(user, attribute_names=["company"])
    payload = user_payload(user)
    payload["company"] = company_payload(user.company)
    return payload


@app.post("/api/auth/change-password")
async def change_password(
    payload: ChangePasswordInput,
    user: User = Depends(get_authenticated_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    if not user.must_change_password:
        if payload.current_password is None or not verify_password(payload.current_password, user.password_hash):
            raise HTTPException(status_code=400, detail="Mot de passe actuel incorrect.")
    user.password_hash = hash_password(payload.new_password)
    user.must_change_password = False
    await db.commit()
    return {"changed": True}


@app.get("/api/profile")
async def get_profile(user: User = Depends(get_current_user)) -> dict:
    return user_payload(user)


@app.patch("/api/profile")
async def update_profile(payload: ProfileUpdate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> dict:
    user.full_name = payload.full_name.strip()
    user.phone = payload.phone.strip() if payload.phone else None
    if "city" in payload.model_fields_set:
        user.city = payload.city
        user.region = (
            payload.region.value if payload.region else None
        ) if "region" in payload.model_fields_set else region_for_city(payload.city)
    elif "region" in payload.model_fields_set:
        user.region = payload.region.value if payload.region else None
    if "neighborhood" in payload.model_fields_set:
        user.neighborhood = payload.neighborhood
    if user.neighborhood and not user.city:
        raise HTTPException(status_code=422, detail="Sélectionnez une ville avant de renseigner le quartier.")
    for field in ("sex", "birth_year", "professional_situation"):
        if field in payload.model_fields_set:
            value = getattr(payload, field)
            setattr(user, field, getattr(value, "value", value))
    await db.commit()
    await db.refresh(user)
    return user_payload(user)


def candidate_profile_payload(profile: CandidateProfile) -> dict:
    return {
        "employment_domain": profile.employment_domain,
        "desired_job_title": profile.desired_job_title,
        "skills": profile.skills,
        "experience_level": profile.experience_level,
        "availability": profile.availability,
        "published": profile.published,
        "has_cv": bool(profile.cv_path),
        "cv_name": profile.cv_name,
    }


def require_profile_type(user: User, profile_type: ProfileType) -> None:
    if user.role != Role.applicant or user.profile_type != profile_type.value:
        raise HTTPException(status_code=403, detail="Cette fonctionnalité n'est pas disponible pour votre profil.")


def approved_recruiter(user: User) -> None:
    require_profile_type(user, ProfileType.recruiter)
    if not user.recruiter_approved:
        raise HTTPException(status_code=403, detail="Votre compte recruteur attend la validation d'un administrateur.")


@app.get("/api/employment/profile")
async def get_candidate_profile(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    require_profile_type(user, ProfileType.job_seeker)
    profile = await db.get(CandidateProfile, user.id)
    if profile is None:
        raise HTTPException(status_code=404, detail="Profil candidat introuvable.")
    return candidate_profile_payload(profile)


@app.patch("/api/employment/profile")
async def update_candidate_profile(
    payload: CandidateProfileInput,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    require_profile_type(user, ProfileType.job_seeker)
    profile = await db.get(CandidateProfile, user.id)
    if profile is None:
        raise HTTPException(status_code=404, detail="Profil candidat introuvable.")
    for field in ("employment_domain", "desired_job_title", "skills", "experience_level", "availability"):
        setattr(profile, field, getattr(payload, field))
    profile.published = payload.published
    await db.commit()
    await db.refresh(profile)
    return candidate_profile_payload(profile)


@app.post("/api/employment/profile/cv", status_code=status.HTTP_201_CREATED)
async def upload_candidate_cv(
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    require_profile_type(user, ProfileType.job_seeker)
    profile = await db.get(CandidateProfile, user.id)
    if profile is None:
        raise HTTPException(status_code=404, detail="Profil candidat introuvable.")
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=415, detail="Le CV doit être un fichier PDF.")
    payload = await file.read(settings.max_upload_bytes + 1)
    if not payload or len(payload) > settings.max_upload_bytes:
        raise HTTPException(status_code=413, detail="Le fichier est vide ou dépasse la limite de 10 Mo.")
    if not payload.startswith(b"%PDF-"):
        raise HTTPException(status_code=415, detail="Le contenu du fichier ne correspond pas à un PDF.")
    original_name = Path(file.filename or "cv.pdf").name
    folder = Path(settings.upload_dir).resolve() / str(user.id) / "candidate-profile"
    folder.mkdir(parents=True, exist_ok=True)
    destination = folder / f"{uuid4()}-{original_name.replace('..', '_')}"
    destination.write_bytes(payload)
    previous_path = Path(profile.cv_path).resolve() if profile.cv_path else None
    profile.cv_path = str(destination)
    profile.cv_name = original_name
    profile.cv_mime_type = file.content_type
    profile.cv_size_bytes = len(payload)
    await db.commit()
    if previous_path and previous_path.is_relative_to(Path(settings.upload_dir).resolve()) and previous_path.is_file():
        previous_path.unlink()
    return candidate_profile_payload(profile)


@app.get("/api/employment/candidates")
async def search_candidates(
    domain: str | None = Query(default=None, max_length=150),
    city: str | None = Query(default=None, max_length=120),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[dict]:
    approved_recruiter(user)
    query = (
        select(CandidateProfile, User)
        .join(User, CandidateProfile.user_id == User.id)
        .where(
            CandidateProfile.published.is_(True),
            User.role == Role.applicant,
            User.profile_type == ProfileType.job_seeker.value,
            User.is_active.is_(True),
        )
    )
    if domain and domain.strip():
        query = query.where(CandidateProfile.employment_domain.ilike(f"%{domain.strip()}%"))
    if city and city.strip():
        query = query.where(User.city.ilike(f"%{city.strip()}%"))
    rows = (await db.execute(query.order_by(CandidateProfile.updated_at.desc()))).all()
    return [{
        "user_id": str(account.id),
        "full_name": account.full_name,
        "city": account.city,
        "employment_domain": profile.employment_domain,
        "desired_job_title": profile.desired_job_title,
        "skills": profile.skills,
        "experience_level": profile.experience_level,
        "availability": profile.availability,
        "has_cv": bool(profile.cv_path),
    } for profile, account in rows]


@app.get("/api/employment/candidates/{candidate_id}/cv")
async def download_candidate_cv(
    candidate_id: UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Response:
    if user.role == Role.applicant:
        if user.profile_type == ProfileType.job_seeker.value and user.id == candidate_id:
            profile = await db.get(CandidateProfile, candidate_id)
        else:
            approved_recruiter(user)
            profile = await db.get(CandidateProfile, candidate_id)
            if profile is None or not profile.published:
                raise HTTPException(status_code=404, detail="CV introuvable.")
    elif is_admin_role(user) and has_permission(user, AdminPermission.users):
        profile = await db.get(CandidateProfile, candidate_id)
    else:
        raise HTTPException(status_code=403, detail="Accès interdit.")
    if profile is None or not profile.cv_path:
        raise HTTPException(status_code=404, detail="CV introuvable.")
    path = Path(profile.cv_path).resolve()
    upload_root = Path(settings.upload_dir).resolve()
    if not path.is_relative_to(upload_root) or not path.is_file():
        raise HTTPException(status_code=404, detail="Fichier introuvable sur le serveur.")
    filename = re.sub(r"[^A-Za-z0-9._-]", "_", Path(profile.cv_name or "cv.pdf").name) or "cv.pdf"
    return Response(path.read_bytes(), media_type="application/pdf", headers={
        "Content-Disposition": f'attachment; filename="{filename}"',
        "Cache-Control": "private, no-store",
    })


@app.get("/api/companies/me")
async def get_company(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> dict | None:
    require_entrepreneur_access(user)
    company = await db.scalar(select(Company).where(Company.owner_id == user.id))
    return company_payload(company)


@app.put("/api/companies/me")
async def save_company(payload: CompanyUpdate, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> dict:
    require_entrepreneur_access(user)
    company = await db.scalar(select(Company).where(Company.owner_id == user.id))
    if company is None:
        company = Company(owner_id=user.id)
        db.add(company)
    for key, value in payload.model_dump().items():
        setattr(company, key, value.strip() if isinstance(value, str) and value.strip() else None)
    await db.commit()
    await db.refresh(company)
    return company_payload(company) or {}


@app.get("/api/projects")
async def list_projects(
    user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db),
    q: str | None = Query(default=None, max_length=150), project_status: ProjectStatus | None = Query(default=None, alias="status"),
) -> list[dict]:
    require_entrepreneur_access(user)
    if user.role == Role.admin and not has_permission(user, AdminPermission.finance):
        raise HTTPException(status_code=403, detail="Votre rôle ne permet pas de consulter les dossiers de financement.")
    statement = select(Project).options(selectinload(Project.company), selectinload(Project.owner)).order_by(Project.updated_at.desc())
    if not is_admin_role(user):
        statement = statement.where(Project.owner_id == user.id)
    if project_status:
        statement = statement.where(Project.status == project_status)
    if q:
        statement = statement.where(or_(Project.title.ilike(f"%{q}%"), Project.sector.ilike(f"%{q}%")))
    projects = (await db.scalars(statement)).all()
    return [project_payload(project, admin=is_admin_role(user)) for project in projects]


@app.post("/api/projects", status_code=status.HTTP_201_CREATED)
async def create_project(payload: ProjectInput, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> dict:
    require_entrepreneur_access(user)
    company_id = payload.company_id
    if company_id:
        company = await db.scalar(select(Company).where(Company.id == company_id, Company.owner_id == user.id))
        if company is None:
            raise HTTPException(status_code=403, detail="Cette entreprise ne vous appartient pas.")
    project = Project(owner_id=user.id, **payload.model_dump())
    db.add(project)
    await db.commit()
    project = await load_project(db, project.id, user, details=True)
    return project_payload(project, details=True)


@app.get("/api/projects/{project_id}")
async def get_project(project_id: UUID, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> dict:
    project = await load_project(db, project_id, user, details=True)
    payload = project_payload(project, details=True, admin=is_admin_role(user))
    if not is_admin_role(user) or user.role == Role.super_admin or has_permission(user, AdminPermission.support):
        linked_supports = (await db.scalars(
            select(SupportRequest).where(SupportRequest.related_project_id == project.id)
            .order_by(SupportRequest.created_at.desc())
        )).all()
        payload["linked_support_requests"] = [
            {
                "id": str(item.id),
                "support_type": item.support_type.value,
                "status": item.status.value,
            }
            for item in linked_supports
        ]
    return payload


@app.put("/api/projects/{project_id}")
async def update_project(project_id: UUID, payload: ProjectInput, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> dict:
    project = await load_project(db, project_id, user)
    if not is_admin_role(user) and project.status not in (ProjectStatus.draft, ProjectStatus.needs_info):
        raise HTTPException(status_code=409, detail="Ce dossier ne peut plus être modifié.")
    fields = payload.model_dump()
    if fields["company_id"]:
        company = await db.scalar(select(Company.id).where(Company.id == fields["company_id"], Company.owner_id == user.id))
        if company is None and not is_admin_role(user):
            raise HTTPException(status_code=403, detail="Cette entreprise ne vous appartient pas.")
    for key, value in fields.items():
        setattr(project, key, value)
    await db.commit()
    project = await load_project(db, project_id, user, details=True)
    return project_payload(project, details=True, admin=is_admin_role(user))


@app.post("/api/projects/{project_id}/submit")
async def submit_project(project_id: UUID, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> dict:
    project = await load_project(db, project_id, user, details=True)
    if project.status not in (ProjectStatus.draft, ProjectStatus.needs_info):
        raise HTTPException(status_code=409, detail="Ce dossier ne peut pas être soumis dans son état actuel.")
    missing_categories = missing_project_document_categories(project.documents)
    if missing_categories:
        missing_labels = ", ".join(PROJECT_DOCUMENT_CATEGORY_LABELS[category] for category in missing_categories)
        raise HTTPException(
            status_code=409,
            detail=f"Le dépôt est incomplet. Pièces requises manquantes : {missing_labels}.",
        )
    old_status = project.status.value
    project.status = ProjectStatus.submitted
    db.add(AuditLog(actor_id=user.id, entity_type="project", entity_id=project.id, action="status_changed", old_values=json.dumps({"status": old_status}), new_values=json.dumps({"status": "submitted"})))
    await db.commit()
    return {"status": "submitted"}


async def persist_upload(
    upload: UploadFile, owner_id: UUID, resource_id: UUID, db: AsyncSession, *,
    support: bool, category: str | None = None,
) -> dict:
    if upload.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(status_code=415, detail="Type de fichier non autorisé (PDF, JPEG, PNG ou WEBP uniquement).")
    original_name = Path(upload.filename or "document").name
    payload = await upload.read(settings.max_upload_bytes + 1)
    if not payload or len(payload) > settings.max_upload_bytes:
        raise HTTPException(status_code=413, detail="Le fichier est vide ou dépasse la limite de 10 Mo.")
    if upload.content_type == "application/pdf" and not payload.startswith(b"%PDF-"):
        raise HTTPException(status_code=415, detail="Le contenu du fichier ne correspond pas à un PDF.")
    if upload.content_type == "image/png" and not payload.startswith(b"\x89PNG\r\n\x1a\n"):
        raise HTTPException(status_code=415, detail="Le contenu du fichier ne correspond pas à une image PNG.")
    if upload.content_type == "image/jpeg" and not payload.startswith(b"\xff\xd8\xff"):
        raise HTTPException(status_code=415, detail="Le contenu du fichier ne correspond pas à une image JPEG.")
    if upload.content_type == "image/webp" and not (payload.startswith(b"RIFF") and payload[8:12] == b"WEBP"):
        raise HTTPException(status_code=415, detail="Le contenu du fichier ne correspond pas à une image WEBP.")
    folder = Path(settings.upload_dir).resolve() / str(owner_id) / str(resource_id)
    folder.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid4()}-{Path(original_name).name.replace('..', '_')}"
    destination = folder / filename
    destination.write_bytes(payload)
    record = SupportDocument if support else ProjectDocument
    key = "support_request_id" if support else "project_id"
    document_values = {
        key: resource_id, "owner_id": owner_id, "name": original_name,
        "storage_path": str(destination), "mime_type": upload.content_type,
        "size_bytes": len(payload),
    }
    if not support:
        document_values["category"] = category
    document = record(**document_values)
    db.add(document)
    await db.commit()
    await db.refresh(document)
    return document_payload(document)


@app.post("/api/projects/{project_id}/documents", status_code=status.HTTP_201_CREATED)
async def upload_project_document(
    project_id: UUID, file: UploadFile = File(...), category: str | None = Form(default=None),
    user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db),
) -> dict:
    project = await load_project(db, project_id, user)
    if not is_admin_role(user) and project.status not in (ProjectStatus.draft, ProjectStatus.needs_info):
        raise HTTPException(status_code=409, detail="Les pièces ne peuvent plus être modifiées pour ce dossier.")
    if category is not None and category not in PROJECT_DOCUMENT_CATEGORIES:
        raise HTTPException(status_code=422, detail="Catégorie de pièce justificative invalide.")
    return await persist_upload(file, project.owner_id, project_id, db, support=False, category=category)


@app.post("/api/support-requests/{support_id}/documents", status_code=status.HTTP_201_CREATED)
async def upload_support_document(
    support_id: UUID, file: UploadFile = File(...),
    user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db),
) -> dict:
    item = await load_support(db, support_id, user)
    return await persist_upload(file, item.owner_id, support_id, db, support=True)


@app.get("/api/documents/{document_id}")
async def download_document(document_id: UUID, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> Response:
    project_doc = await db.get(ProjectDocument, document_id)
    support_doc = await db.get(SupportDocument, document_id) if project_doc is None else None
    document = project_doc or support_doc
    if document is None:
        raise HTTPException(status_code=404, detail="Document introuvable.")
    if is_admin_role(user):
        parent_permission = AdminPermission.finance if project_doc else AdminPermission.support
        if not has_permission(user, parent_permission):
            raise HTTPException(status_code=403, detail="Votre rôle ne permet pas d'accéder à cette pièce jointe.")
    elif document.owner_id != user.id:
        raise HTTPException(status_code=403, detail="Accès interdit.")
    path = Path(document.storage_path).resolve()
    upload_root = Path(settings.upload_dir).resolve()
    if not path.is_relative_to(upload_root) or not path.is_file():
        raise HTTPException(status_code=404, detail="Fichier introuvable sur le serveur.")
    filename = re.sub(r"[^A-Za-z0-9._-]", "_", Path(document.name).name) or "document"
    return Response(path.read_bytes(), media_type=document.mime_type, headers={"Content-Disposition": f'attachment; filename="{filename}"'})


@app.patch("/api/projects/{project_id}/review")
async def review_project(
    project_id: UUID, payload: ProjectReviewInput,
    user: User = Depends(require_permission(AdminPermission.finance)),
    db: AsyncSession = Depends(get_db),
) -> dict:
    project = await db.scalar(select(Project).where(Project.id == project_id).options(selectinload(Project.owner)))
    if project is None:
        raise HTTPException(status_code=404, detail="Dossier introuvable.")
    if payload.status != project.status and payload.status not in ALLOWED_PROJECT_TRANSITIONS[project.status]:
        allowed = ", ".join(STATUS_LABELS[status] for status in available_project_statuses(project.status)[1:])
        raise HTTPException(
            status_code=409,
            detail=f"Le passage de « {STATUS_LABELS[project.status.value]} » à « {STATUS_LABELS[payload.status.value]} » n'est pas autorisé. Statuts possibles : {allowed or 'aucun (statut final)'}.",
        )
    old_status = project.status.value
    project.status = payload.status
    project.score = payload.score
    project.internal_review = payload.internal_review
    if payload.message:
        await add_message(db, user, project_id=project.id, recipient_id=project.owner_id, subject="Mise à jour de votre dossier", body=payload.message)
    changed = payload.status.value != old_status
    if changed:
        db.add(AuditLog(actor_id=user.id, entity_type="project", entity_id=project.id, action="status_changed", old_values=json.dumps({"status": old_status}), new_values=json.dumps({"status": payload.status.value})))
    await db.commit()
    notification_status = "not_configured"
    if changed and project.owner.email:
        notification_status = await send_status_email(project.owner.email, f"LIGUËËY - Mise à jour : {STATUS_LABELS[payload.status.value]}", f"Le statut de votre projet « {project.title} » est maintenant : {STATUS_LABELS[payload.status.value]}.")
    return {"status": payload.status.value, "notification_status": notification_status}


@app.get("/api/support-requests")
async def list_support_requests(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> list[dict]:
    require_entrepreneur_access(user)
    if user.role == Role.admin and not has_permission(user, AdminPermission.support):
        raise HTTPException(status_code=403, detail="Votre rôle ne permet pas de consulter les accompagnements.")
    statement = select(SupportRequest).options(selectinload(SupportRequest.owner)).order_by(SupportRequest.updated_at.desc())
    if not is_admin_role(user):
        statement = statement.where(SupportRequest.owner_id == user.id)
    items = (await db.scalars(statement)).all()
    return [support_payload(item, admin=is_admin_role(user)) for item in items]


@app.post("/api/support-requests", status_code=status.HTTP_201_CREATED)
async def create_support_request(payload: SupportInput, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> dict:
    require_entrepreneur_access(user)
    if payload.support_type == SupportKind.job_search:
        sectors = payload.details.get("employment_sectors", [])
        support_needs = payload.details.get("job_support_needs", [])
        if not isinstance(sectors, list) or not sectors or any(
            not isinstance(sector, str) or sector not in EMPLOYMENT_SECTORS
            for sector in sectors
        ):
            raise HTTPException(status_code=422, detail="Sélectionnez au moins un secteur d'emploi valide.")
        if not isinstance(support_needs, list) or not support_needs or any(
            not isinstance(need, str) or need not in JOB_SEARCH_SUPPORT_NEEDS
            for need in support_needs
        ):
            raise HTTPException(status_code=422, detail="Sélectionnez au moins un besoin d'accompagnement à l'emploi.")
        if not isinstance(payload.details.get("job_title"), str) or not payload.details["job_title"].strip():
            raise HTTPException(status_code=422, detail="Indiquez le métier ou le poste recherché.")
        if not isinstance(payload.details.get("has_cv"), bool):
            raise HTTPException(status_code=422, detail="Indiquez si vous avez déjà un CV.")
        if "Autre" in sectors and not str(payload.details.get("employment_sector_other") or "").strip():
            raise HTTPException(status_code=422, detail="Précisez l'autre secteur d'emploi.")
        if "Autre" in support_needs and not str(payload.details.get("job_support_other") or "").strip():
            raise HTTPException(status_code=422, detail="Précisez votre autre besoin pour l'emploi.")
        experience_level = payload.details.get("experience_level")
        if not isinstance(experience_level, str) or experience_level not in EXPERIENCE_LEVELS:
            raise HTTPException(status_code=422, detail="Sélectionnez votre niveau d'expérience.")
        payload.sector = ", ".join(
            sector if sector != "Autre" else str(payload.details["employment_sector_other"]).strip()
            for sector in sectors
        )[:150]
    if payload.support_type in (SupportKind.creation, SupportKind.both):
        business_stage = payload.details.get("business_stage")
        if not isinstance(business_stage, str) or business_stage not in BUSINESS_STAGES:
            raise HTTPException(status_code=422, detail="Indiquez l'avancement de votre projet de création.")
        if not isinstance(payload.details.get("company_formalized"), bool):
            raise HTTPException(status_code=422, detail="Indiquez si votre entreprise est déjà formalisée.")
        needs = payload.details.get("creation_support_needs", [])
        if not isinstance(needs, list) or not needs or any(
            not isinstance(need, str) or need not in CREATION_SUPPORT_NEEDS for need in needs
        ):
            raise HTTPException(status_code=422, detail="Sélectionnez au moins un besoin lié à la création.")
    if payload.support_type in (SupportKind.strategy, SupportKind.both):
        needs = payload.details.get("strategy_needs", [])
        if not isinstance(needs, list) or not needs or any(
            not isinstance(need, str) or need not in STRATEGY_SUPPORT_NEEDS for need in needs
        ):
            raise HTTPException(status_code=422, detail="Sélectionnez au moins un besoin stratégique.")
    if payload.related_project_id:
        project = await load_project(db, payload.related_project_id, user)
        if project.owner_id != user.id:
            raise HTTPException(status_code=403, detail="Ce dossier de financement ne vous appartient pas.")
    item = SupportRequest(owner_id=user.id, **payload.model_dump())
    db.add(item)
    await db.commit()
    item = await load_support(db, item.id, user, details=True)
    return support_payload(item, details=True)


@app.get("/api/support-requests/{support_id}")
async def get_support_request(support_id: UUID, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> dict:
    item = await load_support(db, support_id, user, details=True)
    payload = support_payload(item, details=True, admin=is_admin_role(user))
    if item.related_project_id and (
        not is_admin_role(user) or user.role == Role.super_admin or has_permission(user, AdminPermission.finance)
    ):
        project = await db.get(Project, item.related_project_id)
        if project:
            payload["related_project"] = {
                "id": str(project.id),
                "title": project.title,
                "status": project.status.value,
            }
    return payload


@app.patch("/api/support-requests/{support_id}/review")
async def review_support_request(
    support_id: UUID, payload: SupportReviewInput,
    user: User = Depends(require_permission(AdminPermission.support)),
    db: AsyncSession = Depends(get_db),
) -> dict:
    item = await db.scalar(select(SupportRequest).where(SupportRequest.id == support_id).options(selectinload(SupportRequest.owner)))
    if item is None:
        raise HTTPException(status_code=404, detail="Demande d'accompagnement introuvable.")
    if payload.status != item.status and payload.status not in ALLOWED_SUPPORT_TRANSITIONS[item.status]:
        allowed = ", ".join(STATUS_LABELS[status] for status in available_support_statuses(item.status)[1:])
        raise HTTPException(
            status_code=409,
            detail=f"Le passage de « {STATUS_LABELS[item.status.value]} » à « {STATUS_LABELS[payload.status.value]} » n'est pas autorisé. Statuts possibles : {allowed or 'aucun (statut final)'}.",
        )
    previous = item.status.value
    item.status = payload.status
    item.support_type = payload.support_type
    item.internal_notes = payload.internal_notes
    if payload.message:
        await add_message(db, user, support_request_id=item.id, recipient_id=item.owner_id, subject="Votre accompagnement LIGUËËY", body=payload.message)
    if payload.status == SupportStatus.ready and item.support_type != SupportKind.job_search:
        linked_project_id = await db.scalar(select(Project.id).where(Project.source_support_id == item.id))
        if linked_project_id is None:
            project = Project(
                owner_id=item.owner_id, title=f"Projet accompagné - {item.sector or 'nouveau dossier'}",
                sector=item.sector, summary=item.project_description, objectives=item.needs,
                source_support_id=item.id, status=ProjectStatus.draft,
            )
            db.add(project)
            await db.flush()
            linked_project_id = project.id
        item.related_project_id = linked_project_id
        item.status = SupportStatus.transferred
    changed = previous != item.status.value
    if changed:
        db.add(AuditLog(actor_id=user.id, entity_type="support", entity_id=item.id, action="status_changed", old_values=json.dumps({"status": previous}), new_values=json.dumps({"status": item.status.value})))
    await db.commit()
    notification_status = "not_configured"
    if changed and item.owner.email:
        notification_status = await send_status_email(item.owner.email, f"LIGUËËY - Mise à jour : {STATUS_LABELS[item.status.value]}", f"Le statut de votre demande d'accompagnement est maintenant : {STATUS_LABELS[item.status.value]}.")
    return {"status": item.status.value, "notification_status": notification_status}


@app.get("/api/messages")
async def list_messages(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> list[dict]:
    require_entrepreneur_access(user)
    statement = select(Message).options(selectinload(Message.sender)).order_by(Message.created_at.desc())
    if is_admin_role(user) and not has_permission(user, AdminPermission.finance) and not has_permission(user, AdminPermission.support):
        raise HTTPException(status_code=403, detail="Votre rôle ne permet pas d'accéder aux messages.")
    if is_admin_role(user) and not has_permission(user, AdminPermission.finance):
        statement = statement.where(Message.support_request_id.is_not(None))
    elif is_admin_role(user) and not has_permission(user, AdminPermission.support):
        statement = statement.where(Message.project_id.is_not(None))
    elif not is_admin_role(user):
        statement = statement.where(or_(
            Message.sender_id == user.id, Message.recipient_id == user.id,
            Message.project_id.in_(select(Project.id).where(Project.owner_id == user.id)),
            Message.support_request_id.in_(select(SupportRequest.id).where(SupportRequest.owner_id == user.id)),
        ))
    messages = (await db.scalars(statement)).all()
    return [{
        "id": str(item.id), "project_id": str(item.project_id) if item.project_id else None,
        "support_request_id": str(item.support_request_id) if item.support_request_id else None,
        "sender_id": str(item.sender_id), "sender_name": item.sender.full_name if item.sender else "",
        "subject": item.subject, "body": item.body, "created_at": item.created_at.isoformat(),
    } for item in messages]


@app.post("/api/messages", status_code=status.HTTP_201_CREATED)
async def create_message(payload: MessageInput, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> dict:
    require_entrepreneur_access(user)
    if bool(payload.project_id) == bool(payload.support_request_id):
        raise HTTPException(status_code=422, detail="Un message doit être lié à un dossier ou à un accompagnement.")
    recipient_id = None
    if payload.project_id:
        if is_admin_role(user) and not has_permission(user, AdminPermission.finance):
            raise HTTPException(status_code=403, detail="Votre rôle ne permet pas d'écrire sur les dossiers de financement.")
        project = await load_project(db, payload.project_id, user)
        recipient_id = project.owner_id if is_admin_role(user) else None
    else:
        if is_admin_role(user) and not has_permission(user, AdminPermission.support):
            raise HTTPException(status_code=403, detail="Votre rôle ne permet pas d'écrire sur les accompagnements.")
        item = await load_support(db, payload.support_request_id, user)
        recipient_id = item.owner_id if is_admin_role(user) else None
    if user.role == Role.applicant and recipient_id is None:
        recipient_id = None
    message = await add_message(db, user, project_id=payload.project_id, support_request_id=payload.support_request_id, recipient_id=recipient_id, subject=payload.subject, body=payload.body)
    await db.commit()
    await db.refresh(message)
    return {"id": str(message.id), "body": message.body, "subject": message.subject, "created_at": message.created_at.isoformat()}


@app.get("/api/admin/users")
async def list_users(_: User = Depends(require_permission(AdminPermission.users)), db: AsyncSession = Depends(get_db)) -> list[dict]:
    users = (await db.scalars(
        select(User).where(User.role == Role.applicant)
        .options(selectinload(User.company)).order_by(User.created_at.desc())
    )).all()
    return [{
        "id": str(user.id), "email": user.email, "full_name": user.full_name, "phone": user.phone,
        "is_active": user.is_active, "profile_type": user.profile_type,
        "created_at": user.created_at.isoformat(),
        "companies": [company_payload(user.company)] if user.company else [],
    } for user in users]


@app.get("/api/admin/recruiters")
async def list_recruiters(
    _: User = Depends(require_permission(AdminPermission.users)),
    db: AsyncSession = Depends(get_db),
) -> list[dict]:
    rows = (await db.execute(
        select(User, RecruiterProfile)
        .join(RecruiterProfile, RecruiterProfile.user_id == User.id)
        .where(User.role == Role.applicant, User.profile_type == ProfileType.recruiter.value)
        .order_by(User.created_at.desc())
    )).all()
    return [{
        "id": str(account.id),
        "email": account.email,
        "full_name": account.full_name,
        "phone": account.phone,
        "company_name": profile.company_name,
        "sector": profile.sector,
        "approved": account.recruiter_approved,
        "is_active": account.is_active,
        "created_at": account.created_at.isoformat(),
    } for account, profile in rows]


@app.patch("/api/admin/recruiters/{recruiter_id}/approval")
async def review_recruiter(
    recruiter_id: UUID,
    payload: RecruiterApprovalInput,
    admin: User = Depends(require_permission(AdminPermission.users)),
    db: AsyncSession = Depends(get_db),
) -> dict:
    account = await db.scalar(
        select(User).where(
            User.id == recruiter_id,
            User.role == Role.applicant,
            User.profile_type == ProfileType.recruiter.value,
        )
    )
    if account is None:
        raise HTTPException(status_code=404, detail="Compte recruteur introuvable.")
    if await db.get(RecruiterProfile, recruiter_id) is None:
        raise HTTPException(status_code=404, detail="Profil recruteur introuvable.")
    account.recruiter_approved = payload.approved
    db.add(AuditLog(
        actor_id=admin.id,
        entity_type="recruiter",
        entity_id=account.id,
        action="approved" if payload.approved else "approval_revoked",
    ))
    await db.commit()
    return {"id": str(account.id), "approved": account.recruiter_approved}


@app.get("/api/locations")
async def location_options() -> dict[str, dict[str, tuple[str, ...]]]:
    return {"cities": location_options_by_city()}


@app.get("/api/admin/analytics")
async def user_analytics(
    _: User = Depends(require_super_admin),
    db: AsyncSession = Depends(get_db),
) -> dict:
    applicant_filter = User.role == Role.applicant

    async def grouped_counts(*columns):
        result = await db.execute(
            select(*columns, func.count())
            .where(applicant_filter)
            .group_by(*columns)
        )
        return result.all()

    total = int(await db.scalar(select(func.count(User.id)).where(applicant_filter)) or 0)
    active = int(await db.scalar(
        select(func.count(User.id)).where(applicant_filter, User.is_active.is_(True))
    ) or 0)
    location_profiles = int(await db.scalar(
        select(func.count(User.id)).where(
            applicant_filter,
            User.city.is_not(None),
            User.neighborhood.is_not(None),
        )
    ) or 0)

    def categories(rows, label_for):
        return sorted(
            ({"label": label_for(row), "count": int(row[-1])} for row in rows),
            key=lambda item: (-item["count"], item["label"].casefold()),
        )

    sexes = categories(
        await grouped_counts(User.sex),
        lambda row: row[0] or "Non renseigné",
    )
    professional_situations = categories(
        await grouped_counts(User.professional_situation),
        lambda row: row[0] or "Non renseignée",
    )
    regions = categories(
        await grouped_counts(User.region),
        lambda row: row[0] or "Non renseignée",
    )
    cities = categories(
        await grouped_counts(User.region, User.city),
        lambda row: f"{row[0] or 'Région non renseignée'} — {row[1] or 'Ville non renseignée'}",
    )
    neighborhoods = categories(
        await grouped_counts(User.region, User.city, User.neighborhood),
        lambda row: f"{row[1] or 'Ville non renseignée'} — {row[2] or 'Quartier non renseigné'}",
    )

    age_counts: dict[str, int] = {}
    for row in await grouped_counts(User.birth_year):
        birth_year, count = row[0], int(row[-1])
        if birth_year is None:
            label = "Non renseigné"
        else:
            estimated_age = date.today().year - int(birth_year)
            label = (
                "Moins de 18 ans" if estimated_age < 18 else
                "18–24 ans" if estimated_age <= 24 else
                "25–34 ans" if estimated_age <= 34 else
                "35–44 ans" if estimated_age <= 44 else
                "45–54 ans" if estimated_age <= 54 else
                "55 ans et plus"
            )
        age_counts[label] = age_counts.get(label, 0) + count
    age_groups = [
        {"label": label, "count": age_counts[label]}
        for label in (
            "Moins de 18 ans", "18–24 ans", "25–34 ans", "35–44 ans",
            "45–54 ans", "55 ans et plus", "Non renseigné",
        )
        if age_counts.get(label)
    ]

    current_month = date.today().replace(day=1)
    first_month_number = current_month.year * 12 + current_month.month - 1 - 11
    first_month = date(first_month_number // 12, first_month_number % 12 + 1, 1)
    next_month_number = current_month.year * 12 + current_month.month
    next_month = date(next_month_number // 12, next_month_number % 12 + 1, 1)
    month_expression = (extract("year", User.created_at), extract("month", User.created_at))
    registration_rows = await db.execute(
        select(*month_expression, func.count())
        .where(
            applicant_filter,
            User.created_at >= datetime.combine(first_month, datetime.min.time(), tzinfo=timezone.utc),
            User.created_at < datetime.combine(next_month, datetime.min.time(), tzinfo=timezone.utc),
        )
        .group_by(*month_expression)
    )
    registrations = {
        f"{int(row[0]):04d}-{int(row[1]):02d}": int(row[2])
        for row in registration_rows.all()
    }
    registrations_by_month = []
    for offset in range(12):
        month_number = first_month.year * 12 + first_month.month - 1 + offset
        month = date(month_number // 12, month_number % 12 + 1, 1)
        month_key = month.strftime("%Y-%m")
        registrations_by_month.append({"month": month_key, "count": registrations.get(month_key, 0)})

    return {
        "total_clients": total,
        "active_clients": active,
        "location_profiles": location_profiles,
        "sexes": sexes,
        "age_groups": age_groups,
        "regions": regions,
        "cities": cities,
        "neighborhoods": neighborhoods,
        "professional_situations": professional_situations,
        "registrations_by_month": registrations_by_month,
    }


@app.get("/api/admin/analytics/export")
async def export_user_analytics(
    admin: User = Depends(require_super_admin),
    db: AsyncSession = Depends(get_db),
) -> Response:
    analytics = await user_analytics(admin, db)
    admin_counts = (
        await db.execute(
            select(
                func.count(User.id),
                func.count(case((User.is_active.is_(True), 1))),
            ).where(User.role == Role.admin)
        )
    ).one()
    project_counts = (
        await db.execute(
            select(
                func.count(Project.id),
                func.coalesce(func.sum(Project.amount_requested), 0),
                func.count(
                    case((
                        Project.status.in_(
                            (ProjectStatus.submitted, ProjectStatus.review, ProjectStatus.needs_info)
                        ),
                        1,
                    ))
                ),
            )
        )
    ).one()
    support_counts = (
        await db.execute(
            select(
                func.count(SupportRequest.id),
                func.count(
                    case((
                        SupportRequest.status.in_(
                            (
                                SupportStatus.received,
                                SupportStatus.qualification,
                                SupportStatus.in_progress,
                                SupportStatus.ready,
                            )
                        ),
                        1,
                    ))
                ),
            )
        )
    ).one()
    workbook = Workbook()

    def excel_text(value: str) -> str:
        return f"'{value}" if value.startswith(("=", "+", "-", "@", "\t", "\r")) else value

    summary = workbook.active
    summary.title = "Synthèse"
    summary.append(["Indicateur", "Valeur"])
    summary.append(["Personnes inscrites", analytics["total_clients"]])
    summary.append(["Comptes actifs", analytics["active_clients"]])
    summary.append(["Administrateurs", int(admin_counts[0] or 0)])
    summary.append(["Administrateurs actifs", int(admin_counts[1] or 0)])
    summary.append(["Dossiers de financement reçus", int(project_counts[0] or 0)])
    summary.append(["Dossiers à instruire", int(project_counts[2] or 0)])
    summary.append(["Montant total sollicité (FCFA)", project_counts[1] or 0])
    summary.append(["Demandes d'accompagnement", int(support_counts[0] or 0)])
    summary.append(["Accompagnements en cours", int(support_counts[1] or 0)])
    summary.append(["Profils avec ville et quartier", analytics["location_profiles"]])
    summary.append(["Date d'export", datetime.now(timezone.utc).date().isoformat()])

    sheets = (
        ("Sexe", "sexes", ("Catégorie", "Personnes")),
        ("Tranches d'âge", "age_groups", ("Tranche d'âge estimée", "Personnes")),
        ("Régions", "regions", ("Région", "Personnes")),
        ("Villes", "cities", ("Région et ville", "Personnes")),
        ("Quartiers", "neighborhoods", ("Ville et quartier", "Personnes")),
        ("Situation professionnelle", "professional_situations", ("Situation", "Personnes")),
    )
    for sheet_name, key, headers in sheets:
        worksheet = workbook.create_sheet(sheet_name)
        worksheet.append(list(headers))
        for item in analytics[key]:
            worksheet.append((excel_text(str(item["label"])), item["count"]))

    registrations = workbook.create_sheet("Inscriptions mensuelles")
    registrations.append(["Mois", "Nouvelles inscriptions"])
    for item in analytics["registrations_by_month"]:
        registrations.append((excel_text(str(item["month"])), item["count"]))

    header_fill = PatternFill(fill_type="solid", fgColor="E99363")
    for worksheet in workbook.worksheets:
        worksheet.freeze_panes = "A2"
        worksheet.auto_filter.ref = worksheet.dimensions
        for cell in worksheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = header_fill
            cell.alignment = Alignment(vertical="center")
        for column_cells in worksheet.columns:
            column_index = column_cells[0].column
            width = max(
                (len(str(cell.value or "")) for cell in column_cells),
                default=0,
            )
            worksheet.column_dimensions[get_column_letter(column_index)].width = min(
                max(width + 2, 14), 52
            )

    output = io.BytesIO()
    workbook.save(output)
    filename_date = datetime.now(timezone.utc).date().isoformat()
    return Response(
        output.getvalue(),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition":
                f'attachment; filename="ligueey-statistiques-{filename_date}.xlsx"'
        },
    )


@app.get("/api/admin/accounts")
async def list_admin_accounts(_: User = Depends(require_super_admin), db: AsyncSession = Depends(get_db)) -> list[dict]:
    accounts = (await db.scalars(
        select(User).where(User.role == Role.admin).order_by(User.created_at.desc())
    )).all()
    return [user_payload(account) for account in accounts]


@app.post("/api/admin/accounts", status_code=status.HTTP_201_CREATED)
async def create_admin_account(
    payload: AdminAccountInput,
    _: User = Depends(require_super_admin),
    db: AsyncSession = Depends(get_db),
) -> dict:
    email = str(payload.email).lower()
    if await db.scalar(select(User.id).where(User.email == email)):
        raise HTTPException(status_code=409, detail="Cette adresse e-mail est déjà utilisée.")
    temporary_password = secrets.token_urlsafe(18)
    account = User(
        email=email,
        full_name=payload.full_name.strip(),
        phone=payload.phone.strip() if payload.phone else None,
        password_hash=hash_password(temporary_password),
        role=Role.admin,
        admin_permissions=sorted({permission.value for permission in payload.admin_permissions}),
        must_change_password=True,
    )
    db.add(account)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=409, detail="Cette adresse e-mail est déjà utilisée.") from None
    await db.refresh(account)
    return {"user": user_payload(account), "temporary_password": temporary_password}


@app.patch("/api/admin/accounts/{account_id}")
async def update_admin_account(
    account_id: UUID,
    payload: AdminAccountUpdate,
    _: User = Depends(require_super_admin),
    db: AsyncSession = Depends(get_db),
) -> dict:
    account = await db.scalar(select(User).where(User.id == account_id, User.role == Role.admin))
    if account is None:
        raise HTTPException(status_code=404, detail="Compte administrateur introuvable.")
    account.admin_permissions = sorted({permission.value for permission in payload.admin_permissions})
    account.is_active = payload.is_active
    await db.commit()
    await db.refresh(account)
    return user_payload(account)


def build_project_pdf(project: Project) -> bytes:
    output = io.BytesIO()
    document = canvas.Canvas(output, pagesize=A4)
    width, height = A4
    document.setFillColorRGB(0.08, 0.31, 0.23)
    document.rect(0, height - 90, width, 90, fill=1, stroke=0)
    document.setFillColorRGB(0.84, 0.95, 0.42)
    document.setFont("Helvetica-Bold", 11)
    document.drawString(45, height - 39, "LIGUËËY")
    document.setFillColorRGB(1, 1, 1)
    document.setFont("Helvetica-Bold", 17)
    document.drawString(45, height - 65, "FICHE DE SYNTHESE DU PROJET")
    y = height - 125
    fields = [
        ("Projet", project.title), ("Entreprise", project.company.name if project.company else "Non renseignée"),
        ("Porteur", project.owner.full_name if project.owner else "-"), ("Secteur", project.sector),
        ("Statut", STATUS_LABELS[project.status.value]),
        ("Montant sollicité (FCFA)", f"{project.amount_requested:,.0f}"),
        ("Apport personnel (FCFA)", f"{project.equity_amount:,.0f}"),
        ("Résumé", project.summary), ("Objectifs", project.objectives),
    ]
    document.setFillColorRGB(0.1, 0.14, 0.12)
    for label, raw in fields:
        document.setFont("Helvetica-Bold", 9)
        document.drawString(45, y, label.upper())
        y -= 16
        document.setFont("Helvetica", 10)
        text = str(raw or "-").encode("latin-1", "replace").decode("latin-1")
        words = text.split()
        line = ""
        for word in words:
            candidate = f"{line} {word}".strip()
            if stringWidth(candidate, "Helvetica", 10) > width - 90 and line:
                document.drawString(45, y, line)
                y -= 14
                line = word
            else:
                line = candidate
        document.drawString(45, y, line)
        y -= 28
        if y < 70:
            document.showPage()
            y = height - 60
    document.setFont("Helvetica", 8)
    document.setFillColorRGB(0.48, 0.52, 0.48)
    document.drawString(45, 35, "Document confidentiel - usage réservé au traitement du dossier.")
    document.save()
    return output.getvalue()


@app.post("/api/exports")
async def export_projects(
    payload: dict, user: User = Depends(require_permission(AdminPermission.finance)), db: AsyncSession = Depends(get_db),
) -> Response:
    raw_ids = payload.get("project_ids")
    file_format = payload.get("format")
    if not isinstance(raw_ids, list) or not 1 <= len(raw_ids) <= 25:
        raise HTTPException(status_code=422, detail="Sélectionnez de 1 à 25 dossiers.")
    try:
        project_ids = [UUID(item) for item in raw_ids]
    except (ValueError, TypeError):
        raise HTTPException(status_code=422, detail="Identifiant de dossier invalide.") from None
    if file_format not in ("pdf", "zip") or (file_format == "pdf" and len(project_ids) != 1):
        raise HTTPException(status_code=422, detail="Format d'export invalide.")
    statement = select(Project).where(Project.id.in_(project_ids)).options(
        selectinload(Project.company), selectinload(Project.owner), selectinload(Project.documents)
    )
    projects = (await db.scalars(statement)).all()
    if len(projects) != len(set(project_ids)):
        raise HTTPException(status_code=404, detail="Un ou plusieurs dossiers sont introuvables.")
    if any(project.status not in (ProjectStatus.approved, ProjectStatus.transmitted) for project in projects):
        raise HTTPException(status_code=409, detail="Seuls les dossiers validés ou transmis peuvent être exportés.")
    if file_format == "pdf":
        project = projects[0]
        filename = f"ace-{project.id}.pdf"
        return Response(build_project_pdf(project), media_type="application/pdf", headers={"Content-Disposition": f'attachment; filename="{filename}"'})
    archive = io.BytesIO()
    total_size = 0
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as bundle:
        for project in projects:
            prefix = f"{project.id}"
            bundle.writestr(f"{prefix}/synthese.pdf", build_project_pdf(project))
            for item in project.documents:
                path = Path(item.storage_path).resolve()
                if not path.is_file():
                    raise HTTPException(status_code=404, detail=f"Pièce justificative introuvable : {item.name}.")
                total_size += path.stat().st_size
                if total_size > 100 * 1024 * 1024:
                    raise HTTPException(status_code=413, detail="L'archive dépasse la limite de 100 Mo.")
                category = item.category if item.category in PROJECT_DOCUMENT_CATEGORIES else "non-classees"
                bundle.write(path, f"{prefix}/pieces/{category}/{item.id}-{Path(item.name).name}")
    archive.seek(0)
    date = datetime.now(timezone.utc).date().isoformat()
    return StreamingResponse(archive, media_type="application/zip", headers={"Content-Disposition": f'attachment; filename="ligueey-dossiers-{date}.zip"'})


@app.post("/api/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(_: User = Depends(get_current_user)) -> Response:
    return Response(status_code=status.HTTP_204_NO_CONTENT)
