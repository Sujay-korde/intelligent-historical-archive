import pytest
from ingestion.canonical.validator import CanonicalMetadataValidator, MetadataValidationError
from ingestion.canonical.normalizer import CanonicalMetadataNormalizer
from ingestion.canonical.exporters import CanonicalMetadataExporter
from ingestion.models.canonical import CanonicalArchiveRecord, CreatorItem, MediaAsset


def test_validator_valid_entry():
    data = {
        "title": "Ancient Sanskrit Rigveda Manuscript",
        "source_id": "rigveda_001",
        "record_type": "manuscript",
        "access_level": "RESTRICTED",
        "verification_status": "UNVERIFIED",
        "checksum_sha256": "a" * 64,
        "date_start": "1800",
        "date_end": "1850",
    }
    errors = CanonicalMetadataValidator.validate_raw_manifest_entry(data)
    assert len(errors) == 0


def test_validator_rejects_invalid_inputs():
    data = {
        "title": "A",  # too short (< 3)
        "source_id": "",  # missing
        "record_type": "invalid_type",
        "access_level": "UNKNOWN_LEVEL",
        "checksum_sha256": "12345",  # not 64 chars
        "date_start": "invalid-date",
    }
    errors = CanonicalMetadataValidator.validate_raw_manifest_entry(data)
    assert len(errors) >= 5
    assert any("title" in e.lower() for e in errors)
    assert any("source_id" in e.lower() for e in errors)
    assert any("record_type" in e.lower() for e in errors)
    assert any("access_level" in e.lower() for e in errors)
    assert any("checksum_sha256" in e.lower() for e in errors)


def test_normalizer_date_parsing():
    # Circa
    d, s, e, circa = CanonicalMetadataNormalizer.normalize_date("circa 1920")
    assert circa is True
    assert s == "1920"
    assert e == "1920"

    # Range
    d, s, e, circa = CanonicalMetadataNormalizer.normalize_date("1850 - 1860")
    assert circa is False
    assert s == "1850"
    assert e == "1860"

    # Century
    d, s, e, circa = CanonicalMetadataNormalizer.normalize_date("19th century")
    assert s == "1801"
    assert e == "1900"

    # Textual month
    d, s, e, circa = CanonicalMetadataNormalizer.normalize_date("August 15, 1947")
    assert s == "1947-08-15"

    # BCE
    d, s, e, circa = CanonicalMetadataNormalizer.normalize_date("300 BCE")
    assert s == "-0300"


def test_normalizer_creators_and_language():
    creator_str = "Tagore, Rabindranath; Bose, Jagadish Chandra"
    primary, items = CanonicalMetadataNormalizer.normalize_creators(creator_str)
    assert primary == "Tagore, Rabindranath"
    assert len(items) == 2
    assert items[1].name == "Bose, Jagadish Chandra"

    # Language mapping
    display, code = CanonicalMetadataNormalizer.normalize_language("sa")
    assert display == "Sanskrit"
    assert code == "san"

    display, code = CanonicalMetadataNormalizer.normalize_language("Tamil")
    assert display == "Tamil"
    assert code == "tam"


def test_normalizer_strict_rights_governance():
    # NEVER default unknown rights or access classifications to public
    rights = CanonicalMetadataNormalizer.normalize_rights(
        access_level=None,
        license_code=None,
        rights_statement=None,
        verification_status=None,
    )
    assert rights["access_level"] == "RESTRICTED"
    assert rights["license"] == "RESTRICTED_RIGHTS_RESERVED"
    assert rights["verification_status"] == "UNVERIFIED"

    # Even if empty strings are passed
    rights_empty = CanonicalMetadataNormalizer.normalize_rights("", "", "", "")
    assert rights_empty["access_level"] == "RESTRICTED"
    assert rights_empty["license"] == "RESTRICTED_RIGHTS_RESERVED"
    assert rights_empty["verification_status"] == "UNVERIFIED"


def test_exporter_dublin_core_and_mods():
    record = CanonicalArchiveRecord(
        source="museum_deposit",
        source_id="item_42",
        external_ids={"DOI": "10.1234/arch.42"},
        title="Chola Bronze Nataraja",
        description="Sculpture of Dancing Shiva from the Chola Dynasty.",
        creator="Unknown Chola Sculptor",
        creators=[CreatorItem(name="Unknown Chola Sculptor", role="artist")],
        date="11th Century",
        date_start="1001",
        date_end="1100",
        location="Thanjavur, Tamil Nadu",
        language="Tamil",
        record_type="sculpture",
        media_type="image",
        subjects=["Chola Art", "Bronze", "Shiva"],
        access_level="RESTRICTED",
        license="CC-BY-NC-ND-4.0",
        verification_status="VERIFIED",
    )

    # 1. Dublin Core Dict
    dc = CanonicalMetadataExporter.to_dublin_core_dict(record)
    assert dc["title"] == "Chola Bronze Nataraja"
    assert "Chola Art" in dc["subject"]
    assert dc["coverage"] == "Thanjavur, Tamil Nadu"
    assert "CC-BY-NC-ND-4.0" in dc["rights"]

    # 2. Dublin Core XML
    xml = CanonicalMetadataExporter.to_dublin_core_xml(record)
    assert "<dc:title>Chola Bronze Nataraja</dc:title>" in xml
    assert "<oai_dc:dc" in xml

    # 3. MODS Dict
    mods = CanonicalMetadataExporter.to_mods_dict(record)
    assert mods["mods"]["titleInfo"]["title"] == "Chola Bronze Nataraja"
    assert mods["mods"]["originInfo"]["dateCreated"]["value"] == "1001"
    assert mods["mods"]["accessCondition"][0]["value"] == "RESTRICTED"

    # 4. Europeana EDM Dict
    edm = CanonicalMetadataExporter.to_edm_dict(record)
    assert edm["edm:ProvidedCHO"]["dc:title"] == "Chola Bronze Nataraja"
    assert edm["ore:Aggregation"]["edm:accessLevel"] == "RESTRICTED"
