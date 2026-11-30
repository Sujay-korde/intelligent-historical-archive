import uuid
import pytest
from httpx import AsyncClient

from backend.app.core.security import (
    AccessLevel,
    AuthContext,
    UserRole,
    VerificationStatus,
    generate_api_key,
    hash_api_key,
)
from backend.app.models.auth import ApiKey
from backend.app.models.institution import Institution
from backend.app.models.document import Document
from backend.app.models.media_asset import DocumentMediaAsset
from backend.app.models.metadata import DocumentMetadata


def test_api_key_hashing_and_auth_context():
    inst_id = uuid.uuid4()
    other_inst = uuid.uuid4()

    raw_key, key_obj = generate_api_key(
        name="Test Ingestion Key",
        institution_id=inst_id,
        role=UserRole.INSTITUTION_ADMIN,
    )
    assert raw_key.startswith("ika_live_")
    assert key_obj.key_prefix == "ika_live_"
    assert hash_api_key(raw_key) == key_obj.key_hash

    # Tenant Auth Context
    tenant_auth = AuthContext(
        is_authenticated=True,
        institution_id=inst_id,
        role=UserRole.INSTITUTION_ADMIN,
    )
    assert tenant_auth.can_access_institution(inst_id) is True
    assert tenant_auth.can_access_institution(other_inst) is False
    assert tenant_auth.can_access_document(inst_id, AccessLevel.RESTRICTED) is True
    assert tenant_auth.can_access_document(other_inst, AccessLevel.RESTRICTED) is False
    assert tenant_auth.can_access_document(other_inst, AccessLevel.PUBLIC) is True

    # Superadmin Context
    super_auth = AuthContext(
        is_authenticated=True,
        institution_id=None,
        role=UserRole.SUPERADMIN,
    )
    assert super_auth.can_access_institution(other_inst) is True
    assert super_auth.can_access_document(other_inst, AccessLevel.CONFIDENTIAL) is True

    # Anonymous Context
    anon_auth = AuthContext(
        is_authenticated=False,
        institution_id=None,
        role=UserRole.PUBLIC_USER,
    )
    assert anon_auth.can_access_document(inst_id, AccessLevel.RESTRICTED) is False
    assert anon_auth.can_access_document(inst_id, AccessLevel.PUBLIC) is True


@pytest.mark.asyncio
async def test_tenant_api_flow(async_client: AsyncClient, async_test_db):
    # Seed Superadmin API key
    super_raw_key, super_key_model = generate_api_key(
        name="Platform Superadmin Key",
        institution_id=None,
        role=UserRole.SUPERADMIN,
        permissions=["*"],
    )
    async_test_db.add(super_key_model)
    await async_test_db.commit()

    super_headers = {"X-API-Key": super_raw_key}

    # 1. Register Institution A as Superadmin
    inst_a_res = await async_client.post(
        "/api/v1/institutions",
        headers=super_headers,
        json={
            "name": "Saraswathi Mahal Library",
            "slug": "saraswathi-mahal",
            "institution_type": "ARCHIVE",
            "contact_email": "director@saraswathimahal.gov.in",
        },
    )
    assert inst_a_res.status_code == 201
    inst_a = inst_a_res.json()
    inst_a_id = uuid.UUID(inst_a["id"])

    # 2. Register Institution B as Superadmin
    inst_b_res = await async_client.post(
        "/api/v1/institutions",
        headers=super_headers,
        json={
            "name": "Kolkata Asiatic Society",
            "slug": "asiatic-society",
            "institution_type": "UNIVERSITY",
            "contact_email": "curator@asiaticsociety.org",
        },
    )
    assert inst_b_res.status_code == 201
    inst_b = inst_b_res.json()
    inst_b_id = uuid.UUID(inst_b["id"])

    # 3. Create API Key for Institution A
    key_a_res = await async_client.post(
        f"/api/v1/institutions/{inst_a_id}/api-keys",
        headers=super_headers,
        json={"name": "Ingestion Daemon A", "role": "INSTITUTION_ADMIN"},
    )
    assert key_a_res.status_code == 201
    api_key_a = key_a_res.json()["raw_api_key"]

    # 4. Create API Key for Institution B
    key_b_res = await async_client.post(
        f"/api/v1/institutions/{inst_b_id}/api-keys",
        headers=super_headers,
        json={"name": "Ingestion Daemon B", "role": "INSTITUTION_ADMIN"},
    )
    assert key_b_res.status_code == 201
    api_key_b = key_b_res.json()["raw_api_key"]

    # 5. Create RESTRICTED Document belonging to Institution A directly in DB
    doc_a_id = uuid.uuid4()
    doc_a = Document(
        id=doc_a_id,
        institution_id=inst_a_id,
        title="Tanjore Royal Palm Leaf Manuscript No. 402",
        source="institution_deposit",
        source_id="sml_ms_402",
        record_type="manuscript",
        status="READY",
        access_level="RESTRICTED",
        license="RESTRICTED_RIGHTS_RESERVED",
        verification_status="VERIFIED",
    )
    asset_402 = DocumentMediaAsset(
        id=uuid.uuid4(),
        document_id=doc_a_id,
        asset_role="primary",
        media_type="manuscript",
        mime_type="application/pdf",
        storage_key="manuscripts/sml_ms_402.pdf",
    )
    doc_a.media_assets.append(asset_402)
    async_test_db.add(doc_a)
    await async_test_db.commit()

    # 6. Institution A retrieves its own document -> 200 OK
    res_a = await async_client.get(
        f"/api/v1/documents/{doc_a_id}",
        headers={"X-API-Key": api_key_a},
    )
    assert res_a.status_code == 200
    assert res_a.json()["id"] == str(doc_a_id)

    # 7. Institution B attempts to retrieve Institution A's RESTRICTED document -> 403 Forbidden
    res_b = await async_client.get(
        f"/api/v1/documents/{doc_a_id}",
        headers={"X-API-Key": api_key_b},
    )
    assert res_b.status_code == 403
    assert "forbidden" in res_b.json()["detail"].lower() or "restricted" in res_b.json()["detail"].lower()

    # 8. Anonymous access to RESTRICTED document -> 401 Unauthorized or 403 Forbidden
    res_anon = await async_client.get(f"/api/v1/documents/{doc_a_id}")
    assert res_anon.status_code in [401, 403]

    # 9. Media streaming protection:
    # Attempting to stream media for Institution A's document using Institution B's key -> 403 Forbidden
    media_b = await async_client.get(
        "/api/v1/media/manuscripts/sml_ms_402.pdf",
        headers={"X-API-Key": api_key_b},
    )
    assert media_b.status_code == 403
