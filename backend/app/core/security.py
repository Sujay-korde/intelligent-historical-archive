import hashlib
import hmac
import secrets
import uuid
from datetime import datetime
from enum import Enum
from typing import Any, List, Optional, Set, Union
from pydantic import BaseModel, ConfigDict
from fastapi import Header, HTTPException, Security, status
from fastapi.security import APIKeyHeader, HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.auth import ApiKey
from backend.app.models.document import Document


class UserRole(str, Enum):
    SUPERADMIN = "SUPERADMIN"
    INSTITUTION_ADMIN = "INSTITUTION_ADMIN"
    CURATOR = "CURATOR"
    RESEARCHER = "RESEARCHER"
    PUBLIC_USER = "PUBLIC_USER"


class AccessLevel(str, Enum):
    PUBLIC = "PUBLIC"
    RESTRICTED = "RESTRICTED"
    CONFIDENTIAL = "CONFIDENTIAL"
    EMBARGOED = "EMBARGOED"


class VerificationStatus(str, Enum):
    UNVERIFIED = "UNVERIFIED"
    VERIFIED = "VERIFIED"
    DISPUTED = "DISPUTED"
    RESTRICTED = "RESTRICTED"


class AuthContext(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    user_id: Optional[uuid.UUID] = None
    api_key_id: Optional[uuid.UUID] = None
    institution_id: Optional[uuid.UUID] = None
    role: UserRole = UserRole.PUBLIC_USER
    permissions: List[str] = []
    is_authenticated: bool = False
    name: str = "Anonymous User"

    def is_superadmin(self) -> bool:
        return self.role == UserRole.SUPERADMIN

    def is_institution_staff(self, institution_id: Optional[uuid.UUID]) -> bool:
        if self.is_superadmin():
            return True
        if not self.is_authenticated or not self.institution_id or not institution_id:
            return False
        return str(self.institution_id) == str(institution_id) and self.role in [
            UserRole.INSTITUTION_ADMIN,
            UserRole.CURATOR,
        ]

    def can_access_institution(self, institution_id: Optional[uuid.UUID]) -> bool:
        if self.is_superadmin():
            return True
        if not self.is_authenticated or not self.institution_id:
            return False
        return str(self.institution_id) == str(institution_id)

    def can_access_document(
        self,
        doc_or_institution_id: Any,
        access_level: Optional[Union[AccessLevel, str]] = None,
        verification_status: Optional[Union[VerificationStatus, str]] = None,
        embargo_until: Optional[datetime] = None,
    ) -> bool:
        """
        Enforce strict tenant and resource-level authorization.
        Security Rule: Never default unknown rights or access classifications to public.
        Supports both can_access_document(doc) and can_access_document(inst_id, access_level).
        """
        # Superadmin has full access across all tenants
        if self.is_superadmin():
            return True

        if access_level is not None or isinstance(doc_or_institution_id, (uuid.UUID, str)):
            target_inst = doc_or_institution_id
            acc_lvl = (access_level.value if isinstance(access_level, AccessLevel) else str(access_level or "RESTRICTED")).upper()
            verif = (verification_status.value if isinstance(verification_status, VerificationStatus) else str(verification_status or "UNVERIFIED")).upper()
            embargo = embargo_until
        else:
            doc = doc_or_institution_id
            target_inst = getattr(doc, "institution_id", None)
            acc_lvl = (getattr(doc, "access_level", "RESTRICTED") or "RESTRICTED").upper()
            verif = (getattr(doc, "verification_status", "UNVERIFIED") or "UNVERIFIED").upper()
            embargo = getattr(doc, "embargo_until", None)

        # Handle Embargo
        is_embargoed = False
        if embargo and embargo > datetime.utcnow():
            is_embargoed = True

        # Public verified and non-embargoed documents are accessible to all
        if acc_lvl == AccessLevel.PUBLIC.value:
            if is_embargoed:
                return self.is_institution_staff(target_inst)
            if verif == VerificationStatus.RESTRICTED.value:
                return self.is_institution_staff(target_inst)
            return True

        # For RESTRICTED, CONFIDENTIAL, or EMBARGOED:
        # Requires caller to belong to the owning institution
        if not self.is_authenticated or not self.institution_id:
            return False

        if not target_inst or str(self.institution_id) != str(target_inst):
            return False

        # If belonging to the owning institution:
        if acc_lvl == AccessLevel.CONFIDENTIAL.value:
            # Confidential requires Curator or Institution Admin
            return self.role in [UserRole.INSTITUTION_ADMIN, UserRole.CURATOR]

        # General RESTRICTED is accessible to all verified institution members
        return True


def hash_api_key(raw_key: str) -> str:
    return hashlib.sha256(raw_key.strip().encode("utf-8")).hexdigest()


def generate_api_key(
    name: str,
    institution_id: Optional[uuid.UUID],
    role: UserRole = UserRole.RESEARCHER,
    permissions: Optional[List[str]] = None,
    rate_limit_rpm: int = 60,
    expires_at: Optional[datetime] = None,
) -> tuple[str, ApiKey]:
    """Generates a secure API key, its SHA-256 hash, and SQLAlchemy model."""
    prefix = "ika_live_"
    secret_part = secrets.token_hex(24)
    raw_key = f"{prefix}{secret_part}"
    key_hash = hash_api_key(raw_key)

    api_key_obj = ApiKey(
        key_hash=key_hash,
        key_prefix=prefix[:12],
        name=name,
        institution_id=institution_id,
        role=role.value if isinstance(role, UserRole) else str(role),
        permissions=permissions or [],
        is_active=True,
        rate_limit_rpm=rate_limit_rpm,
        expires_at=expires_at,
    )
    return raw_key, api_key_obj


api_key_header_scheme = APIKeyHeader(name="X-API-Key", auto_error=False)
bearer_scheme = HTTPBearer(auto_error=False)


async def resolve_auth_context(
    x_api_key: Optional[str],
    bearer_creds: Optional[HTTPAuthorizationCredentials],
    session: AsyncSession,
) -> AuthContext:
    """
    Resolves client identity from X-API-Key or Bearer token.
    Falls back cleanly to PUBLIC_USER if unauthenticated.
    """
    raw_token = None
    if x_api_key:
        raw_token = x_api_key.strip()
    elif bearer_creds and bearer_creds.credentials:
        raw_token = bearer_creds.credentials.strip()

    if not raw_token:
        return AuthContext(role=UserRole.PUBLIC_USER, is_authenticated=False)

    token_hash = hash_api_key(raw_token)
    stmt = select(ApiKey).where(
        ApiKey.key_hash == token_hash,
        ApiKey.is_active == True,
    )
    key_row = (await session.execute(stmt)).scalar_one_or_none()

    if not key_row:
        # Invalid key provided
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or revoked API credentials.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Check expiration
    if key_row.expires_at and key_row.expires_at <= datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key has expired.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Update last_used_at timestamp
    try:
        key_row.last_used_at = datetime.utcnow()
        await session.commit()
    except Exception:
        pass

    try:
        role_enum = UserRole(key_row.role)
    except ValueError:
        role_enum = UserRole.RESEARCHER

    return AuthContext(
        api_key_id=key_row.id,
        institution_id=key_row.institution_id,
        role=role_enum,
        permissions=list(key_row.permissions or []),
        is_authenticated=True,
        name=key_row.name,
    )
