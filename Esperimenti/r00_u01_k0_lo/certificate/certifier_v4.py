"""Certificatore K0.4: TECHNICAL vs EDITORIAL; verifica read-only sul bundle."""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from compose.closed_k03 import closed_fn_for, set_db  # noqa: E402
from compose.engine_k03 import compile_L  # noqa: E402
from lexobj.loader_v3 import load_db  # noqa: E402
from mcheck.analyze_k03 import analyze_config  # noqa: E402
from semantics import g2_data  # noqa: E402

CANONICAL_HASHES = {
    "config": "book/config_k0.json",
    "lexemes": "lexobj/data/LEXEMES.jsonl",
    "forms": "lexobj/data/FORMS.jsonl",
    "readings": "lexobj/data/READINGS.jsonl",
    "frames": "lexobj/data/FRAMES.jsonl",
    "senses": "lexobj/data/SENSES.jsonl",
    "rules": "lexobj/data/RULES.jsonl",
    "evidence": "lexobj/data/EVIDENCE_REGISTRY.jsonl",
    "signatures": "semantics/SIGNATURES_K0.json",
    "schema": "lexobj/schema_k03.json",
    "loader": "lexobj/loader_v3.py",
    "features": "lexobj/feature_domains.py",
    "engine": "compose/engine_k03.py",
    "closed": "compose/closed_k03.py",
    "g2": "semantics/g2_data.py",
    "verifier": "mcheck/verifier_v3.py",
    "enum": "mcheck/independent_enum_v2.py",
    "three": "mcheck/three_valued.py",
    "analyze": "mcheck/analyze_k03.py",
    "language": "results/LANGUAGE_K0.json",
    "sources": "fixtures/SOURCES_U01.jsonl",
}

TECH_KEYS = {
    "version", "schema", "kind", "profile", "config_id", "occurrence_forms", "rule",
    "profiles_version", "semantic_model", "hashes_sha256", "properties",
}
PROP_KEYS = {
    "M0", "M1", "M2", "M3", "M3_status", "M4", "M4_status", "B", "B_kind",
    "EXISTS_CLOSE", "ALL_PATHS_CLOSE", "NO_POST_CLOSURE_MOVES",
    "enum_M4_status", "paths", "min_len", "L_closed_n",
}


def sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def occs_from_config(cfg: dict) -> list[dict]:
    occ = []
    for p in cfg["pages"]:
        occ.extend(p["occurrences"])
    return occ


