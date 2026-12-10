"""Policy diritti D01-D: fail-closed; US PD != IT/UE automatico."""
from __future__ import annotations

from typing import Dict

# Decisioni documentate (non legali certificati): basi pubbliche morte+70 IT/UE.
# Tagore d.1941 -> PD IT dal 01/01/2012; Gibran d.1931 -> PD IT dal 01/01/2002.
# Legge d.1897 -> traduzione PD; Laozi antico PD; Sujato Bilara CC0 (LICENSE.md).
# OpenZen: per-testo; PD-old per testimoni cinesi dichiarati.

RIGHTS: Dict[str, dict] = {
    "pg_tagore_stray_birds_6524": {
        "rights_status": "ADMISSIBLE",
        "original_language": "en",
        "text_nature": "ORIGINAL_ENGLISH",
        "author_death": 1941,
        "basis_it_eu": "author_death_plus_70_IT_UE",
        "license_id": "PD-IT-UE-author",
        "commercial_use": True,
        "notes": "Testo EN 1916 autore; PD IT/UE su opera originale. Gutenberg US claim secondario.",
    },
    "pg_gibran_prophet_58585": {
        "rights_status": "ADMISSIBLE",
        "original_language": "en",
        "text_nature": "ORIGINAL_ENGLISH",
        "author_death": 1931,
        "basis_it_eu": "author_death_plus_70_IT_UE",
        "license_id": "PD-IT-UE-author",
        "commercial_use": True,
        "notes": "The Prophet 1923 EN; PD IT/UE opera originale. Traduzioni IT moderne = diritti separati.",
    },
    "pg_legge_taoteching_216": {
        "rights_status": "ADMISSIBLE",
        "original_language": "zh",
        "text_nature": "TRANSLATION_ENGLISH",
        "translator": "James Legge",
        "translator_death": 1897,
        "basis_it_eu": "translator_death_plus_70_IT_UE",
        "license_id": "PD-IT-UE-translation",
        "commercial_use": True,
        "notes": "Traduzione Legge PD; opera cinese antica PD. Catena ZH->EN Legge.",
    },
    "bilara_dhp_en_sujato": {
        "rights_status": "ADMISSIBLE",
        "original_language": "pi",
        "text_nature": "TRANSLATION_ENGLISH",
        "translator": "Bhikkhu Sujato",
        "basis_it_eu": "bilara_LICENSE_CC0",
        "license_id": "CC0",
        "commercial_use": True,
        "notes": "Bilara LICENSE.md: traduzioni supportate da SC = CC0. Verificare voce autore.",
    },
    "openzen_faith_in_mind_en": {
        "rights_status": "RIGHTS_UNKNOWN",
        "original_language": "zh",
        "text_nature": "TRANSLATION_ENGLISH",
        "basis_it_eu": "per_text_TEI_pending_full_audit",
        "license_id": "see_tei_manifest",
        "commercial_use": False,
        "notes": "Approvato artisticamente; diritti traduzione EN non chiusi fail-closed -> UNKNOWN.",
    },
    "openzen_gateless_barrier_ws": {
        "rights_status": "ADMISSIBLE",
        "original_language": "zh",
        "text_nature": "ORIGINAL_CHINESE",
        "basis_it_eu": "PD-old_author_Wumen_d1260",
        "license_id": "PD-old",
        "commercial_use": True,
        "notes": "Testimone ZH; trascrizione WS CC BY-SA puo vincolare redistribuzione trascrizione.",
        "share_alike_transcription": True,
    },
    "openzen_wumenguan_1632_zh": {
        "rights_status": "ADMISSIBLE",
        "original_language": "zh",
        "text_nature": "ORIGINAL_CHINESE",
        "basis_it_eu": "openzen_pd_prefix",
        "license_id": "PD-old",
        "commercial_use": True,
        "notes": "Stesso patrimonio concettuale del Gateless; testimone 1632. Non doppio concetto.",
        "conceptual_duplicate_of": "zen_gateless_barrier",
    },
    "pg_epictetus_long_132": {
        "rights_status": "REJECTED",
        "notes": "Gutenberg #132 = Sun Tzu Art of War, non Epitteto.",
    },
    "ws_epitteto_manuale_leopardi": {
        "rights_status": "REJECTED",
        "notes": "Respinto editorialmente.",
    },
    "ws_leopardi_pensieri_1932": {
        "rights_status": "REJECTED",
        "notes": "Respinto editorialmente.",
    },
}


def rights_for(source_id: str) -> dict:
    return RIGHTS.get(
        source_id,
        {
            "rights_status": "RIGHTS_UNKNOWN",
            "commercial_use": False,
            "notes": "fonte non in registry diritti D01-D",
        },
    )
