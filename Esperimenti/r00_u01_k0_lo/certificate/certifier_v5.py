"""Certificatore K0.5: ricostruzione canonica integrale + tipi JSON rigorosi."""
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
from compose.engine_k03 import analyze_sequence, compile_L  # noqa: E402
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

ALLOWED = {
    "version": {"k0.5"},
    "schema": {"technical_certificate_k05"},
    "kind": {"TECHNICAL_CERTIFICATE"},
    "profiles_version": {"k0.5"},
    "semantic_model": {"AT(LOC_OR_TIME, PRED(ENTITY))+sorts"},
    "profile": {"P3"},
}
PROP_TYPES = {
    "M0": bool, "M2": bool, "M3": bool, "M4": bool,
    "NO_POST_CLOSURE_MOVES": bool,
    "M1": str, "M3_status": str, "M4_status": str, "M2_status": str,
    "B_kind": str, "EXISTS_CLOSE": str, "ALL_PATHS_CLOSE": str,
    "enum_M4_status": str,
    "B": (float, int, type(None)),
    "paths": int, "min_len": int, "L_closed_n": int,
}


def sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def occs_from_config(cfg: dict) -> list[dict]:
    return [o for p in cfg["pages"] for o in p["occurrences"]]


def deep_equal(a, b) -> bool:
    if type(a) is not type(b) and not (isinstance(a, (int, float)) and isinstance(b, (int, float)) and type(a) is not bool and type(b) is not bool):
        # True is not 1
        if isinstance(a, bool) or isinstance(b, bool):
            return a is b
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            return float(a) == float(b)
        return False
    if isinstance(a, bool):
        return a is b
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(deep_equal(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(deep_equal(x, y) for x, y in zip(a, b))
    return a == b


def compute_expected(root: Path, write_language: bool = False) -> dict:
    root = Path(root)
    g2_data.set_signatures_path(root / "semantics" / "SIGNATURES_K0.json")
    db = load_db(root / "lexobj" / "data")
    set_db(db)
    cfg = json.loads((root / "book" / "config_k0.json").read_text(encoding="utf-8"))
    if cfg.get("profile") != "P3":
        raise ValueError("profile_not_P3_for_this_certifier")
    occ = occs_from_config(cfg)
    forms = [o["form"] for o in occ]
    fn = closed_fn_for(db)
    import itertools
    targets = sorted({" ".join(p) for p in itertools.permutations(forms)})
    live = analyze_config(occ, fn, pages=cfg["pages"], target_surfaces=targets)
    L = compile_L(db)
    if write_language:
        (root / "results").mkdir(exist_ok=True)
        (root / "results" / "LANGUAGE_K0.json").write_text(json.dumps(L, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    an = analyze_sequence(db, forms)
    rule = "R_LOC_UNACC_N" if an.get("construction") == "LOC" else "R_FLEX_INDEF_V1_ADV"
    hashes = {k: sha_file(root / rel) for k, rel in CANONICAL_HASHES.items()}
    cert = {
        "version": "k0.5",
        "schema": "technical_certificate_k05",
        "kind": "TECHNICAL_CERTIFICATE",
        "profile": "P3",
        "config_id": cfg.get("config_id"),
        "occurrence_forms": forms,
        "rule": rule,
        "profiles_version": "k0.5",
        "semantic_model": "AT(LOC_OR_TIME, PRED(ENTITY))+sorts",
        "hashes_sha256": hashes,
        "properties": {
            "M0": live["M0"],
            "M1": live["M1"],
            "M2": live["M2"],
            "M2_status": live.get("M2_status"),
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
        },
    }
    return {"cert": cert, "live": live, "L": L, "cfg": cfg}


def verify_bundle(root: Path, cert: dict) -> dict:
    failures = []
    root = Path(root)
    if not isinstance(cert, dict):
        return {"verdict": "REJECT", "failures": ["cert_not_object"]}

    try:
        pack = compute_expected(root, write_language=False)
    except Exception as e:
        return {"verdict": "REJECT", "failures": [f"bundle_load:{e}"]}
    expected = pack["cert"]

    # integral compare of structure
    if set(cert.keys()) != set(expected.keys()):
        failures.append(f"keys_mismatch:{sorted(set(cert)^set(expected))}")
    for k, allowed in ALLOWED.items():
        if cert.get(k) not in allowed:
            failures.append(f"field_invalid:{k}:{cert.get(k)}")
    # no extra hashes
    if set((cert.get("hashes_sha256") or {})) != set(CANONICAL_HASHES):
        failures.append("hashes_keys_mismatch")
    # type checks on properties
    props = cert.get("properties") or {}
    for k, typ in PROP_TYPES.items():
        if k not in props:
            failures.append(f"prop_missing:{k}")
            continue
        val = props[k]
        if isinstance(typ, tuple):
            if not isinstance(val, typ):
                failures.append(f"prop_type:{k}:{type(val).__name__}")
        else:
            if type(val) is not typ and not (typ is float and type(val) is int and type(val) is not bool):
                # bool must be exact bool
                if typ is bool and type(val) is not bool:
                    failures.append(f"prop_type:{k}:need_bool")
                elif typ is not bool and not isinstance(val, typ):
                    failures.append(f"prop_type:{k}")
    if not deep_equal(cert, expected):
        # detail mismatches
        for k in expected:
            if k not in cert or not deep_equal(cert.get(k), expected[k]):
                failures.append(f"mismatch:{k}")
    # profile lock: cannot certify P1/P2
    if cert.get("profile") != pack["cfg"].get("profile"):
        failures.append("profile_vs_config")

    return {
        "verdict": "REJECT" if failures else "OK",
        "failures": failures,
        "live": {k: pack["live"].get(k) for k in ("M0", "M2", "M3", "M4", "M4_status", "B", "B_kind")},
    }


def build_editorial() -> dict:
    return {
        "kind": "EDITORIAL_ATTESTATION",
        "status": "PENDING",
        "LEVEL_B_FULL": None,
        "LEVEL_C": None,
        "LOCK": None,
        "note": "Non auto-approvata dal certificatore tecnico",
    }


def real_tamper_tests(root: Path, good: dict) -> list[dict]:
    out = []

    def check(cid, mutate):
        c = json.loads(json.dumps(good))
        mutate(c)
        r = verify_bundle(root, c)
        out.append({"id": cid, "rejected": r["verdict"] == "REJECT", "failures": r["failures"][:6]})

    check("version_BOGUS", lambda c: c.update(version="BOGUS"))
    check("schema_BOGUS", lambda c: c.update(schema="BOGUS"))
    check("semantic_BOGUS", lambda c: c.update(semantic_model="BOGUS"))
    check("profiles_BOGUS", lambda c: c.update(profiles_version="BOGUS"))
    check("schema_missing", lambda c: c.pop("schema", None))
    check("extra_hash", lambda c: c["hashes_sha256"].update(extra="0" * 64))
    check("True_as_1", lambda c: c["properties"].update(M4=1))
    check("profile_P1", lambda c: c.update(profile="P1"))
    check("B_999", lambda c: c["properties"].update(B=999))
    with tempfile.TemporaryDirectory() as td:
        work = Path(td) / "w"
        shutil.copytree(root, work, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "results_k0*_frozen", ".git"))
        p = work / "lexobj" / "data" / "READINGS.jsonl"
        p.write_text(p.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        r = verify_bundle(work, good)
        out.append({"id": "file_tamper", "rejected": r["verdict"] == "REJECT", "failures": r["failures"][:6]})
    return out


def main() -> int:
    pack = compute_expected(ROOT, write_language=True)
    # rewrite hashes after language
    pack = compute_expected(ROOT, write_language=True)
    cert = pack["cert"]
    (ROOT / "certificate" / "UNIVERSE_CERTIFICATE.json").write_text(json.dumps(cert, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    # final hash pass
    pack = compute_expected(ROOT, write_language=True)
    cert = pack["cert"]
    (ROOT / "certificate" / "UNIVERSE_CERTIFICATE.json").write_text(json.dumps(cert, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    editorial = build_editorial()
    (ROOT / "certificate" / "EDITORIAL_ATTESTATION.json").write_text(json.dumps(editorial, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    live = verify_bundle(ROOT, cert)
    tampers = real_tamper_tests(ROOT, cert)
    all_rej = all(t["rejected"] for t in tampers)
    report = {
        "live_verify": live,
        "tampers": tampers,
        "all_tampers_rejected": all_rej,
        "fail_closed": live["verdict"] == "OK" and all_rej,
        "editorial": editorial,
        "props": cert["properties"],
    }
    (ROOT / "results" / "CERTIFICATE_VERIFY.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "live": live["verdict"],
        "fail_closed": report["fail_closed"],
        "M2": cert["properties"]["M2"],
        "M3": cert["properties"]["M3"],
        "M4": cert["properties"]["M4"],
        "B": cert["properties"]["B"],
        "B_kind": cert["properties"]["B_kind"],
    }, indent=2))
    for t in tampers:
        if not t["rejected"]:
            print("TAMPER_FAIL", t)
    return 0 if report["fail_closed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