def compute_live(root: Path, write_language: bool = False) -> dict:
    root = Path(root)
    g2_data.set_signatures_path(root / "semantics" / "SIGNATURES_K0.json")
    db = load_db(root / "lexobj" / "data")
    set_db(db)
    cfg = json.loads((root / "book" / "config_k0.json").read_text(encoding="utf-8"))
    occ = occs_from_config(cfg)
    fn = closed_fn_for(db)
    live = analyze_config(occ, fn, pages=cfg["pages"])
    L = compile_L(db)
    if write_language:
        (root / "results").mkdir(exist_ok=True)
        (root / "results" / "LANGUAGE_K0.json").write_text(json.dumps(L, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    # active rule for config construction
    sample = fn([o["form"] for o in occ])
    # determine rule from first closed analysis
    from compose.engine_k03 import analyze_sequence
    an = analyze_sequence(db, [o["form"] for o in occ])
    rule = "R_LOC_UNACC_N" if an.get("construction") == "LOC" else "R_FLEX_INDEF_V1_ADV"
    if "R_LOC_UNACC_N" in db.rules and "R_FLEX_INDEF_V1_ADV" in db.rules:
        # dual inventory language may use both; certificate rule = construction of config
        pass
    expected_props = {
        "M0": live["M0"],
        "M1": live["M1"],
        "M2": live["M2"],
        "M3": live["M3"],
        "M3_status": live["M3_status"],
        "M4": live["M4"],
        "M4_status": live["M4_status"],
        "B": live["B"],
        "B_kind": live["B_kind"],
        "EXISTS_CLOSE": live["EXISTS_CLOSE"],
        "ALL_PATHS_CLOSE": live["ALL_PATHS_CLOSE"],
        "NO_POST_CLOSURE_MOVES": live["NO_POST_CLOSURE_MOVES"],
        "enum_M4_status": live["enum"]["M4_status"],
        "paths": live["enum"]["paths"],
        "min_len": 3,
        "L_closed_n": L["n_closed"],
    }
    return {"live": live, "L": L, "cfg": cfg, "db": db, "rule": rule, "expected_props": expected_props, "analysis": an}


def verify_bundle(root: Path, cert: dict) -> dict:
    failures = []
    root = Path(root)
    if cert.get("kind") != "TECHNICAL_CERTIFICATE":
        failures.append("kind_not_technical")
    if "version" not in cert:
        failures.append("version_missing")
    for k in cert:
        if k not in TECH_KEYS:
            failures.append(f"unexpected_cert_key:{k}")
    hashes = cert.get("hashes_sha256") or {}
    for key, rel in CANONICAL_HASHES.items():
        if key not in hashes:
            failures.append(f"hash_missing:{key}")
            continue
        p = root / rel
        if not p.exists():
            failures.append(f"hash_file_missing:{key}")
            continue
        if sha_file(p) != hashes[key]:
            failures.append(f"hash_mismatch:{key}")

    # read-only recompute (do NOT overwrite language)
    try:
        pack = compute_live(root, write_language=False)
    except Exception as e:
        return {"verdict": "REJECT", "failures": failures + [f"bundle_load:{e}"], "live": {}}
    live, cfg, expected = pack["live"], pack["cfg"], pack["expected_props"]

    if cert.get("profile") != cfg.get("profile"):
        failures.append("profile_mismatch")
    if cert.get("config_id") != cfg.get("config_id"):
        failures.append("config_id_mismatch")
    forms = [o["form"] for o in occs_from_config(cfg)]
    if cert.get("occurrence_forms") != forms:
        failures.append("occurrence_forms_mismatch")
    if cert.get("rule") != pack["rule"]:
        failures.append("rule_mismatch")

    props = cert.get("properties") or {}
    for k in props:
        if k not in PROP_KEYS:
            failures.append(f"property_not_allowed:{k}")
    for k in PROP_KEYS:
        if k not in props:
            failures.append(f"property_missing:{k}")
        elif props.get(k) != expected.get(k):
            failures.append(f"claim_mismatch:{k}")

    # delivered language must match recomputed L
    delivered = json.loads((root / "results" / "LANGUAGE_K0.json").read_text(encoding="utf-8"))
    if delivered.get("L_CLOSED") != pack["L"].get("L_CLOSED"):
        failures.append("language_closed_mismatch")

    return {
        "verdict": "REJECT" if failures else "OK",
        "failures": failures,
        "live": {k: live.get(k) for k in ("M0", "M2", "M3", "M4", "M4_status", "B", "B_kind")},
        "expected_props": expected,
    }


def build_technical_certificate(root: Path) -> dict:
    pack = compute_live(root, write_language=True)
    # rebuild hashes after language write
    hashes = {k: sha_file(root / rel) for k, rel in CANONICAL_HASHES.items()}
    cfg = pack["cfg"]
    forms = [o["form"] for o in occs_from_config(cfg)]
    return {
        "version": "k0.4",
        "schema": "technical_certificate_k04",
        "kind": "TECHNICAL_CERTIFICATE",
        "profile": cfg.get("profile", "P3"),
        "config_id": cfg.get("config_id"),
        "occurrence_forms": forms,
        "rule": pack["rule"],
        "profiles_version": "k0.4",
        "semantic_model": "AT(LOC_OR_TIME, PRED(ENTITY))+sorts",
        "hashes_sha256": hashes,
        "properties": pack["expected_props"],
    }


def build_editorial_attestation() -> dict:
    return {
        "kind": "EDITORIAL_ATTESTATION",
        "status": "PENDING",
        "LEVEL_B_FULL": None,
        "LEVEL_C": None,
        "LOCK": None,
        "source_concept_extract": "U01-S08",
        "note": "Approvazione editoriale umana/GPT non automatica",
    }


def real_tamper_tests(root: Path, good: dict) -> list[dict]:
    out = []

    def check(cid, mutate):
        c = json.loads(json.dumps(good))
        mutate(c)
        r = verify_bundle(root, c)
        out.append({"id": cid, "rejected": r["verdict"] == "REJECT", "failures": r["failures"][:8]})

    check("completeness_gone", lambda c: c.update(completeness="FULL"))  # unexpected key
    check("paths_99", lambda c: c["properties"].update(paths=99))
    check("min_len_9", lambda c: c["properties"].update(min_len=9))
    check("M2_flip", lambda c: c["properties"].update(M2=not c["properties"]["M2"]))
    check("wrong_rule", lambda c: c.update(rule="R_FLEX_INDEF_V1_ADV") if c["rule"] != "R_FLEX_INDEF_V1_ADV" else c.update(rule="R_LOC_UNACC_N"))
    check("level_field", lambda c: c.update(level={"B_linguistic": True, "C_source": True}))
    check("version_missing", lambda c: c.pop("version", None))
    check("B_999", lambda c: c["properties"].update(B=999))
    check("hash_bad", lambda c: c["hashes_sha256"].update(readings="0" * 64))
    with tempfile.TemporaryDirectory() as td:
        work = Path(td) / "w"
        shutil.copytree(root, work, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "results_k0*_frozen", ".git"))
        rp = work / "lexobj" / "data" / "READINGS.jsonl"
        rp.write_text(rp.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        r = verify_bundle(work, good)
        out.append({"id": "readings_altered", "rejected": r["verdict"] == "REJECT", "failures": r["failures"][:8]})
    return out


def main() -> int:
    tech = build_technical_certificate(ROOT)
    (ROOT / "certificate" / "UNIVERSE_CERTIFICATE.json").write_text(json.dumps(tech, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    # rebuild once more for language hash stability
    tech = build_technical_certificate(ROOT)
    (ROOT / "certificate" / "UNIVERSE_CERTIFICATE.json").write_text(json.dumps(tech, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    editorial = build_editorial_attestation()
    (ROOT / "certificate" / "EDITORIAL_ATTESTATION.json").write_text(json.dumps(editorial, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    live = verify_bundle(ROOT, tech)
    tampers = real_tamper_tests(ROOT, tech)
    all_rej = all(t["rejected"] for t in tampers)
    report = {
        "live_verify": live,
        "tampers": tampers,
        "all_tampers_rejected": all_rej,
        "fail_closed": live["verdict"] == "OK" and all_rej,
        "editorial": editorial,
    }
    (ROOT / "results" / "CERTIFICATE_VERIFY.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "live": live["verdict"],
        "all_tampers_rejected": all_rej,
        "fail_closed": report["fail_closed"],
        "rule": tech["rule"],
        "M4": tech["properties"]["M4"],
        "B": tech["properties"]["B"],
    }, indent=2))
    for t in tampers:
        if not t["rejected"]:
            print("TAMPER_FAIL", t)
    return 0 if report["fail_closed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
