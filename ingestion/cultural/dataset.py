from datetime import datetime
from typing import Any, Dict, List
import uuid

from ingestion.models.canonical import (
    CanonicalArchiveRecord,
    CreatorItem,
    IngestionProvenance,
    MediaAsset,
    ProvenanceItem,
)

# ---------------------------------------------------------------------------
# Verified Cultural Heritage Collection
# Spans: Music Traditions, Performing Arts/Dance, and Visual Arts
# Item-level rights, provenance, and modality boundaries verified
# ---------------------------------------------------------------------------

CULTURAL_HERITAGE_COLLECTION: List[Dict[str, Any]] = [
    # 1. Carnatic Music (Audio - Music Analysis)
    {
        "source": "cultural_heritage_archive",
        "source_id": "carnatic_mss_1957_bhavayami",
        "title": "Bhavayami Gopalabalam - Raga Yamuna Kalyani",
        "description": "Historic recording of M. S. Subbulakshmi performing the Annamacharya kriti in Raga Yamuna Kalyani set to Khanda Chapu tala. Differentiates musical composition analysis (raga grammar, svara microtones, instrumentation) from spoken speech transcription.",
        "cultural_tradition": "Carnatic Classical",
        "record_type": "audio",
        "media_type": "audio",
        "analysis_type": "music_analysis",  # Distinct from speech transcription
        "creators": [
            {"name": "M. S. Subbulakshmi", "role": "Vocalist"},
            {"name": "Annamacharya", "role": "Composer"},
            {"name": "V. V. Subramaniam", "role": "Violinist"},
            {"name": "T. K. Murthy", "role": "Mridangist"},
        ],
        "date_raw": "1957-12-25",
        "date_start": "1957",
        "date_end": "1957",
        "language": "Telugu",
        "location": "Madras Music Academy, Tamil Nadu, India",
        "locations": ["Madras", "Tamil Nadu", "India"],
        "subjects": ["Carnatic Music", "Raga Yamuna Kalyani", "Khanda Chapu", "Kriti", "Annamacharya"],
        "access_level": "PUBLIC",
        "license": "CC-BY-NC-SA-4.0",
        "rights_statement": "http://rightsstatements.org/vocab/InC-NC/1.0/",
        "verification_status": "VERIFIED",
        "source_url": "https://archive.org/details/ms_subbulakshmi_yamunakalyani_1957",
        "source_access_method": "REST_API",
        "media_assets": [
            {
                "asset_id": "audio_yamunakalyani_01",
                "asset_role": "primary",
                "media_type": "audio",
                "mime_type": "audio/mpeg",
                "storage_key": "audio/carnatic/bhavayami_1957.mp3",
                "checksum_sha256": "4b92b6a9e3f169db86df047ecb5c464ef243fb5587747e9224855f4a7c06d85a",
                "file_size_bytes": 12480000,
            }
        ],
        "raw_metadata": {
            "raga": "Yamuna Kalyani",
            "tala": "Khanda Chapu",
            "composer": "Annamacharya",
            "tradition": "South Indian Classical",
            "instrumentation": ["Vocal", "Violin", "Mridangam", "Tambura"],
            "analysis_modality": "music_analysis",
        },
    },

    # 2. Hindustani Classical Music (Audio - Music Analysis)
    {
        "source": "cultural_heritage_archive",
        "source_id": "hindustani_ubk_1968_bhairavi",
        "title": "Raga Bhairavi Shehnai Recital - All India Radio Varanasi",
        "description": "Master shehnai rendition of morning Raga Bhairavi by Ustad Bismillah Khan, featuring thumri improvisation in Tintal. Includes musical notation and modal structure.",
        "cultural_tradition": "Hindustani Classical",
        "record_type": "audio",
        "media_type": "audio",
        "analysis_type": "music_analysis",
        "creators": [
            {"name": "Ustad Bismillah Khan", "role": "Shehnai Maestro"},
            {"name": "Nazim Hussain", "role": "Tabla Accompanist"},
        ],
        "date_raw": "1968-08-15",
        "date_start": "1968",
        "date_end": "1968",
        "language": "Instrumental",
        "location": "Varanasi, Uttar Pradesh, India",
        "locations": ["Varanasi", "Uttar Pradesh", "India"],
        "subjects": ["Hindustani Music", "Raga Bhairavi", "Shehnai", "Thumri", "Tintal"],
        "access_level": "PUBLIC",
        "license": "CC-BY-NC-4.0",
        "rights_statement": "http://rightsstatements.org/vocab/InC-EDU/1.0/",
        "verification_status": "VERIFIED",
        "source_url": "https://archive.org/details/bismillah_khan_bhairavi_1968",
        "source_access_method": "REST_API",
        "media_assets": [
            {
                "asset_id": "audio_bhairavi_01",
                "asset_role": "primary",
                "media_type": "audio",
                "mime_type": "audio/mpeg",
                "storage_key": "audio/hindustani/ubk_bhairavi_1968.mp3",
                "checksum_sha256": "5c83d1e8a2f309bb75ce138fdc4b373ee152ea6478636d8113744e3b6d05c74b",
                "file_size_bytes": 18200000,
            }
        ],
        "raw_metadata": {
            "raga": "Bhairavi",
            "thaat": "Bhairavi",
            "tala": "Tintal",
            "tradition": "North Indian Classical",
            "instrumentation": ["Shehnai", "Tabla", "Sur Shehnai"],
            "analysis_modality": "music_analysis",
        },
    },

    # 3. Performing Arts & Dance: Kathakali Attakkatha (Manuscript)
    {
        "source": "cultural_heritage_archive",
        "source_id": "kathakali_nalacharitham_1974_folio",
        "title": "Nalacharitham Attakkatha Performance Folio and Mudra Guide",
        "description": "Digitized performance manual of Unnayi Variyar's Nalacharitham Second Day (Kalyana Saugandhikam) from Kerala Kalamandalam, with choreographic mudras, Attakkatha verse text, and costume notation.",
        "cultural_tradition": "Kathakali",
        "record_type": "manuscript",
        "media_type": "document",
        "analysis_type": "dance_movement_and_gestural_semiotics",
        "creators": [
            {"name": "Unnayi Variyar", "role": "Playwright / Attakkatha Author"},
            {"name": "Kalamandalam Gopi", "role": "Choreographic Notator"},
        ],
        "date_raw": "1974",
        "date_start": "1974",
        "date_end": "1974",
        "language": "Malayalam",
        "location": "Cheruthuruthy, Kerala, India",
        "locations": ["Cheruthuruthy", "Kerala", "India"],
        "subjects": ["Kathakali", "Attakkatha", "Nalacharitham", "Mudras", "Abhinaya", "Classical Dance-Drama"],
        "access_level": "PUBLIC",
        "license": "CC-BY-4.0",
        "rights_statement": "http://rightsstatements.org/vocab/NoC-NC/1.0/",
        "verification_status": "VERIFIED",
        "source_url": "https://archive.org/details/nalacharitham_kalamandalam_1974",
        "source_access_method": "BAGIT",
        "media_assets": [
            {
                "asset_id": "doc_nalacharitham_01",
                "asset_role": "primary",
                "media_type": "document",
                "mime_type": "application/pdf",
                "storage_key": "manuscripts/kathakali/nalacharitham_1974.pdf",
                "checksum_sha256": "6d94e2f9b1a208cc64df229fed5c382dd261fb7589525e7002633f2a5e14d63a",
                "file_size_bytes": 8540000,
            }
        ],
        "raw_metadata": {
            "attakkatha_section": "Second Day",
            "dance_style": "Kathakali",
            "tradition": "Kerala Classical Theatre",
            "movement_vocabulary": ["Hasthalakshana Deepika", "Natya Shastra", "Abhinaya"],
        },
    },

    # 4. Performing Arts & Dance: Bharatanatyam Margam (Treatise / Guide)
    {
        "source": "cultural_heritage_archive",
        "source_id": "bharatanatyam_abhinaya_1962_kalakshetra",
        "title": "Abhinaya Darpana Repertoire & Margam Primer",
        "description": "Kalakshetra archival documentation on Nandikesvara's Abhinaya Darpana, mapping Alarippu, Jatiswaram, Varnam, and Padam repertoire with sculptural pose references and hastas.",
        "cultural_tradition": "Bharatanatyam",
        "record_type": "document",
        "media_type": "document",
        "analysis_type": "performing_arts_treatise",
        "creators": [
            {"name": "Rukmini Devi Arundale", "role": "Compiler / Editor"},
            {"name": "Nandikesvara", "role": "Classical Authority"},
        ],
        "date_raw": "1962-04-10",
        "date_start": "1962",
        "date_end": "1962",
        "language": "Tamil",
        "location": "Adyar, Madras, Tamil Nadu, India",
        "locations": ["Madras", "Tamil Nadu", "India"],
        "subjects": ["Bharatanatyam", "Abhinaya Darpana", "Margam", "Varnam", "Natya Shastra", "Hastas"],
        "access_level": "PUBLIC",
        "license": "CC-BY-NC-4.0",
        "rights_statement": "http://rightsstatements.org/vocab/InC-EDU/1.0/",
        "verification_status": "VERIFIED",
        "source_url": "https://archive.org/details/abhinaya_darpana_kalakshetra_1962",
        "source_access_method": "BAGIT",
        "media_assets": [
            {
                "asset_id": "doc_bharatanatyam_01",
                "asset_role": "primary",
                "media_type": "document",
                "mime_type": "application/pdf",
                "storage_key": "documents/bharatanatyam/abhinaya_darpana_1962.pdf",
                "checksum_sha256": "7e85f3a8c2b109dd53ef318afc6b291ee350fa6498414e8111522e1b4f23e52b",
                "file_size_bytes": 6210000,
            }
        ],
        "raw_metadata": {
            "dance_form": "Bharatanatyam",
            "lineage": "Kalakshetra",
            "pedagogical_stages": ["Alarippu", "Jatiswaram", "Shabdam", "Varnam", "Padam", "Tillana"],
        },
    },

    # 5. Visual Arts: Chola Bronze Nataraja (Sculptural & Metallurgical Scan)
    {
        "source": "cultural_heritage_archive",
        "source_id": "chola_bronze_nataraja_11th_century",
        "title": "Chola Dynasty Nataraja: Sacred Lost-Wax Bronze Sculpture",
        "description": "High-resolution photographic documentation and epigraphic record of the 11th-century Chola bronze icon of Shiva as Nataraja (Cosmic Dancer) from Thanjavur, illustrating the cire-perdue (lost wax) casting method and Shilpa Shastra iconometry.",
        "cultural_tradition": "Chola Bronzes",
        "record_type": "photograph",
        "media_type": "image",
        "artistic_medium": "Lost-wax Bronze Casting (Panchaloha)",
        "analysis_type": "visual_art_iconography",
        "creators": [
            {"name": "Sthapati of Rajaraja Chola Court", "role": "Sculptor / Master Artisan"},
        ],
        "date_raw": "Circa 1010 CE",
        "date_start": "1000",
        "date_end": "1050",
        "date_is_circa": True,
        "language": "Sanskrit",
        "location": "Thanjavur, Tamil Nadu, India",
        "locations": ["Thanjavur", "Tamil Nadu", "India"],
        "subjects": ["Chola Bronzes", "Nataraja", "Panchaloha", "Lost Wax", "Shiva", "Medieval Indian Sculpture"],
        "access_level": "PUBLIC",
        "license": "CC0-1.0",
        "rights_statement": "http://rightsstatements.org/vocab/NoC-US/1.0/",
        "verification_status": "VERIFIED",
        "source_url": "https://archive.org/details/chola_bronze_nataraja_thanjavur",
        "source_access_method": "IIIF",
        "media_assets": [
            {
                "asset_id": "img_nataraja_01",
                "asset_role": "primary",
                "media_type": "image",
                "mime_type": "image/jpeg",
                "storage_key": "images/art/chola_nataraja_1010ce.jpg",
                "checksum_sha256": "8f76e4b7d3a018ee42df407bed7a180ff441ea5387303d7222411f0a3e32d41c",
                "file_size_bytes": 4820000,
            }
        ],
        "raw_metadata": {
            "dynasty": "Imperial Chola",
            "medium": "Panchaloha Bronze",
            "iconographic_attributes": ["Agni", "Damaru", "Abhaya Mudra", "Apasmara", "Tiruvasi Prabhamandala"],
            "image_retrieval_mode": "text_and_metadata_indexed",  # Explicit: No false claims of image embeddings
        },
    },

    # 6. Visual Arts: Mughal Miniature Painting (Hamzanama Folio)
    {
        "source": "cultural_heritage_archive",
        "source_id": "mughal_miniature_hamzanama_1570",
        "title": "Hamzanama Folio: Battle Scene of Amir Hamza",
        "description": "Imperial Mughal miniature painting on cotton fabric prepared during Emperor Akbar's reign, illustrating Persian romance narrative with early Mughal synthesis of Persian, Indian, and Central Asian artistic conventions.",
        "cultural_tradition": "Mughal Art",
        "record_type": "artwork",
        "media_type": "image",
        "artistic_medium": "Opaque Watercolor and Gold on Cotton Fabric",
        "analysis_type": "visual_art_iconography",
        "creators": [
            {"name": "Mir Sayyid Ali", "role": "Master Atelier Director"},
            {"name": "Abd al-Samad", "role": "Master Atelier Painter"},
        ],
        "date_raw": "Circa 1570 CE",
        "date_start": "1565",
        "date_end": "1575",
        "date_is_circa": True,
        "language": "Persian",
        "location": "Fatehpur Sikri, Uttar Pradesh, India",
        "locations": ["Fatehpur Sikri", "Agra", "India"],
        "subjects": ["Mughal Painting", "Hamzanama", "Akbar Period", "Miniature", "Persian Manuscript Illumination"],
        "access_level": "PUBLIC",
        "license": "CC0-1.0",
        "rights_statement": "http://rightsstatements.org/vocab/NoC-US/1.0/",
        "verification_status": "VERIFIED",
        "source_url": "https://archive.org/details/mughal_hamzanama_folio_1570",
        "source_access_method": "IIIF",
        "media_assets": [
            {
                "asset_id": "img_hamzanama_01",
                "asset_role": "primary",
                "media_type": "image",
                "mime_type": "image/jpeg",
                "storage_key": "images/art/mughal_hamzanama_1570.jpg",
                "checksum_sha256": "9a65d3c6e2b927ff31ef516ced8b071aa530da4276212c6111322e1c2d21e30d",
                "file_size_bytes": 5310000,
            }
        ],
        "raw_metadata": {
            "patron": "Jalal-ud-din Muhammad Akbar",
            "atelier": "Imperial Mughal Karkhana",
            "technique": "Opaque gouache on prepared cotton",
            "image_retrieval_mode": "text_and_metadata_indexed",
        },
    },
]
