import asyncio
from decimal import Decimal
from types import SimpleNamespace
from uuid import UUID, uuid4

from fastapi import HTTPException

from app.main import app, available_project_statuses, available_support_statuses, build_project_pdf
from app.models import AdminPermission, Base, CandidateProfile, Project, ProjectDocument, ProjectStatus, RecruiterProfile, Role, SupportKind, SupportStatus, User
from app.schemas import ProjectInput, RecruiterApprovalInput, SignupInput, SupportInput, SupportReviewInput
from app.schemas import AdminAccountInput
from app.security import create_access_token, get_current_user, hash_password, has_permission, require_permission, verify_password
from app.settings import settings
import jwt


def test_passwords_are_hashed_and_verified() -> None:
    encoded = hash_password("LIGUEEY-test-password")

    assert encoded != "LIGUEEY-test-password"
    assert verify_password("LIGUEEY-test-password", encoded)
    assert not verify_password("wrong-password", encoded)


def test_access_token_contains_user_id_and_expiration() -> None:
    user_id = uuid4()
    token = create_access_token(user_id)
    claims = jwt.decode(token, settings.jwt_secret_key, algorithms=["HS256"])

    assert claims["sub"] == str(user_id)
    assert "exp" in claims


def test_project_input_rejects_negative_amounts() -> None:
    try:
        ProjectInput(
            title="Projet de test",
            amount_requested=Decimal("-1"),
        )
    except ValueError:
        return
    raise AssertionError("Les montants négatifs doivent être refusés.")


def test_signup_rejects_mismatched_password_confirmation() -> None:
    try:
        SignupInput(
            email="client@example.com",
            password="SecurePass123",
            confirm_password="DifferentPass123",
            full_name="Awa Ndiaye",
            phone="+221770000000",
            sex="Femme",
            birth_year=1990,
            region="Dakar",
            city="Dakar",
            neighborhood="Plateau",
            professional_situation="Entrepreneur / indépendant",
        )
    except ValueError as error:
        assert "ne correspondent pas" in str(error)
        return
    raise AssertionError("L'inscription doit refuser deux mots de passe différents.")


def test_signup_accepts_matching_password_confirmation() -> None:
    payload = SignupInput(
        email="client@example.com",
        password="SecurePass123",
        confirm_password="SecurePass123",
        full_name="Awa Ndiaye",
        phone="+221770000000",
        sex="Femme",
        birth_year=1990,
        region="Dakar",
        city="Dakar",
        neighborhood="Plateau",
        professional_situation="Entrepreneur / indépendant",
    )

    assert payload.password == payload.confirm_password
    assert payload.sex.value == "Femme"
    assert payload.region.value == "Dakar"


def test_job_seeker_signup_requires_search_profile() -> None:
    try:
        SignupInput(
            email="candidate@example.com",
            password="SecurePass123",
            confirm_password="SecurePass123",
            full_name="Awa Ndiaye",
            phone="+221770000000",
            city="Dakar",
            neighborhood="Plateau",
            profile_type="job_seeker",
        )
    except ValueError as error:
        assert "domaine" in str(error)
        return
    raise AssertionError("Un profil candidat doit indiquer son domaine et son poste recherché.")


def test_recruiter_signup_requires_organization_details() -> None:
    try:
        SignupInput(
            email="recruiter@example.com",
            password="SecurePass123",
            confirm_password="SecurePass123",
            full_name="Awa Ndiaye",
            phone="+221770000000",
            city="Dakar",
            neighborhood="Plateau",
            profile_type="recruiter",
        )
    except ValueError as error:
        assert "entreprise" in str(error)
        return
    raise AssertionError("Un compte recruteur doit indiquer son organisation et son secteur.")


