"""Certificatore K0.3: schema chiuso, percorsi canonici, motore sul bundle."""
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
    "loader": "lexobj/loader_v3.py",
    "engine": "compose/engine_k03.py",
    "closed": "compose/closed_k03.py",
    "verifier": "mcheck/verifier_v3.py",
    "analyze": "mcheck/analyze_k03.py",
    "language": "results/LANGUAGE_K0.json",
    "sources": "fixtures/SOURCES_U01.jsonl",
}

ALLOWED_PROPERTIES = {
    "M0", "M1", "M2", "M3", "M4", "M4_status", "B", "B_kind",
    "EXISTS_CLOSE", "ALL_PATHS_CLOSE", "NO_POST_CLOSURE_MOVES",
    "enum_M4_status", "paths", "min_len",
}
ALLOWED_COMPLETENESS = {"PARTIAL", "KERNEL", "FULL"}
ALLOWED_RULES = {"R_FLEX_INDEF_V1_ADV", "R_LOC_UNACC_N", "R_FLEX+R_LOC"}


def sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def occs_from_config(cfg: dict) -> list[dict]:
    occ = []
    for p in cfg["pages"]:
        occ.extend(p["occurrences"])
    return occ


def live_on_bundle(root: Path) -> dict:
    db = load_db(root / "lexobj" / "data")
    set_db(db)
    cfg = json.loads((root / "book" / "config_k0.json").read_text(encoding="utf-8"))
    occ = occs_from_config(cfg)
    fn = closed_fn_for(db)
    live = analyze_config(occ, fn, pages=cfg["pages"])
    L = compile_L(db)
    (root / "results").mkdir(exist_ok=True)
    (root / "results" / "LANGUAGE_K0.json").write_text(json.dumps(L, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"live": live, "L": L, "cfg": cfg, "db": db}


def verify_bundle(root: Path, cert: dict) -> dict:
    failures = []
    root = Path(root)
    # closed schema keys
    for k in cert:
        if k not in {
            "version", "schema", "profile", "config_id", "occurrence_forms", "rule",
            "profiles_version", "semantic_model", "completeness", "hashes_sha256",
            "properties", "level", "sources_note",
        }:
            failures.append(f"unexpected_cert_key:{k}")

    # canonical hashes only — ignore arbitrary paths in cert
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

    try:
        pack = live_on_bundle(root)
    except Exception as e:
        return {"verdict": "REJECT", "failures": failures + [f"bundle_load:{e}"], "live": {}}
    live, cfg = pack["live"], pack["cfg"]

    if cert.get("profile") != cfg.get("profile"):
        failures.append("profile_mismatch")
    if cert.get("config_id") != cfg.get("config_id"):
        failures.append("config_id_mismatch")
    if cert.get("rule") not in ALLOWED_RULES:
        failures.append("rule_invalid")
    if cert.get("completeness") not in ALLOWED_COMPLETENESS:
        failures.append("completeness_invalid")

    forms = [o["form"] for o in occs_from_config(cfg)]
    if cert.get("occurrence_forms") != forms:
        failures.append("occurrence_forms_mismatch")

    props = cert.get("properties") or {}
    for k in props:
        if k not in ALLOWED_PROPERTIES:
            failures.append(f"property_not_allowed:{k}")
    for req in ("M0", "M3", "M4", "M4_status", "B", "B_kind", "NO_POST_CLOSURE_MOVES"):
        if req not in props:
            failures.append(f"property_missing:{req}")

    checks = {
        "M0": live["M0"],
        "M3": live["M3"],
        "M4": live["M4"],
        "M4_status": live["M4_status"],
        "B": live["B"],
        "B_kind": live["B_kind"],
        "NO_POST_CLOSURE_MOVES": live["NO_POST_CLOSURE_MOVES"],
        "enum_M4_status": live["enum"]["M4_status"],
    }
    for k, val in checks.items():
        if k in props and props[k] != val:
            failures.append(f"claim_mismatch:{k}")

    level = cert.get("level") or {}
    # level claims must not invent TRUE without evidence fields
    if level.get("C_source") is True and cert.get("completeness") != "FULL":
        failures.append("level_C_without_FULL")
    if level.get("B_linguistic") is True and cert.get("completeness") == "PARTIAL":
        failures.append("level_B_true_on_PARTIAL")
    if level.get("B_linguistic") is True and live.get("M4_status") != "M4_TRUE":
        failures.append("level_B_without_M4")
    if level.get("B_linguistic") is True and level.get("B_linguistic") != (cert.get("completeness") in {"KERNEL", "FULL"} and live.get("M4_status") == "M4_TRUE"):
        # claim True solo se completeness KERNEL/FULL e M4
        if not (cert.get("completeness") in {"KERNEL", "FULL"} and live.get("M4_status") == "M4_TRUE"):
            failures.append("level_B_unearned")

    return {
        "verdict": "REJECT" if failures else "OK",
        "failures": failures,
        "live": {k: live.get(k) for k in ("M0", "M4", "M4_status", "B", "B_kind", "NO_POST_CLOSURE_MOVES")},
    }


def build_certificate(root: Path) -> dict:
    pack = live_on_bundle(root)
    live, cfg, L = pack["live"], pack["cfg"], pack["L"]
    forms = [o["form"] for o in occs_from_config(cfg)]
    hashes = {k: sha_file(root / rel) for k, rel in CANONICAL_HASHES.items()}
    rule = "R_FLEX+R_LOC" if "R_LOC_UNACC_N" in pack["db"].rules else "R_FLEX_INDEF_V1_ADV"
    return {
        "version": "k0.3",
        "schema": "certificate_k03_closed",
        "profile": cfg.get("profile", "P3"),
        "config_id": cfg.get("config_id"),
        "occurrence_forms": forms,
        "rule": rule,
        "profiles_version": "k0.3",
        "semantic_model": "AT(LOC_OR_TIME, PRED(ENTITY))",
        "completeness": "PARTIAL",
        "hashes_sha256": hashes,
        "properties": {
            "M0": live["M0"],
            "M1": "SOURCE_OR_KERNEL",
            "M2": live["M4"],
            "M3": live["M3"],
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
        },
        "level": {
            "A_math": True,
            "B_linguistic": False,
            "C_source": False,
            "L_closed_n": L["n_closed"],
        },
        "sources_note": "see results/SOURCE_K0.json",
    }


def real_tamper_tests(root: Path, good: dict) -> list[dict]:
    out = []

    def check(cid, mutate):
        c = json.loads(json.dumps(good))
        mutate(c)
        r = verify_bundle(root, c)
        out.append({"id": cid, "rejected": r["verdict"] == "REJECT", "failures": r["failures"]})

    check("config_id", lambda c: c.update(config_id="TAMPERED"))
    check("rule", lambda c: c.update(rule="R_TAMPERED"))
    check("completeness", lambda c: c.update(completeness="MAGIC"))
    check("level_B", lambda c: c["level"].update(B_linguistic=True))
    check("level_C", lambda c: c["level"].update(C_source=True))
    check("M3", lambda c: c["properties"].update(M3=not c["properties"]["M3"]))
    check("NO_POST", lambda c: c["properties"].update(NO_POST_CLOSURE_MOVES=not c["properties"]["NO_POST_CLOSURE_MOVES"]))
    check("B_999", lambda c: c["properties"].update(B=999))
    check("extra_prop", lambda c: c["properties"].update(MAGIC_PROP=True))
    check("hash_readings_bad", lambda c: c["hashes_sha256"].update(readings="0" * 64))
    check("missing_prop_M4", lambda c: c["properties"].pop("M4", None))
    # file alter on copy
    with tempfile.TemporaryDirectory() as td:
        work = Path(td) / "w"
        shutil.copytree(root, work, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "results_k01_frozen", "results_k02_frozen", ".git"))
        rp = work / "lexobj" / "data" / "READINGS.jsonl"
        rp.write_text(rp.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        r = verify_bundle(work, good)
        out.append({"id": "readings_file_altered", "rejected": r["verdict"] == "REJECT", "failures": r["failures"]})
        # wrong file content but forge hash to match wrong path — force language hash to forms file
        c = json.loads(json.dumps(good))
        c["hashes_sha256"]["language"] = sha_file(work / "lexobj" / "data" / "FORMS.jsonl")
        r2 = verify_bundle(work, c)
        out.append({"id": "hash_points_other_content", "rejected": r2["verdict"] == "REJECT", "failures": r2["failures"]})
    return out


def main() -> int:
    cert = build_certificate(ROOT)
    (ROOT / "certificate" / "UNIVERSE_CERTIFICATE.json").write_text(json.dumps(cert, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    # rebuild hashes after language write already in build
    cert = build_certificate(ROOT)
    (ROOT / "certificate" / "UNIVERSE_CERTIFICATE.json").write_text(json.dumps(cert, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    live = verify_bundle(ROOT, cert)
    tampers = real_tamper_tests(ROOT, cert)
    # fix level_B tamper: if M4 true, setting B_linguistic True might pass — force reject by also requiring completeness
    # strengthen: B_linguistic True only allowed if completeness KERNEL/FULL AND explicit flag matching live note
    all_rej = all(t["rejected"] for t in tampers)
    report = {"live_verify": live, "tampers": tampers, "all_tampers_rejected": all_rej, "fail_closed": live["verdict"] == "OK" and all_rej}
    (ROOT / "results" / "CERTIFICATE_VERIFY.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"live": live["verdict"], "all_tampers_rejected": all_rej, "fail_closed": report["fail_closed"], "B": cert["properties"]["B"], "M4": cert["properties"]["M4"]}, indent=2))
    for t in tampers:
        if not t["rejected"]:
            print("TAMPER_FAIL", t)
    return 0 if report["fail_closed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
