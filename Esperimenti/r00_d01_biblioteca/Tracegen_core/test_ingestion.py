"""Test ingestione D01-F: asserzioni reali; fixture separate dal corpus."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from Tracegen_core.adapters import load_jsonl
from Tracegen_core.language_check import check_language
from Tracegen_core.morph import analyze_tokens
from Tracegen_core.pipeline import ingest_many, ingest_record
from Tracegen_core.rights_gate import evaluate_rights
from Tracegen_core.schema import validate_record
from Tracegen_core.tokenize import tokenize

CORE = Path(__file__).resolve().parent
FIX = CORE / "fixtures"
OUT = CORE / "out"


def main() -> int:
    fails: list[str] = []

    def chk(cond: bool, msg: str) -> None:
        if not cond:
            fails.append(msg)

    # A language regressions
    lang_fix = FIX / "lang_regressions.jsonl"
    chk(lang_fix.exists(), "missing_lang_regressions")
    if lang_fix.exists():
        for rec in load_jsonl(lang_fix):
            got = check_language(rec["text_it"])["status"]
            exp = rec.get("expected_language")
            chk(got == exp, f"lang:{rec['record_id']}:{got}!={exp}")

    # B tokenize coverage + foreign scripts preserved
    sample = "pace 爱 Mir"
    toks = tokenize(sample)
    covered = "".join(t["surface"] for t in toks if t.get("kind") != "COVERAGE_ERROR")
    chk(covered == sample, "tokenize_coverage_gap")
    kinds = {t["kind"] for t in toks}
    chk("CJK" in kinds or any(t["surface"] == "爱" for t in toks), "cjk_token_missing")

    # C morph partial components
    m = analyze_tokens(tokenize("nell'acqua"))
    word = next(t for t in m if t.get("kind") == "WORD")
    chk(word["status"] == "PARTIAL_COMPONENTS", f"morph_partial_expected:{word['status']}")
    chk(bool(word.get("components")), "morph_components_empty")

    # D rights fail-closed
    bogus = {
        "record_id": "X",
        "text_it": "La pace nasce dentro di noi.",
        "language": "it",
        "provenance": "TEST",
        "editorial_status": "PENDING_EDITORIAL_REVIEW",
        "rights_status": "BOGUS",
        "schema_version": "tracegen_it_import_v1",
        "source_id": "author_supplied_pilot",
    }
    # schema rejects BOGUS
    ok, err = validate_record(bogus)
    chk(not ok and any("rights_status_invalid" in e for e in err), "bogus_rights_not_rejected")

    unreg = dict(bogus)
    unreg["rights_status"] = "ADMISSIBLE"
    unreg["source_id"] = "not_in_registry_xyz"
    ev = evaluate_rights(unreg)
    chk(ev["ok"] is False and ev["reason"] == "source_not_in_registry", "unregistered_accepted")

    # E editorial rejected
    rej = {
        "record_id": "R1",
        "text_it": "Anche il silenzio cambia quando impariamo ad ascoltarlo.",
        "language": "it",
        "provenance": "TEST",
        "editorial_status": "REJECTED",
        "rights_status": "ADMISSIBLE",
        "schema_version": "tracegen_it_import_v1",
        "source_id": "author_supplied_pilot",
    }
    r = ingest_record(rej)
    chk(r["gate"] == "QUARANTINE_EDITORIAL", f"rejected_gate:{r['gate']}")

    # F dedupe: quarantine first must not block later accept
    q = {
        "record_id": "Q1",
        "text_it": "La quiete non richiede che il mondo smetta di muoversi.",
        "language": "it",
        "provenance": "TEST",
        "editorial_status": "REJECTED",
        "rights_status": "ADMISSIBLE",
        "schema_version": "tracegen_it_import_v1",
        "source_id": "author_supplied_pilot",
    }
    good = {
        "record_id": "G1",
        "text_it": "La quiete non richiede che il mondo smetta di muoversi.",
        "language": "it",
        "provenance": "AUTHOR_SUPPLIED",
        "editorial_status": "PENDING_EDITORIAL_REVIEW",
        "rights_status": "ADMISSIBLE",
        "schema_version": "tracegen_it_import_v1",
        "source_id": "author_supplied_pilot",
    }
    seq = ingest_many([q, good])
    chk(seq[0]["gate"].startswith("QUARANTINE"), "first_not_quarantine")
    chk(seq[1]["gate"].startswith("ACCEPT"), f"second_blocked:{seq[1]['gate']}")

    # G schema numeric text_it
    bad = {
        "record_id": "N1",
        "text_it": 123,
        "language": "it",
        "provenance": "TEST",
        "editorial_status": "PENDING_EDITORIAL_REVIEW",
        "rights_status": "ADMISSIBLE",
        "schema_version": "tracegen_it_import_v1",
        "source_id": "author_supplied_pilot",
    }
    br = ingest_record(bad)
    chk(br["gate"] == "QUARANTINE_SCHEMA", "numeric_text_not_quarantined")

    # H fixtures not in productive corpus output
    corp = OUT / "ITALIAN_LIBRARY_INGESTED.jsonl"
    if not corp.exists():
        fails.append("NOT_TESTED:corpus_missing_run_spike_first")
    else:
        ids = [json.loads(l)["record_id"] for l in corp.open(encoding="utf-8") if l.strip()]
        chk(all(not str(i).startswith("FX-") for i in ids), "fixture_leaked_into_corpus")
        chk(len(ids) > 0, "corpus_empty")

    # dual determinism small
    a = ingest_many([good])
    b = ingest_many([good])
    chk(a[0]["normalized_hash"] == b[0]["normalized_hash"], "nondeterministic")

    report = {"ok": not fails, "fails": fails}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "TEST_INGESTION_REPORT.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (ROOT / "results" / "TEST_INGESTION_REPORT.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    return 0 if not fails else 1


if __name__ == "__main__":
    raise SystemExit(main())