def test_signup_roles_preserve_entrepreneur_as_default_and_candidate_consent() -> None:
    entrepreneur = SignupInput(
        email="entrepreneur@example.com",
        password="SecurePass123",
        confirm_password="SecurePass123",
        full_name="Awa Ndiaye",
        phone="+221770000000",
        sex="Femme",
        birth_year=1990,
        city="Dakar",
        neighborhood="Plateau",
        professional_situation="Entrepreneur / indépendant",
    )
    candidate = SignupInput(
        email="candidate@example.com",
        password="SecurePass123",
        confirm_password="SecurePass123",
        full_name="Awa Ndiaye",
        phone="+221770000000",
        city="Dakar",
        neighborhood="Plateau",
        profile_type="job_seeker",
        employment_domain="Commerce / vente",
        desired_job_title="Vendeuse",
        publish_profile=True,
    )

    assert entrepreneur.profile_type.value == "entrepreneur"
    assert candidate.publish_profile


def test_signup_creates_candidate_profile_private_by_default() -> None:
    import asyncio
    from uuid import UUID

    from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

    import app.main as main_module

    async def verify_signup() -> None:
        engine = create_async_engine("sqlite+aiosqlite:///:memory:")
        try:
            async with engine.begin() as connection:
                await connection.run_sync(Base.metadata.create_all)
            session_factory = async_sessionmaker(engine, expire_on_commit=False)
            async with session_factory() as session:
                payload = SignupInput(
                    email="candidate@example.com",
                    password="SecurePass123",
                    confirm_password="SecurePass123",
                    full_name="Awa Ndiaye",
                    phone="+221770000000",
                    city="Dakar",
                    neighborhood="Plateau",
                    profile_type="job_seeker",
                    employment_domain="Commerce / vente",
                    desired_job_title="Vendeuse",
                )
                result = await main_module.signup(payload, session)
                user_id = result["user"]["id"]
                profile = await session.get(CandidateProfile, UUID(user_id))
                assert result["user"]["profile_type"] == "job_seeker"
                assert profile is not None
                assert not profile.published
        finally:
            await engine.dispose()

    asyncio.run(verify_signup())


def test_candidate_search_requires_approved_recruiter_and_only_returns_published_profiles() -> None:
    import asyncio
    from uuid import uuid4

    from fastapi import HTTPException
    from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

    import app.main as main_module

    async def verify_search() -> None:
        engine = create_async_engine("sqlite+aiosqlite:///:memory:")
        try:
            async with engine.begin() as connection:
                await connection.run_sync(Base.metadata.create_all)
            session_factory = async_sessionmaker(engine, expire_on_commit=False)
            async with session_factory() as session:
                published_candidate = User(
                    id=uuid4(), email="published@example.com", password_hash="x",
                    profile_type="job_seeker", full_name="Published Candidate", city="Dakar",
                )
                private_candidate = User(
                    id=uuid4(), email="private@example.com", password_hash="x",
                    profile_type="job_seeker", full_name="Private Candidate", city="Dakar",
                )
                recruiter = User(
                    id=uuid4(), email="recruiter@example.com", password_hash="x",
                    profile_type="recruiter", recruiter_approved=False,
                )
                admin = User(
                    id=uuid4(), email="admin@example.com", password_hash="x",
                    role=Role.super_admin,
                )
                session.add_all([
                    published_candidate,
                    private_candidate,
                    recruiter,
                    admin,
                    RecruiterProfile(
                        user_id=recruiter.id, company_name="Example", sector="Commerce",
                    ),
                    CandidateProfile(
                        user_id=published_candidate.id, employment_domain="Commerce",
                        desired_job_title="Vendeuse", published=True,
                    ),
                    CandidateProfile(
                        user_id=private_candidate.id, employment_domain="Commerce",
                        desired_job_title="Caissière", published=False,
                    ),
                ])
                await session.commit()

                try:
                    await main_module.search_candidates(None, None, recruiter, session)
                except HTTPException as error:
                    assert error.status_code == 403
                else:
                    raise AssertionError("Un recruteur non approuvé ne doit pas voir de candidats.")

                approval = await main_module.review_recruiter(
                    recruiter.id, RecruiterApprovalInput(approved=True), admin, session,
                )
                assert approval["approved"]
                candidates = await main_module.search_candidates(None, None, recruiter, session)
                assert [candidate["full_name"] for candidate in candidates] == ["Published Candidate"]
                assert "email" not in candidates[0]
        finally:
            await engine.dispose()

    asyncio.run(verify_search())


