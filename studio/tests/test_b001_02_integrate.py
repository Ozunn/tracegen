"""B001.02: contestazioni, pool di lavoro, libro unico, 42 in copia.

Le decisioni sintetiche restano in memoria. Il progetto vivo non si tocca.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
PLICO = ROOT / "Esperimenti" / "alias_b001_02"
LIVE = ROOT / "studio" / "data" / "project.json"
UNDO_POINT = "studio/services/alias_b001_staging.py import_lot: proj['alias_staging_undo']"


def _sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def test_contest_real_cards() -> None:
    from studio.services.alias_b001_staging import alternative_cut
    from studio.services.oracle_porte_tpas import verb_card
    from studio.services.oracle_porte_verify import _flex, _morph, _reflexive, _tokens, judge
    from studio.services.porte_argument_shape import government, slot_fits
    from studio.services.porte_contract_evidence import check_frame, index_unique

    evidence = json.loads((PLICO / "data" / "contract_evidence.json").read_text(encoding="utf-8"))
    notes = index_unique(evidence["annotations"], "sha256")
    parts = ["La memoria", "non sostituisce", "la capacità di giudicare."]
    alt = alternative_cut(" ".join(parts), parts)
    assert alt and alt != parts
    assert check_frame(tuple(alt), "NP_V_OBJ", notes)["status"] != "ANNOTATED_CONTRACT_PASS"
    broken = ["I ricordi", "antichi custodisce", "tracce."]
    assert alternative_cut(" ".join(["I ricordi antichi", "custodisce", "tracce."]), ["I ricordi antichi", "custodisce", "tracce."]) == broken
    shifted = judge(broken[0], broken[1], broken[2], "N")
    assert shifted["formal"] == "FORMAL_FAIL"
    assert "accordo" in shifted["formal_reasons"]
    assert shifted["printable"] is False
    agreement = judge("I ricordi", "custodisce", "esperienze.", "N")
    assert agreement["formal"] == "FORMAL_FAIL" and "accordo" in agreement["formal_reasons"]
    false_object = slot_fits({"slot": "object"}, _tokens("giudicare"), _morph, _flex)
    assert false_object is False
    depends = judge("Il coraggio", "dipende", "la volontà.", "N")
    # Il vecchio rifiuto per reggenza qui e' diventato indeciso: non e' un successo.
    assert depends["formal"] == "FORMAL_UNKNOWN"
    assert "reggenza" not in depends["formal_reasons"]
    assert depends["printable"] is False
    missing = verb_card("contribuire")
    assert missing["found"] is False
    no_card = judge("Il gruppo", "contribuisce", "un aiuto.", "N")
    assert no_card["formal"] == "FORMAL_UNKNOWN"
    assert no_card["tpas_patterns"] == 0
    multi = government(
        verb_card("accorgersi"),
        _tokens("del pericolo"),
        "accorge",
        "accorgersi",
        _morph,
        _flex,
        _reflexive,
    )
    assert multi["state"] == "UNKNOWN"


def test_work_pool_on_copies() -> None:
    from studio.services.alias_b001_work_pool import consider, validate_existing_export
    from studio.services.alias_staging_guard import block_reason
    from studio.services.identity_pool import staging_pool_reason

    items_path = PLICO / "data" / "review_items.json"
    sha_path = PLICO / "data" / "review_items.original.sha256"
    items = json.loads(items_path.read_text(encoding="utf-8"))
    expected = sha_path.read_text(encoding="utf-8").strip()
    payload = {
        "schema": "tracegen_author_editorial_review_v1",
        "scope": "EDITORIAL_ONLY",
        "items_sha256": expected,
        "decisions": [{
            "id": items[0]["id"],
            "kind": items[0]["kind"],
            "text_sha256": items[0]["sha256"],
            "decision": "ACCEPT",
        }],
    }
    checked = validate_existing_export(payload, items, items_path, sha_path)
    assert checked[0]["production_allowed"] is False
    assert checked[0]["editorial_decision"] == "ACCEPT"
    bad = dict(payload)
    bad["items_sha256"] = "0" * 64
    try:
        validate_existing_export(bad, items, items_path, sha_path)
    except ValueError as exc:
        assert "mismatch" in str(exc)
    else:
        raise AssertionError("hash alterato accettato")
    staged = {
        "id": "sintetico",
        "staging_lot": "alias_b001_01",
        "production_allowed": False,
        "productive": False,
        "human_approved": False,
        "status": "candidato",
        "preview_state": "candidato",
        "rights": "ADMISSIBLE",
        "rights_verified": False,
        "text": "Decisione sintetica, non del progetto vivo.",
    }
    decision = {"editorial_decision": "ACCEPT", "production_allowed": False}
    unknown_contract = consider(staged, decision, rights_verified=True, door_ready=False)
    assert unknown_contract["work_pool"] is True
    assert unknown_contract["printable"] is False
    assert unknown_contract["production_candidate"] is False
    assert unknown_contract["staging_lot"] == "alias_b001_01"
    assert block_reason(staged) == "STAGING_ONLY"
    declared_only = consider(staged, decision, rights_verified=False, door_ready=True)
    assert declared_only["work_pool"] is False
    ready = consider(staged, decision, rights_verified=True, door_ready=True)
    assert ready["production_candidate"] is True
    assert ready["printable"] is False
    assert ready["production_allowed"] is False
    assert ready["current"] is False
    assert staging_pool_reason({"status": "APPROVATO", "locked": True}, staged) == "STAGING_ONLY"
    assert consider({"text": "senza staging"}, decision, rights_verified=True, door_ready=True)["work_pool"] is False


def test_same_book_after_invalidation() -> None:
    from studio.services.alias_b001_book_current import EVIDENCE, ensure, export_current
    from studio.services.book_service import export_oracle_pdf, load_oracle_book

    first = ensure()
    assert first.get("ok") is True, first
    assert first.get("pages_n") == 100
    assert first.get("current") is False
    stamp = EVIDENCE / "judgment_stamp.txt"
    stamp.write_text("alterato\n", encoding="utf-8")
    second = load_oracle_book()
    assert second.get("ok") is True, second
    assert second.get("stale_rejected") is True
    assert second["snapshot_id"] != first["snapshot_id"]
    assert second["pdf_sha256"]
    with tempfile.TemporaryDirectory() as raw:
        exported = export_oracle_pdf(str(Path(raw) / "fuori.pdf"))
    assert exported["ok"] is True
    assert exported["pdf_sha256"] == second["pdf_sha256"]
    assert exported["copied_from_other_source"] is False
    again = export_current(str(EVIDENCE / "_export_check.pdf"))
    assert again["pdf_sha256"] == load_oracle_book()["pdf_sha256"]
    (EVIDENCE / "_export_check.pdf").unlink()


def test_forty_two_stay_in_reserve() -> None:
    from studio.services.alias_b001_staging import import_lot
    from studio.services.project_store import load_project, temporary_data_dir

    before = _sha(LIVE)
    incoming = PLICO / "incoming_cumulative"
    rows = [
        json.loads(line)
        for line in (incoming / "alias_output.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    assert len(rows) == 164
    with tempfile.TemporaryDirectory() as raw:
        folder = Path(raw)
        shutil.copyfile(LIVE, folder / "project.json")
        with temporary_data_dir(folder):
            done = import_lot(incoming)
            assert done.get("ok") is True, done
            assert done["unchanged"] == 122
            assert done["inserted"] == 42
            assert done["production_allowed"] is False
            proj = load_project()
            staged = [row for row in proj["phrases"] if row.get("staging_lot") == "alias_b001_01"]
            assert len(staged) == 164
            assert len({row["external_id"] for row in staged}) == 164
            assert len({row["text"] for row in staged}) == 164
            assert all(row.get("production_allowed") is not True for row in staged)
            assert all(row.get("productive") is False and row.get("human_approved") is False for row in staged)
            assert all(row.get("rights_verified") is False for row in staged)
            undo = proj.get("alias_staging_undo") or {}
            assert undo.get("lot") == "alias_b001_01"
            assert len(undo.get("ids") or []) == 42
    after = _sha(LIVE)
    assert before == after
    report = {
        "imported_live": False,
        "copy_unchanged": 122,
        "copy_inserted": 42,
        "copy_production_allowed": False,
        "rights_verified_on_copy": False,
        "undo_on_copy_replaced_with_new_ids_only": 42,
        "live_project_sha256_before": before,
        "live_project_sha256_after": after,
        "patch_point": UNDO_POINT,
        "reason": "Il giornale di undo e' uno solo e verrebbe sostituito. B001.02 resta in riserva.",
    }
    dest = PLICO / "evidence" / "reserve_42.json"
    dest.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    test_contest_real_cards()
    test_work_pool_on_copies()
    test_same_book_after_invalidation()
    test_forty_two_stay_in_reserve()
    print("PASS test_b001_02_integrate")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
