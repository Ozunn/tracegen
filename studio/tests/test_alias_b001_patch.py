"""Prova B001.01 sul lotto vero, in uno store temporaneo. Non scrive il progetto vivo."""
from __future__ import annotations

import copy
import hashlib
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from studio.services.alias_b001_lot_note import diagnose_sentence
from studio.services.alias_b001_staging import LOT
from studio.services.identity_pool import alias_eligible_for_productive_pool
from studio.services.library_phrase_view import list_phrases_view
from studio.services.project_store import (
    empty_project,
    load_project,
    project_path,
    save_project,
    temporary_data_dir,
)
from studio.services.split_service import list_split_panels, rebuild_tokens

# Etichette scritte a mano, dal paradigma e dalle letture locali, non dal verdetto.
# custodisce e' solo terza singolare; tu e' seconda singolare: nessuna lettura comune.
# il, in coda, ha solo la lettura di articolo.
# noi e custodiamo sono prima plurale; la frase non ha un contratto gia' provato.
HAND = {
    "Tu custodisce la memoria.": {
        "production_formal": "FAIL",
        "reason": "EXPLICIT_SUBJECT_PERSON_NUMBER_MISMATCH",
        "banned": [],
    },
    "Il silenzio custodisce il.": {
        "production_formal": "FAIL",
        "reason": "TRAILING_ARTICLE",
        "banned": [],
    },
    "Noi custodiamo la chiave.": {
        "production_formal": "UNKNOWN",
        "reason": "FULL_CONTRACT_NOT_PROVEN",
        "banned": [
            "EXPLICIT_SUBJECT_PERSON_NUMBER_MISMATCH",
            "TRAILING_ARTICLE",
        ],
    },
}


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _ids_texts(rows: list[dict]) -> list[tuple[str, str]]:
    return [(str(row.get("id")), str(row.get("text"))) for row in rows]


def _historical_phrase() -> dict:
    return {
        "id": "ph_hist_b001",
        "n": 1,
        "text": "I rami son radici nell'aria",
        "source": "t",
        "provenance": "t",
        "screen": {"status": "AMMESSA_MECCANICA", "ok_mechanical": True, "reasons": []},
    }


def _historical_card() -> dict:
    return {
        "alias": "rami radici aria",
        "status": "BOZZA",
        "locked": True,
        "identity_status": "",
    }


def _cand_phrase(ident: str, text: str) -> dict:
    return {
        "id": ident,
        "n": 2,
        "text": text,
        "source": "t",
        "provenance": "t",
        "screen": {"status": "AMMESSA_MECCANICA", "ok_mechanical": True, "reasons": []},
    }


def test_real_lot_stays_out() -> dict:
    live = project_path()
    before = _sha(live)
    proj = load_project()
    real = [
        copy.deepcopy(row)
        for row in proj.get("phrases") or []
        if isinstance(row, dict) and row.get("staging_lot") == LOT
    ]
    snap = _ids_texts(real)
    assert len(real) == 122, len(real)
    assert len({item[0] for item in snap}) == 122
    lot_ids = {item[0] for item in snap}
    summary: dict = {}
    with tempfile.TemporaryDirectory(prefix="tg_b001_patch_") as raw:
        with temporary_data_dir(Path(raw)):
            store = empty_project()
            store["phrases"] = real + [_historical_phrase()]
            store["aliases"] = {"ph_hist_b001": _historical_card()}
            save_project(store)
            first = rebuild_tokens()
            tokens = load_project().get("tokens") or []
            got = {str(tok.get("phrase_id")) for tok in tokens}
            assert not (got & lot_ids), sorted(got & lot_ids)[:5]
            assert "ph_hist_b001" in got, first
            host = real[0]
            card = {
                "phrase_id": host["id"],
                "alias": host["text"],
                "status": "APPROVATO",
                "locked": True,
                "identity_status": "",
            }
            assert alias_eligible_for_productive_pool(card) is True
            store = load_project()
            store["aliases"][str(host["id"])] = card
            store["phrases"].extend([
                _cand_phrase("ph_cand_low", "Il candido basso resta fuori dal libro."),
                _cand_phrase("ph_cand_up", "Il candido alto resta fuori dal libro."),
            ])
            store["aliases"]["ph_cand_low"] = {
                "alias": "candido basso fuori",
                "status": "candidato",
                "locked": True,
            }
            store["aliases"]["ph_cand_up"] = {
                "alias": "candido alto fuori",
                "status": "CANDIDATO",
                "locked": True,
            }
            save_project(store)
            second = rebuild_tokens()
            tokens = load_project().get("tokens") or []
            got = {str(tok.get("phrase_id")) for tok in tokens}
            assert not (got & lot_ids)
            assert "ph_cand_low" not in got and "ph_cand_up" not in got
            assert "ph_hist_b001" in got
            assert alias_eligible_for_productive_pool(
                {"locked": True, "status": "BOZZA", "identity_status": ""}
            ) is True
            assert alias_eligible_for_productive_pool(
                {"status": "candidato", "locked": True}
            ) is False
            assert alias_eligible_for_productive_pool(
                {"status": "CANDIDATO", "locked": True}
            ) is False
            view = list_phrases_view("alias_b001_01")
            assert len(view["rows"]) == 122
            assert all(
                row.get("preview_state") == "candidato"
                and row.get("exclusion_plain") == "in attesa, fuori dal libro"
                for row in view["rows"]
            )
            panels = list_split_panels("alias_b001_01")
            assert panels["n_phrases"] == 122
            assert panels["n_forms"] == 0
            note = panels["phrases"][0]["staging_note"]
            assert "ricompone" in note and "non ricompone" in note
            assert all(row.get("needs_review") for row in panels["phrases"])
            assert all(not row.get("contract_verified") for row in panels["phrases"])
            summary = {
                "pool_in": len(got & lot_ids),
                "historical_in": "ph_hist_b001" in got,
                "skipped_staging": second.get("skipped_staging"),
                "recomposes": sum(1 for row in panels["phrases"] if row.get("proposal_complete")),
                "contract_verified": sum(1 for row in panels["phrases"] if row.get("contract_verified")),
                "needs_review": sum(1 for row in panels["phrases"] if row.get("needs_review")),
                "first_tokens": first.get("n_tokens"),
                "second_tokens": second.get("n_tokens"),
            }
    after = _sha(project_path())
    assert after == before
    again = [
        (str(row.get("id")), str(row.get("text")))
        for row in load_project().get("phrases") or []
        if isinstance(row, dict) and row.get("staging_lot") == LOT
    ]
    assert again == snap
    summary["texts_unchanged"] = 122
    summary["live_sha_same"] = True
    return summary


def test_hand_labels() -> list[dict]:
    found = []
    for text, expect in HAND.items():
        diag = diagnose_sentence(text)
        assert diag["production_admitted"] is False, text
        assert diag["production_formal"] == expect["production_formal"], (text, diag)
        assert expect["reason"] in diag["production_reasons"], (text, diag)
        for banned in expect["banned"]:
            assert banned not in diag["production_reasons"], (text, diag)
        assert diag["production_formal"] in {"FAIL", "UNKNOWN"}
        found.append({
            "text": text,
            "production_formal": diag["production_formal"],
            "heuristic_formal": diag["heuristic_formal"],
            "reason": expect["reason"],
        })
    return found


def main() -> int:
    summary = test_real_lot_stays_out()
    summary["hand"] = test_hand_labels()
    print(json.dumps(summary, ensure_ascii=False))
    print("PASS test_alias_b001_patch")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