def test_signup_rejects_unknown_dropdown_choices() -> None:
    try:
        SignupInput(
            email="client@example.com",
            password="SecurePass123",
            confirm_password="SecurePass123",
            full_name="Awa Ndiaye",
            phone="+221770000000",
            sex="Autre",
            birth_year=1990,
            region="Dakar",
            city="Dakar",
            neighborhood="Plateau",
            professional_situation="Entrepreneur / indépendant",
        )
    except ValueError:
        return
    raise AssertionError("L'inscription doit refuser les choix absents des listes.")


def test_admin_permissions_are_scoped_and_super_admin_has_all_access() -> None:
    finance_admin = User(role=Role.admin, admin_permissions=["finance"])
    super_admin = User(role=Role.super_admin, admin_permissions=[])

    assert has_permission(finance_admin, AdminPermission.finance)
    assert not has_permission(finance_admin, AdminPermission.support)
    assert has_permission(super_admin, AdminPermission.finance)
    assert has_permission(super_admin, AdminPermission.support)
    assert has_permission(super_admin, AdminPermission.users)


def test_unassigned_admin_cannot_open_finance_routes() -> None:
    applicant_admin = User(role=Role.admin, admin_permissions=["users"])

    try:
        asyncio.run(require_permission(AdminPermission.finance)(applicant_admin))
    except HTTPException as error:
        assert error.status_code == 403
        return
    raise AssertionError("Un admin sans le rôle financement ne doit pas accéder aux dossiers.")


def test_temporary_password_account_is_blocked_until_password_change() -> None:
    user = User(role=Role.admin, admin_permissions=["finance"], must_change_password=True)

    try:
        asyncio.run(get_current_user(user))
    except HTTPException as error:
        assert error.status_code == 403
        assert "mot de passe" in error.detail.lower()
        return
    raise AssertionError("Le compte doit changer son mot de passe provisoire.")


def test_admin_account_requires_at_least_one_known_role() -> None:
    valid = AdminAccountInput(email="admin@example.com", full_name="Admin", admin_permissions=["finance", "support"])
    assert {permission.value for permission in valid.admin_permissions} == {"finance", "support"}
    try:
        AdminAccountInput(email="admin@example.com", full_name="Admin", admin_permissions=[])
    except ValueError:
        return
    raise AssertionError("Un compte administrateur doit recevoir au moins un rôle.")


def test_project_review_exposes_only_allowed_next_statuses() -> None:
    assert available_project_statuses(ProjectStatus.approved) == ["approved", "transmitted"]
    assert available_project_statuses(ProjectStatus.rejected) == ["rejected"]


def test_support_review_exposes_only_allowed_next_statuses() -> None:
    assert available_support_statuses(SupportStatus.received) == ["received", "qualification", "rejected"]
    assert available_support_statuses(SupportStatus.closed) == ["closed"]


def test_openapi_exposes_fastapi_workflows() -> None:
    schema = app.openapi()
    signup = schema["components"]["schemas"]["SignupInput"]

    assert schema["info"]["title"] == "LIGUËËY API"
    assert {"city", "neighborhood", "phone"}.issubset(signup["required"])
    assert {"profile_type", "sex", "birth_year", "employment_domain", "desired_job_title", "recruiter_company"}.issubset(signup["properties"])
    assert "region" not in signup["required"]
    assert "address" not in signup["properties"]
    assert "/api/auth/login" in schema["paths"]
    assert "/api/projects/{project_id}/review" in schema["paths"]
    assert "/api/support-requests/{support_id}/review" in schema["paths"]
    assert "/api/exports" in schema["paths"]
    assert "/api/admin/accounts" in schema["paths"]
    assert "/api/admin/analytics/export" in schema["paths"]
    assert "/api/auth/change-password" in schema["paths"]
    assert "job_search" in schema["components"]["schemas"]["SupportKind"]["enum"]
    assert "details" in schema["components"]["schemas"]["SupportInput"]["properties"]


