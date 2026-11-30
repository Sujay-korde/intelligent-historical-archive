import xml.etree.ElementTree as ET
from typing import Any, Dict, List, Optional, Union
from xml.dom import minidom

from ingestion.models.canonical import CanonicalArchiveRecord


class CanonicalMetadataExporter:
    """
    Exports CanonicalArchiveRecord into internationally recognized archival standards:
    1. Dublin Core (DCMI 15 elements, XML and JSON)
    2. MODS (Metadata Object Description Schema, Library of Congress)
    3. EDM (Europeana Data Model)
    """

    @classmethod
    def to_dublin_core_dict(cls, record: CanonicalArchiveRecord) -> Dict[str, Any]:
        """
        Converts canonical record to Dublin Core Simple (DCMI 15 elements) dictionary format.
        """
        creators = [c.name for c in record.creators] if record.creators else ([record.creator] if record.creator else [])
        coverage_parts = [p for p in [record.location, record.geographical_region, record.cultural_tradition] if p]

        return {
            "title": record.title,
            "creator": creators,
            "subject": record.subjects,
            "description": record.description,
            "publisher": str(record.institution_id or record.source),
            "contributor": [c.name for c in record.creators if c.role != "creator"],
            "date": record.date or record.date_start or record.date_raw,
            "type": record.record_type,
            "format": record.media_type,
            "identifier": [record.source_id] + list(record.external_ids.values()),
            "source": record.source_url or record.source,
            "language": record.language,
            "relation": [str(record.batch_id)] if record.batch_id else [],
            "coverage": "; ".join(coverage_parts) if coverage_parts else None,
            "rights": record.rights_statement or record.license or "All rights reserved (RESTRICTED).",
        }

    @classmethod
    def to_dublin_core_xml(cls, record: CanonicalArchiveRecord) -> str:
        """
        Serializes record to Dublin Core OAI-PMH compliant XML (<oai_dc:dc>).
        """
        dc_data = cls.to_dublin_core_dict(record)
        root = ET.Element(
            "oai_dc:dc",
            {
                "xmlns:oai_dc": "http://www.openarchives.org/OAI/2.0/oai_dc/",
                "xmlns:dc": "http://purl.org/dc/elements/1.1/",
                "xmlns:xsi": "http://www.w3.org/2001/XMLSchema-instance",
                "xsi:schemaLocation": "http://www.openarchives.org/OAI/2.0/oai_dc/ http://www.openarchives.org/OAI/2.0/oai_dc.xsd",
            },
        )

        def add_element(tag: str, val: Any):
            if val is None:
                return
            if isinstance(val, list):
                for item in val:
                    if item:
                        sub = ET.SubElement(root, f"dc:{tag}")
                        sub.text = str(item)
            elif str(val).strip():
                sub = ET.SubElement(root, f"dc:{tag}")
                sub.text = str(val)

        add_element("title", dc_data["title"])
        add_element("creator", dc_data["creator"])
        add_element("subject", dc_data["subject"])
        add_element("description", dc_data["description"])
        add_element("publisher", dc_data["publisher"])
        add_element("contributor", dc_data["contributor"])
        add_element("date", dc_data["date"])
        add_element("type", dc_data["type"])
        add_element("format", dc_data["format"])
        add_element("identifier", dc_data["identifier"])
        add_element("source", dc_data["source"])
        add_element("language", dc_data["language"])
        add_element("relation", dc_data["relation"])
        add_element("coverage", dc_data["coverage"])
        add_element("rights", dc_data["rights"])

        rough_string = ET.tostring(root, encoding="utf-8")
        parsed = minidom.parseString(rough_string)
        return parsed.toprettyxml(indent="  ")

    @classmethod
    def to_mods_dict(cls, record: CanonicalArchiveRecord) -> Dict[str, Any]:
        """
        Serializes record into Library of Congress MODS (Metadata Object Description Schema) 3.7 representation.
        """
        names = []
        for c in record.creators:
            names.append({
                "namePart": c.name,
                "role": {"roleTerm": {"value": c.role, "type": "text"}},
                "authorityURI": c.authority_id,
            })
        if not names and record.creator:
            names.append({"namePart": record.creator, "role": {"roleTerm": {"value": "creator", "type": "text"}}})

        origin_info: Dict[str, Any] = {}
        if record.date_start:
            origin_info["dateCreated"] = {"value": record.date_start, "encoding": "iso8601"}
        if record.date:
            origin_info["dateIssued"] = {"value": record.date, "isCirca": record.date_is_circa}

        subjects = []
        for s in record.subjects:
            subjects.append({"topic": s})
        if record.location or record.geographical_region:
            subjects.append({"geographic": record.location or record.geographical_region})

        return {
            "mods": {
                "version": "3.7",
                "titleInfo": {"title": record.title},
                "name": names,
                "typeOfResource": record.record_type,
                "originInfo": origin_info,
                "language": {"languageTerm": {"value": record.language, "type": "text"}},
                "physicalDescription": {
                    "internetMediaType": record.media_type,
                },
                "abstract": record.description,
                "subject": subjects,
                "identifier": [{"type": "source_id", "value": record.source_id}]
                + [{"type": k.lower(), "value": v} for k, v in record.external_ids.items()],
                "accessCondition": [
                    {"type": "restrictionOnAccess", "value": record.access_level},
                    {"type": "useAndReproduction", "value": record.license},
                    {"type": "rightsStatement", "value": record.rights_statement},
                ],
                "recordInfo": {
                    "recordIdentifier": record.source_id,
                    "recordContentSource": record.source,
                    "verificationStatus": record.verification_status,
                },
            }
        }

    @classmethod
    def to_edm_dict(cls, record: CanonicalArchiveRecord) -> Dict[str, Any]:
        """
        Serializes record into Europeana Data Model (EDM) format for cultural heritage.
        """
        return {
            "edm:ProvidedCHO": {
                "dc:title": record.title,
                "dc:description": record.description,
                "dc:creator": [c.name for c in record.creators] if record.creators else [record.creator],
                "dc:date": record.date or record.date_start,
                "dc:type": record.record_type,
                "dc:subject": record.subjects,
                "edm:type": record.media_type.upper() if record.media_type else "TEXT",
            },
            "ore:Aggregation": {
                "edm:dataProvider": str(record.institution_id or record.source),
                "edm:rights": record.rights_statement or record.license,
                "edm:isShownAt": record.source_url,
                "edm:isShownBy": record.media_url,
                "edm:accessLevel": record.access_level,
            },
        }
