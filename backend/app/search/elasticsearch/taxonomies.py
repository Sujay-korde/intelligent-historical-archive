from typing import Any, Dict, List, Set

# Cultural Heritage Taxonomies & Curated Synonyms
# Rule: Do not merge culturally distinct concepts through careless synonyms.
# For example: Carnatic Music is distinct from Hindustani Music;
# Kathakali is distinct from Bharatanatyam;
# Tanjore painting is distinct from Mughal miniatures.

CULTURAL_TAXONOMIES: Dict[str, Dict[str, Any]] = {
    "music_traditions": {
        "carnatic": {
            "canonical_name": "Carnatic Classical Music",
            "aliases": ["karnatak", "south indian classical music", "carnatic"],
            "key_instruments": ["veena", "mridangam", "ghatam", "kanjira"],
            "geographical_origin": "South India",
        },
        "hindustani": {
            "canonical_name": "Hindustani Classical Music",
            "aliases": ["north indian classical music", "hindustani"],
            "key_instruments": ["sitar", "sarod", "tabla", "shehnai", "sarangi"],
            "geographical_origin": "North India",
        },
    },
    "dance_traditions": {
        "bharatanatyam": {
            "canonical_name": "Bharatanatyam",
            "aliases": ["bharathanatyam", "sadir", "dasi attam"],
            "state_of_origin": "Tamil Nadu",
        },
        "kathakali": {
            "canonical_name": "Kathakali",
            "aliases": ["ramanattam", "krishnanattam", "kathakali dance drama"],
            "state_of_origin": "Kerala",
        },
        "kathak": {
            "canonical_name": "Kathak",
            "aliases": ["kathaka", "lucknow gharana dance", "jaipur gharana dance"],
            "state_of_origin": "Uttar Pradesh",
        },
        "odissi": {
            "canonical_name": "Odissi",
            "aliases": ["orissi", "odisi"],
            "state_of_origin": "Odisha",
        },
        "kuchipudi": {
            "canonical_name": "Kuchipudi",
            "aliases": ["koochipudi"],
            "state_of_origin": "Andhra Pradesh",
        },
        "manipuri": {
            "canonical_name": "Manipuri",
            "aliases": ["jagoi", "raslila dance"],
            "state_of_origin": "Manipur",
        },
        "mohiniyattam": {
            "canonical_name": "Mohiniyattam",
            "aliases": ["mohiniattam"],
            "state_of_origin": "Kerala",
        },
    },
    "artistic_traditions": {
        "chola_bronzes": {
            "canonical_name": "Chola Bronze Sculpture",
            "aliases": ["chola bronzes", "lost-wax bronze chola", "nataraja bronze"],
            "period": "9th - 13th Century CE",
        },
        "tanjore_painting": {
            "canonical_name": "Thanjavur Painting",
            "aliases": ["tanjore painting", "thanjavur art", "gold foil painting"],
            "period": "16th - 19th Century CE",
        },
        "mughal_miniature": {
            "canonical_name": "Mughal Miniature Painting",
            "aliases": ["mughal paintings", "karkhana miniature", "court painting"],
            "period": "16th - 18th Century CE",
        },
        "pahari_painting": {
            "canonical_name": "Pahari Miniature Painting",
            "aliases": ["kangra painting", "basohli painting", "pahari art"],
            "period": "17th - 19th Century CE",
        },
        "madhubani": {
            "canonical_name": "Madhubani Painting",
            "aliases": ["mithila painting", "madhubani art"],
            "region": "Mithila, Bihar",
        },
    },
}


def get_curated_aliases_for_term(term: str) -> List[str]:
    """
    Returns curated aliases for a cultural heritage term without cross-contaminating
    distinct cultural concepts.
    """
    term_lower = term.strip().lower()
    for category, concepts in CULTURAL_TAXONOMIES.items():
        for concept_key, concept_info in concepts.items():
            canonical = concept_info.get("canonical_name", "").lower()
            aliases = [a.lower() for a in concept_info.get("aliases", [])]
            if term_lower == concept_key or term_lower == canonical or term_lower in aliases:
                return [concept_info["canonical_name"]] + concept_info.get("aliases", [])
    return [term]