def test_models_define_sqlite_tables() -> None:
    assert {
        "users", "companies", "projects", "support_requests",
        "project_documents", "support_documents", "messages", "audit_logs",
    }.issubset(Base.metadata.tables)
    assert len(Base.metadata.sorted_tables) == len(Base.metadata.tables)


def test_project_document_upload_accepts_a_multipart_category() -> None:
    operation = app.openapi()["paths"]["/api/projects/{project_id}/documents"]["post"]
    request_schema = operation["requestBody"]["content"]["multipart/form-data"]["schema"]
    schema_name = request_schema["$ref"].split("/")[-1]
    properties = app.openapi()["components"]["schemas"][schema_name]["properties"]

    assert "file" in properties
    assert "category" in properties


def test_sqlite_can_create_all_tables_and_autoincrement_audit_logs() -> None:
    from sqlalchemy import insert, select
    from sqlalchemy.ext.asyncio import create_async_engine

    from app.models import AuditLog

    async def check_schema() -> None:
        engine = create_async_engine("sqlite+aiosqlite:///:memory:")
        try:
            async with engine.begin() as connection:
                await connection.run_sync(Base.metadata.create_all)
                result = await connection.execute(
                    insert(AuditLog).values(
                        entity_type="project",
                        entity_id=uuid4(),
                        action="created",
                    )
                )
                assert result.inserted_primary_key[0] == 1
                audit_log_id = await connection.scalar(select(AuditLog.id))
                assert audit_log_id == 1
        finally:
            await engine.dispose()

    asyncio.run(check_schema())


def test_existing_sqlite_users_table_gets_signup_profile_columns() -> None:
    from sqlalchemy import inspect
    from sqlalchemy.ext.asyncio import create_async_engine

    from app.database import ensure_database_schema

    async def check_schema_upgrade() -> None:
        engine = create_async_engine("sqlite+aiosqlite:///:memory:")
        try:
            async with engine.begin() as connection:
                await connection.exec_driver_sql(
                    "CREATE TABLE users ("
                    "id CHAR(32) PRIMARY KEY, email VARCHAR(320) NOT NULL, "
                    "password_hash VARCHAR(255) NOT NULL, role VARCHAR(20) NOT NULL, "
                    "admin_permissions JSON NOT NULL, must_change_password BOOLEAN NOT NULL, "
                    "full_name VARCHAR(200) NOT NULL, phone VARCHAR(40), "
                    "is_active BOOLEAN NOT NULL, created_at DATETIME NOT NULL)"
                )
                await connection.exec_driver_sql(
                    "CREATE TABLE project_documents ("
                    "id CHAR(32) PRIMARY KEY, project_id CHAR(32) NOT NULL, "
                    "owner_id CHAR(32) NOT NULL, name VARCHAR(255) NOT NULL, "
                    "storage_path VARCHAR(1000) NOT NULL, mime_type VARCHAR(100) NOT NULL, "
                    "size_bytes BIGINT NOT NULL, created_at DATETIME NOT NULL)"
                )
                await connection.exec_driver_sql(
                    "CREATE TABLE support_requests (id CHAR(32) PRIMARY KEY)"
                )
            await ensure_database_schema(engine)
            async with engine.connect() as connection:
                columns = await connection.run_sync(
                    lambda sync_connection: {
                        column["name"] for column in inspect(sync_connection).get_columns("users")
                    }
                )
                document_columns = await connection.run_sync(
                    lambda sync_connection: {
                        column["name"] for column in inspect(sync_connection).get_columns("project_documents")
                    }
                )
                support_columns = await connection.run_sync(
                    lambda sync_connection: {
                        column["name"] for column in inspect(sync_connection).get_columns("support_requests")
                    }
                )
            assert {
                "sex", "birth_year", "address", "region", "city", "neighborhood",
                "professional_situation", "profile_type", "recruiter_approved"
            }.issubset(columns)
            assert "category" in document_columns
            assert "related_project_id" in support_columns
            assert "details" in support_columns
        finally:
            await engine.dispose()

    asyncio.run(check_schema_upgrade())


