import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.deps import get_current_auth, get_db, require_auth, require_roles, require_superadmin
from backend.app.core.security import AuthContext, UserRole, generate_api_key
from backend.app.models.auth import ApiKey
from backend.app.models.institution import Institution

router = APIRouter()


class InstitutionCreateRequest(BaseModel):
    slug: str = Field(..., min_length=3, max_length=64, description="URL-safe unique identifier")
    name: str = Field(..., min_length=2, max_length=255)
    institution_type: str = Field("museum", description="museum, university, national_archive, library, private_collection")
    country_code: str = Field("IND", min_length=2, max_length=3)
    contact_email: Optional[str] = None
    metadata: dict = Field(default_factory=dict)


class InstitutionResponse(BaseModel):
    id: uuid.UUID
    slug: str
    name: str
    institution_type: str
    country_code: str
    contact_email: Optional[str] = None
    metadata: dict = Field(default_factory=dict, alias="metadata_")
    is_active: bool
    created_at: str

    class Config:
        populate_by_name = True


class ApiKeyCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=255, description="Key description, e.g. Curator Ingestion Key")
    role: UserRole = Field(UserRole.CURATOR, description="SUPERADMIN, INSTITUTION_ADMIN, CURATOR, RESEARCHER")
    permissions: List[str] = Field(default_factory=list)
    rate_limit_rpm: int = Field(120, ge=10, le=1000)


class ApiKeyResponse(BaseModel):
    id: uuid.UUID
    name: str
    key_prefix: str
    raw_api_key: Optional[str] = None
    role: str
    permissions: List[str]
    created_at: str


@router.post(
    "",
    response_model=InstitutionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register New Archival Institution",
    description="Registers an external organization, museum, university, or national archive with dedicated tenant isolation.",
)
async def create_institution(
    req: InstitutionCreateRequest,
    auth: AuthContext = Depends(require_auth),
    session: AsyncSession = Depends(get_db),
) -> InstitutionResponse:
    # Check superadmin or platform permission
    if not auth.is_superadmin() and "MANAGE_INSTITUTIONS" not in auth.permissions:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only platform superadmins can register new institutions.",
        )

    # Check unique slug
    clean_slug = req.slug.strip().lower()
    stmt = select(Institution).where(Institution.slug == clean_slug)
    existing = (await session.execute(stmt)).scalar_one_or_none()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"An institution with slug '{clean_slug}' already exists.",
        )

    inst = Institution(
        slug=clean_slug,
        name=req.name.strip(),
        institution_type=req.institution_type,
        country_code=req.country_code.upper(),
        contact_email=req.contact_email,
        metadata_=req.metadata,
        is_active=True,
    )
    session.add(inst)
    await session.commit()
    await session.refresh(inst)

    return InstitutionResponse(
        id=inst.id,
        slug=inst.slug,
        name=inst.name,
        institution_type=inst.institution_type,
        country_code=inst.country_code,
        contact_email=inst.contact_email,
        metadata_=inst.metadata_ or {},
        is_active=inst.is_active,
        created_at=inst.created_at.isoformat(),
    )


@router.get(
    "",
    response_model=List[InstitutionResponse],
    summary="List Registered Institutions",
    description="Lists all active archival institutions and museums onboarded to the archive.",
)
async def list_institutions(
    session: AsyncSession = Depends(get_db),
) -> List[InstitutionResponse]:
    stmt = select(Institution).where(Institution.is_active == True).order_by(Institution.name.asc())
    rows = (await session.execute(stmt)).scalars().all()
    return [
        InstitutionResponse(
            id=r.id,
            slug=r.slug,
            name=r.name,
            institution_type=r.institution_type,
            country_code=r.country_code,
            contact_email=r.contact_email,
            metadata_=r.metadata_ or {},
            is_active=r.is_active,
            created_at=r.created_at.isoformat(),
        )
        for r in rows
    ]


@router.get(
    "/{identifier}",
    response_model=InstitutionResponse,
    summary="Get Institution Details",
)
async def get_institution(
    identifier: str,
    session: AsyncSession = Depends(get_db),
) -> InstitutionResponse:
    # Try by UUID or slug
    try:
        inst_uuid = uuid.UUID(identifier)
        stmt = select(Institution).where(Institution.id == inst_uuid)
    except ValueError:
        stmt = select(Institution).where(Institution.slug == identifier.strip().lower())

    inst = (await session.execute(stmt)).scalar_one_or_none()
    if not inst:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Institution '{identifier}' not found.",
        )

    return InstitutionResponse(
        id=inst.id,
        slug=inst.slug,
        name=inst.name,
        institution_type=inst.institution_type,
        country_code=inst.country_code,
        contact_email=inst.contact_email,
        metadata_=inst.metadata_ or {},
        is_active=inst.is_active,
        created_at=inst.created_at.isoformat(),
    )


@router.post(
    "/{identifier}/api-keys",
    response_model=ApiKeyResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Generate API Key for Institution",
    description="Issues a secure API key scoped to the specified institution for automated batch deposits and curatorial ingestion.",
)
async def create_institution_api_key(
    identifier: str,
    req: ApiKeyCreateRequest,
    auth: AuthContext = Depends(require_auth),
    session: AsyncSession = Depends(get_db),
) -> ApiKeyResponse:
    # Resolve institution
    try:
        inst_uuid = uuid.UUID(identifier)
        stmt = select(Institution).where(Institution.id == inst_uuid)
    except ValueError:
        stmt = select(Institution).where(Institution.slug == identifier.strip().lower())

    inst = (await session.execute(stmt)).scalar_one_or_none()
    if not inst:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Institution '{identifier}' not found.",
        )

    # Authorization: must be superadmin or institution admin of this specific institution
    if not auth.is_superadmin():
        if not auth.institution_id or str(auth.institution_id) != str(inst.id) or auth.role != UserRole.INSTITUTION_ADMIN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Must be Superadmin or Institution Admin to generate API keys.",
            )

    raw_key, api_key_model = generate_api_key(
        name=req.name.strip(),
        institution_id=inst.id,
        role=req.role,
        permissions=req.permissions,
        rate_limit_rpm=req.rate_limit_rpm,
    )
    session.add(api_key_model)
    await session.commit()
    await session.refresh(api_key_model)

    return ApiKeyResponse(
        id=api_key_model.id,
        name=api_key_model.name,
        key_prefix=api_key_model.key_prefix,
        raw_api_key=raw_key,  # Returned only once upon creation
        role=api_key_model.role,
        permissions=list(api_key_model.permissions or []),
        created_at=api_key_model.created_at.isoformat(),
    )
