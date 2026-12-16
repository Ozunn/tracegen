"""Certificatore K0.6: contenuto linguaggio, min_len, tipi fail-closed, integrity vs book."""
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
    "version": {"k0.6", "k0.5"},
    "schema": {"technical_certificate_k06", "technical_certificate_k05"},
    "kind": {"TECHNICAL_CERTIFICATE"},
    "profiles_version": {"k0.6", "k0.5"},
    "semantic_model": {"AT(LOC_OR_TIME, PRED(ENTITY))+sorts"},
    "profile": {"P3"},
}
CONTRACT_MIN_LEN = 3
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
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) is bool and type(b) is bool and a is b
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(deep_equal(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(deep_equal(x, y) for x, y in zip(a, b))
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and type(a) is not bool and type(b) is not bool:
        return float(a) == float(b)
    return type(a) is type(b) and a == b


def compute_expected(root: Path, write_language: bool = False) -> dict:
    root = Path(root)
    g2_data.set_signatures_path(root / "semantics" / "SIGNATURES_K0.json")
    db = load_db(root / "lexobj" / "data")
    set_db(db)
    cfg = json.loads((root / "book" / "config_k0.json").read_text(encoding="utf-8"))
    if cfg.get("profile") != "P3":
        raise ValueError("profile_not_P3_for_this_certifier")
    if int(cfg.get("min_len", CONTRACT_MIN_LEN)) != CONTRACT_MIN_LEN:
        raise ValueError(f"min_len_contract:{cfg.get('min_len')}")
    occ = occs_from_config(cfg)
    forms = [o["form"] for o in occ]
    fn = closed_fn_for(db)
    # obiettivi espliciti: superfici CLOSED del nucleo (len=N se N==min_len)
    import itertools
    from mcheck.three_valued import TRUE
    targets = []
    for p in itertools.permutations(forms):
        seq = list(p)
        if fn(seq) == TRUE and len(seq) >= CONTRACT_MIN_LEN:
            targets.append(" ".join(seq))
    targets = sorted(set(targets))
    live = analyze_config(occ, fn, pages=cfg["pages"], target_surfaces=targets, allow_post_closure=False)
    L = compile_L(db)
    if write_language:
        (root / "results").mkdir(exist_ok=True)
        (root / "results" / "LANGUAGE_K0.json").write_text(
            json.dumps(L, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    an = analyze_sequence(db, forms)
    rule = "R_LOC_UNACC_N" if an.get("construction") == "LOC" else "R_FLEX_INDEF_V1_ADV"
    hashes = {k: sha_file(root / rel) for k, rel in CANONICAL_HASHES.items()}
    cert = {
        "version": "k0.6",
        "schema": "technical_certificate_k06",
        "kind": "TECHNICAL_CERTIFICATE",
        "profile": "P3",
        "config_id": cfg.get("config_id"),
        "occurrence_forms": forms,
        "rule": rule,
        "profiles_version": "k0.6",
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
            "min_len": CONTRACT_MIN_LEN,
            "L_closed_n": L["n_closed"],
        },
    }
    return {"cert": cert, "live": live, "L": L, "cfg": cfg}


def verify_bundle(root: Path, cert) -> dict:
    failures = []
    root = Path(root)
    if not isinstance(cert, dict):
        return {"verdict": "REJECT", "integrity": "REJECT", "book_certified": False, "failures": ["cert_not_object"]}

    # type validation first (no TypeError)
    for k in ("version", "schema", "kind", "profile", "profiles_version", "semantic_model"):
        if k in cert and not isinstance(cert[k], str):
            failures.append(f"type:{k}:{type(cert[k]).__name__}")
    if "hashes_sha256" in cert and not isinstance(cert.get("hashes_sha256"), dict):
        failures.append(f"type:hashes_sha256:{type(cert.get('hashes_sha256')).__name__}")
    if "properties" in cert and not isinstance(cert.get("properties"), dict):
        failures.append(f"type:properties:{type(cert.get('properties')).__name__}")
    if failures:
        return {"verdict": "REJECT", "integrity": "REJECT", "book_certified": False, "failures": failures}

    try:
        pack = compute_expected(root, write_language=False)
    except Exception as e:
        return {"verdict": "REJECT", "integrity": "REJECT", "book_certified": False, "failures": [f"bundle_load:{e}"]}

    expected = pack["cert"]
    L_live = pack["L"]

    # config contract
    if int(pack["cfg"].get("min_len", CONTRACT_MIN_LEN)) != CONTRACT_MIN_LEN:
        failures.append(f"config_min_len:{pack['cfg'].get('min_len')}")

    if set(cert.keys()) != set(expected.keys()):
        failures.append(f"keys_mismatch:{sorted(set(cert) ^ set(expected))}")
    for k, allowed in ALLOWED.items():
        if cert.get(k) not in allowed:
            failures.append(f"field_invalid:{k}:{cert.get(k)}")

    hashes = cert.get("hashes_sha256") or {}
    if set(hashes) != set(CANONICAL_HASHES):
        failures.append("hashes_keys_mismatch")

    props = cert.get("properties") or {}
    for k, typ in PROP_TYPES.items():
        if k not in props:
            failures.append(f"prop_missing:{k}")
            continue
        val = props[k]
        if isinstance(typ, tuple):
            if not isinstance(val, typ):
                failures.append(f"prop_type:{k}")
        elif typ is bool:
            if type(val) is not bool:
                failures.append(f"prop_type:{k}:need_bool")
        elif typ is float:
            if type(val) not in (int, float) or type(val) is bool:
                failures.append(f"prop_type:{k}")
        elif type(val) is not typ:
            failures.append(f"prop_type:{k}")

    # language content vs recompiled
    lang_path = root / "results" / "LANGUAGE_K0.json"
    try:
        lang_file = json.loads(lang_path.read_text(encoding="utf-8"))
    except Exception:
        lang_file = None
        failures.append("language_unreadable")
    if lang_file is not None and not deep_equal(lang_file, L_live):
        failures.append("language_content_mismatch")

    if not deep_equal(cert, expected):
        for k in expected:
            if k not in cert or not deep_equal(cert.get(k), expected[k]):
                failures.append(f"mismatch:{k}")

    if cert.get("profile") != pack["cfg"].get("profile"):
        failures.append("profile_vs_config")

    integrity = "REJECT" if failures else "OK"
    props_ok = bool(
        integrity == "OK"
        and props.get("M0") is True
        and props.get("M2") is True
        and props.get("M3") is True
        and props.get("M4") is True
    )
    return {
        "verdict": "REJECT" if failures else "OK",
        "integrity": integrity,
        "book_certified": props_ok,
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
    check("version_list", lambda c: c.update(version=["k0.6"]))
    check("hashes_number", lambda c: c.update(hashes_sha256=3))
    with tempfile.TemporaryDirectory() as td:
        work = Path(td) / "w"
        shutil.copytree(root, work, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "results_k0*_frozen", ".git"))
        p = work / "lexobj" / "data" / "READINGS.jsonl"
        p.write_text(p.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        r = verify_bundle(work, good)
        out.append({"id": "file_tamper", "rejected": r["verdict"] == "REJECT", "failures": r["failures"][:6]})
        # language emptied with hash updated
        lang = work / "results" / "LANGUAGE_K0.json"
        # restore readings for isolated language test
        shutil.copy(root / "lexobj" / "data" / "READINGS.jsonl", p)
        lang.write_text("{}\n", encoding="utf-8")
        c = json.loads(json.dumps(good))
        c["hashes_sha256"]["language"] = hashlib.sha256(lang.read_bytes()).hexdigest()
        r2 = verify_bundle(work, c)
        out.append({"id": "language_empty_hash_ok", "rejected": r2["verdict"] == "REJECT", "failures": r2["failures"][:6]})
    return out


def main() -> int:
    pack = compute_expected(ROOT, write_language=True)
    pack = compute_expected(ROOT, write_language=True)
    cert = pack["cert"]
    (ROOT / "certificate" / "UNIVERSE_CERTIFICATE.json").write_text(
        json.dumps(cert, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    pack = compute_expected(ROOT, write_language=True)
    cert = pack["cert"]
    (ROOT / "certificate" / "UNIVERSE_CERTIFICATE.json").write_text(
        json.dumps(cert, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    editorial = build_editorial()
    (ROOT / "certificate" / "EDITORIAL_ATTESTATION.json").write_text(
        json.dumps(editorial, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    live = verify_bundle(ROOT, cert)
    tampers = real_tamper_tests(ROOT, cert)
    all_rej = all(t["rejected"] for t in tampers)
    report = {
        "live_verify": live,
        "tampers": tampers,
        "all_tampers_rejected": all_rej,
        "fail_closed": live["verdict"] == "OK" and all_rej,
        "integrity": live.get("integrity"),
        "book_certified": live.get("book_certified"),
        "editorial": editorial,
        "props": cert["properties"],
    }
    (ROOT / "results" / "CERTIFICATE_VERIFY.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "live": live["verdict"],
        "integrity": live.get("integrity"),
        "book_certified": live.get("book_certified"),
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