def test_funding_submission_requires_documents_and_links_assistance_to_draft() -> None:
    from sqlalchemy import select
    from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

    import app.main as main_module
    from app.models import SupportRequest

    async def verify_flow() -> None:
        engine = create_async_engine("sqlite+aiosqlite:///:memory:")
        try:
            async with engine.begin() as connection:
                await connection.run_sync(Base.metadata.create_all)
            session_factory = async_sessionmaker(engine, expire_on_commit=False)
            async with session_factory() as session:
                user = User(
                    email="funding-flow@example.com",
                    password_hash="not-used",
                    role=Role.applicant,
                    full_name="Porteur de projet",
                )
                session.add(user)
                await session.flush()
                project = Project(
                    owner_id=user.id,
                    title="Transformation agricole",
                    summary="Projet de transformation locale",
                    amount_requested=100000,
                    equity_amount=0,
                    funding_need="equipment",
                )
                session.add(project)
                await session.flush()
                session.add(ProjectDocument(
                    project_id=project.id,
                    owner_id=user.id,
                    name="cni.pdf",
                    category="identity",
                    storage_path=f"/uploads/{uuid4()}.pdf",
                    mime_type="application/pdf",
                    size_bytes=100,
                ))
                await session.commit()

                try:
                    await main_module.submit_project(project.id, user, session)
                except HTTPException as error:
                    assert error.status_code == 409
                    assert "Business plan" in error.detail
                else:
                    raise AssertionError("Le dépôt doit être bloqué lorsqu'une pièce requise manque.")

                assert project.status == ProjectStatus.draft
                required_categories = (
                    "business_plan", "rccm", "ninea", "company_statutes",
                    "financial_statements",
                )
                session.add_all([
                    ProjectDocument(
                        project_id=project.id,
                        owner_id=user.id,
                        name=f"{category}.pdf",
                        category=category,
                        storage_path=f"/uploads/{uuid4()}.pdf",
                        mime_type="application/pdf",
                        size_bytes=100,
                    )
                    for category in required_categories
                ])
                await session.commit()
                session.expire(project, ["documents"])
                result = await main_module.submit_project(project.id, user, session)
                assert result["status"] == "submitted"
                await session.refresh(project)
                assert project.status == ProjectStatus.submitted

                support = await main_module.create_support_request(
                    SupportInput(
                        support_type=SupportKind.strategy,
                        related_project_id=project.id,
                        project_description="Aide à finaliser le dossier",
                        needs="Aide à réunir les pièces justificatives",
                        details={"strategy_needs": ["Recherche de financement"]},
                    ),
                    user,
                    session,
                )
                saved_support = await session.scalar(
                    select(SupportRequest).where(SupportRequest.id == UUID(support["id"]))
                )
                assert saved_support.related_project_id == project.id
                assert support["related_project_id"] == str(project.id)
                support_details = await main_module.get_support_request(
                    UUID(support["id"]), user, session
                )
                assert support_details["related_project"]["id"] == str(project.id)
                project_details = await main_module.get_project(project.id, user, session)
                assert project_details["linked_support_requests"][0]["id"] == support["id"]

                job_support = await main_module.create_support_request(
                    SupportInput(
                        support_type=SupportKind.job_search,
                        project_description="Je cherche un poste d'assistante comptable",
                        needs="Aide pour préparer ma candidature",
                        details={
                            "job_title": "Assistante comptable",
                            "employment_sectors": ["Finance / assurance"],
                            "job_city": "Dakar",
                            "experience_level": "junior",
                            "has_cv": False,
                            "job_support_needs": ["Créer ou améliorer mon CV"],
                        },
                    ),
                    user,
                    session,
                )
                saved_job_support = await session.scalar(
                    select(SupportRequest).where(SupportRequest.id == UUID(job_support["id"]))
                )
                assert job_support["support_type"] == SupportKind.job_search.value
                assert job_support["sector"] == "Finance / assurance"
                assert saved_job_support.details["has_cv"] is False
                assert saved_job_support.details["job_title"] == "Assistante comptable"

                for support_type, details in (
                    (
                        SupportKind.creation,
                        {
                            "business_stage": "idea",
                            "company_formalized": False,
                            "creation_support_needs": ["Étude de marché"],
                        },
                    ),
                    (
                        SupportKind.both,
                        {
                            "business_stage": "preparation",
                            "company_formalized": True,
                            "creation_support_needs": ["Formalités de création"],
                            "strategy_needs": ["Commercial et marketing"],
                        },
                    ),
                ):
                    saved_support = await main_module.create_support_request(
                        SupportInput(
                            support_type=support_type,
                            project_description="Demande de test",
                            needs="Accompagnement demandé",
                            details=details,
                        ),
                        user,
                        session,
                    )
                    assert saved_support["support_type"] == support_type.value
                    assert all(
                        saved_support["details"][key] == value
                        for key, value in details.items()
                    )
        finally:
            await engine.dispose()

    asyncio.run(verify_flow())


def test_support_conversion_links_the_created_funding_draft() -> None:
    from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

    import app.main as main_module
    from app.models import SupportRequest

    async def verify_conversion() -> None:
        engine = create_async_engine("sqlite+aiosqlite:///:memory:")
        try:
            async with engine.begin() as connection:
                await connection.run_sync(Base.metadata.create_all)
            session_factory = async_sessionmaker(engine, expire_on_commit=False)
            async with session_factory() as session:
                owner = User(
                    email="support-conversion@example.com",
                    password_hash="not-used",
                    role=Role.applicant,
                    full_name="Porteur",
                )
                admin = User(
                    email="support-admin@example.com",
                    password_hash="not-used",
                    role=Role.admin,
                    admin_permissions=[AdminPermission.support.value],
                    full_name="Conseiller",
                )
                session.add_all([owner, admin])
                await session.flush()
                support = SupportRequest(
                    owner_id=owner.id,
                    support_type=SupportKind.strategy,
                    status=SupportStatus.in_progress,
                    project_description="Accompagnement du dossier",
                    needs="Préparer le financement",
                )
                session.add(support)
                await session.commit()

                result = await main_module.review_support_request(
                    support.id,
                    SupportReviewInput(
                        status=SupportStatus.ready,
                        support_type=SupportKind.strategy,
                    ),
                    admin,
                    session,
                )
                await session.refresh(support)
                linked_project = await session.get(Project, support.related_project_id)
                assert result["status"] == SupportStatus.transferred.value
                assert linked_project is not None
                assert linked_project.source_support_id == support.id

                job_support = SupportRequest(
                    owner_id=owner.id,
                    support_type=SupportKind.job_search,
                    status=SupportStatus.in_progress,
                    project_description="Recherche d'un poste",
                    needs="Préparer ma candidature",
                    details={"job_title": "Comptable"},
                )
                session.add(job_support)
                await session.commit()
                job_result = await main_module.review_support_request(
                    job_support.id,
                    SupportReviewInput(
                        status=SupportStatus.ready,
                        support_type=SupportKind.job_search,
                    ),
                    admin,
                    session,
                )
                await session.refresh(job_support)
                assert job_result["status"] == SupportStatus.ready.value
                assert job_support.related_project_id is None
        finally:
            await engine.dispose()

    asyncio.run(verify_conversion())


def test_project_document_upload_persists_its_category(monkeypatch, tmp_path) -> None:
    from io import BytesIO

    from sqlalchemy import select
    from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
    from starlette.datastructures import Headers, UploadFile

    import app.main as main_module
    from app.models import ProjectDocument

    monkeypatch.setattr(main_module.settings, "upload_dir", str(tmp_path))

    async def upload_and_read_category() -> tuple[dict, str | None]:
        engine = create_async_engine("sqlite+aiosqlite:///:memory:")
        try:
            async with engine.begin() as connection:
                await connection.run_sync(Base.metadata.create_all)
            session_factory = async_sessionmaker(engine, expire_on_commit=False)
            async with session_factory() as session:
                result = await main_module.persist_upload(
                    UploadFile(
                        file=BytesIO(b"%PDF-1.4 test"),
                        filename="business-plan.pdf",
                        headers=Headers({"content-type": "application/pdf"}),
                    ),
                    uuid4(),
                    uuid4(),
                    session,
                    support=False,
                    category="business_plan",
                )
                document = await session.scalar(select(ProjectDocument))
                return result, document.category
        finally:
            await engine.dispose()

    result, saved_category = asyncio.run(upload_and_read_category())
    assert result["category"] == "business_plan"
    assert saved_category == "business_plan"


def test_signup_rejects_city_outside_selected_region() -> None:
    try:
        SignupInput(
            email="client@example.com",
            password="SecurePass123",
            confirm_password="SecurePass123",
            full_name="Awa Ndiaye",
            phone="+221770000000",
            sex="Femme",
            birth_year=1990,
            region="Dakar",
            city="Thiès",
            neighborhood="Centre-ville",
            professional_situation="Entrepreneur / indépendant",
        )
    except ValueError as error:
        assert "région" in str(error)
        return
    raise AssertionError("Une ville connue ne doit pas être acceptée dans une autre région.")


def test_location_options_include_all_senegalese_regions_and_city_suggestions() -> None:
    from app.locations import CITY_REGIONS, location_options_by_city, neighborhoods_for_city

    city_options = location_options_by_city()
    assert len(CITY_REGIONS) >= 30
    assert "Dakar" in city_options
    assert "Touba" in city_options
    assert "Plateau" in neighborhoods_for_city("Dakar")
    assert neighborhoods_for_city("Ville personnalisée") == ()


def test_signup_does_not_require_region_and_infers_it_from_city() -> None:
    from app.locations import region_for_city

    payload = SignupInput(
        email="client@example.com",
        password="SecurePass123",
        confirm_password="SecurePass123",
        full_name="Awa Ndiaye",
        phone="+221770000000",
        sex="Femme",
        birth_year=1990,
        city="Touba",
        neighborhood="Ndamatou",
        professional_situation="Entrepreneur / indépendant",
    )

    assert payload.region is None
    assert region_for_city(payload.city) == "Diourbel"


def test_analytics_endpoint_requires_super_admin() -> None:
    from app.security import require_super_admin

    try:
        asyncio.run(require_super_admin(User(role=Role.admin, admin_permissions=["users"])))
    except HTTPException as error:
        assert error.status_code == 403
        return
    raise AssertionError("Les statistiques doivent être réservées au super-admin.")


def test_analytics_returns_aggregated_profile_counts() -> None:
    from datetime import date, datetime, timezone

    from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

    from app.main import user_analytics

    async def check_analytics() -> dict:
        engine = create_async_engine("sqlite+aiosqlite:///:memory:")
        try:
            async with engine.begin() as connection:
                await connection.run_sync(Base.metadata.create_all)
            session_factory = async_sessionmaker(engine, expire_on_commit=False)
            async with session_factory() as session:
                session.add_all([
                    User(
                        email="awa@example.com",
                        password_hash="not-used",
                        role=Role.applicant,
                        full_name="Awa Ndiaye",
                        sex="Femme",
                        birth_year=date.today().year - 30,
                        region="Dakar",
                        city="Dakar",
                        neighborhood="Plateau",
                        professional_situation="Entrepreneur / indépendant",
                        is_active=True,
                        created_at=datetime.now(timezone.utc),
                    ),
                    User(
                        email="legacy@example.com",
                        password_hash="not-used",
                        role=Role.applicant,
                        full_name="Compte historique",
                        is_active=False,
                        created_at=datetime.now(timezone.utc),
                    ),
                    User(
                        email="admin@example.com",
                        password_hash="not-used",
                        role=Role.admin,
                        full_name="Administrateur",
                        is_active=True,
                    ),
                ])
                await session.commit()
                return await user_analytics(User(role=Role.super_admin), session)
        finally:
            await engine.dispose()

    result = asyncio.run(check_analytics())
    assert result["total_clients"] == 2
    assert result["active_clients"] == 1
    assert result["location_profiles"] == 1
    assert {"label": "Femme", "count": 1} in result["sexes"]
    assert {"label": "Non renseigné", "count": 1} in result["sexes"]
    assert {"label": "25–34 ans", "count": 1} in result["age_groups"]
    assert {"label": "Dakar - Dakar", "count": 1} in result["cities"]
    assert {"label": "Dakar - Plateau", "count": 1} in result["neighborhoods"]
    assert len(result["registrations_by_month"]) == 12
    assert sum(item["count"] for item in result["registrations_by_month"]) == 2
    assert not {"email", "full_name", "address"} & result.keys()


def test_analytics_export_is_excel_with_all_aggregated_sheets(monkeypatch) -> None:
    from io import BytesIO

    from openpyxl import load_workbook
    from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

    import app.main as main_module

    analytics = {
        "total_clients": 2,
        "active_clients": 1,
        "location_profiles": 1,
        "sexes": [{"label": "Femme", "count": 1}],
        "age_groups": [{"label": "25–34 ans", "count": 1}],
        "regions": [{"label": "Dakar", "count": 1}],
        "cities": [{"label": "=1+1", "count": 1}],
        "neighborhoods": [{"label": "Dakar - Plateau", "count": 1}],
        "professional_situations": [{"label": "Entrepreneur / indépendant", "count": 1}],
        "registrations_by_month": [{"month": "2026-10", "count": 2}],
    }

    async def get_test_analytics(_admin, _db) -> dict:
        return analytics

    async def create_export() -> object:
        engine = create_async_engine("sqlite+aiosqlite:///:memory:")
        try:
            async with engine.begin() as connection:
                await connection.run_sync(Base.metadata.create_all)
            session_factory = async_sessionmaker(engine, expire_on_commit=False)
            async with session_factory() as session:
                return await main_module.export_user_analytics(
                    User(role=Role.super_admin),
                    db=session,
                )
        finally:
            await engine.dispose()

    monkeypatch.setattr(main_module, "user_analytics", get_test_analytics)
    response = asyncio.run(create_export())
    workbook = load_workbook(BytesIO(response.body), read_only=True, data_only=True)

    assert response.media_type == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    assert response.headers["content-disposition"].endswith(".xlsx\"")
    assert workbook.sheetnames == [
        "Synthèse",
        "Sexe",
        "Tranches d'âge",
        "Régions",
        "Villes",
        "Quartiers",
        "Situation professionnelle",
        "Inscriptions mensuelles",
    ]
    assert workbook["Synthèse"]["B2"].value == 2
    assert workbook["Synthèse"]["B3"].value == 1
    assert workbook["Synthèse"]["B6"].value == 0
    assert workbook["Sexe"]["A2"].value == "Femme"
    assert workbook["Villes"]["A2"].value == "'=1+1"
    assert workbook["Villes"]["A2"].data_type == "s"
    assert workbook["Villes"]["B2"].value == 1
    assert workbook["Inscriptions mensuelles"]["B2"].value == 2
    assert "e-mail" not in str(response.body)
    workbook.close()


def test_project_summary_export_is_a_pdf() -> None:
    project = SimpleNamespace(
        id=uuid4(),
        title="Projet LIGUËËY",
        company=SimpleNamespace(name="Entreprise test"),
        owner=SimpleNamespace(full_name="Awa Ndiaye"),
        sector="Agriculture",
        status=ProjectStatus.approved,
        amount_requested=Decimal("2500000"),
        equity_amount=Decimal("250000"),
        summary="Développer une activité agricole.",
        objectives="Créer des emplois locaux.",
    )

    assert build_project_pdf(project).startswith(b"%PDF-")
