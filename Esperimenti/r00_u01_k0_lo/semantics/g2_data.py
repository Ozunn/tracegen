"""G2 K0.4: firme dal bundle; sort selectionali; costanti != applicazioni 0-arie."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_SIG_OVERRIDE: Path | None = None


def set_signatures_path(path: Path | None) -> None:
    global _SIG_OVERRIDE
    _SIG_OVERRIDE = path


def load_signatures(path: Path | None = None) -> dict:
    p = path or _SIG_OVERRIDE or (ROOT / "semantics" / "SIGNATURES_K0.json")
    return json.loads(Path(p).read_text(encoding="utf-8"))


@dataclass
class Node:
    op: str
    args: tuple
    from_parens: bool = False


def parse_formula(s: str) -> Node | None:
    s = s.strip()
    if not s or re.search(r",\s*\)", s) or re.search(r"\(\s*,", s) or s.endswith(",") or s.endswith("(,"):
        return None
    if "(" not in s:
        return Node(s, (), from_parens=False)
    if not s.endswith(")"):
        return None
    name, rest = s.split("(", 1)
    inner = rest[:-1]
    name = name.strip()
    if inner.strip() == "":
        return Node(name, (), from_parens=True)
    args, depth, cur = [], 0, []
    for ch in inner:
        if ch == "(":
            depth += 1
            cur.append(ch)
        elif ch == ")":
            depth -= 1
            cur.append(ch)
        elif ch == "," and depth == 0:
            part = "".join(cur).strip()
            if not part:
                return None
            args.append(part)
            cur = []
        else:
            cur.append(ch)
    part = "".join(cur).strip()
    if not part:
        return None
    args.append(part)
    parsed = []
    for a in args:
        p = parse_formula(a)
        if p is None:
            return None
        parsed.append(p)
    return Node(name, tuple(parsed), from_parens=True)


def _const_type(name: str, sig: dict) -> str | None:
    c = sig["constants"].get(name)
    if c is None:
        return None
    if isinstance(c, str):
        return c
    return c.get("type")


def _const_sort(name: str, sig: dict) -> str | None:
    c = sig["constants"].get(name)
    if c is None:
        return None
    if isinstance(c, dict):
        return c.get("sort")
    return None


def _compat(got: str | None, expected: str, aliases: dict) -> bool:
    if got is None:
        return False
    if expected == got:
        return True
    alts = aliases.get(expected)
    return bool(alts and got in alts)


def infer_type(node: Node, sig: dict) -> str | None:
    ops, aliases = sig["operators"], sig.get("type_aliases") or {}
    allow0 = sig.get("allow_zero_arg_application", False)
    if not node.args:
        if node.from_parens and not allow0:
            if node.op in ops and len(ops[node.op]["args"]) == 0:
                return ops[node.op]["result"]
            return None
        return _const_type(node.op, sig)
    if node.op not in ops:
        return None
    spec = ops[node.op]
    if len(node.args) != len(spec["args"]):
        return None
    for a, exp in zip(node.args, spec["args"]):
        got = infer_type(a, sig)
        if not _compat(got, exp, aliases):
            return None
    return spec["result"]


def _selectional_ok(node: Node, sig: dict) -> bool:
    ops = sig["operators"]
    if not node.args:
        return True
    spec = ops.get(node.op) or {}
    sorts = spec.get("arg0_sorts")
    if sorts and node.args:
        leaf = node.args[0]
        if leaf.args:
            return False
        got = _const_sort(leaf.op, sig)
        if got not in sorts:
            return False
    for a in node.args:
        if a.args and not _selectional_ok(a, sig):
            return False
    return True


def analyze_formula(formula: str, licensed_preds: set[str] | None = None, db=None, sig_path: Path | None = None) -> dict:
    sig = load_signatures(sig_path)
    node = parse_formula(formula)
    if node is None:
        return {"WELL_FORMED": False, "WELL_TYPED": False, "SEMANTICALLY_LICENSED": False, "status": "INCOMPATIBLE", "reason": "malformed"}
    typ = infer_type(node, sig)
    if typ is None:
        return {"WELL_FORMED": True, "WELL_TYPED": False, "SEMANTICALLY_LICENSED": False, "status": "INCOMPATIBLE", "reason": "type_error"}
    if typ != "PROP":
        return {"WELL_FORMED": True, "WELL_TYPED": False, "SEMANTICALLY_LICENSED": False, "status": "INCOMPATIBLE", "reason": "not_prop"}
    preds = []

    def walk(n: Node):
        if n.args:
            preds.append(n.op)
            for a in n.args:
                walk(a)

    walk(node)
    allowed = set(sig.get("licensed_preds_default") or []) if licensed_preds is None else licensed_preds
    connectives = {"NOT", "AND", "AT"}
    pred_ok = all(p in allowed or p in connectives for p in preds)
    sel_ok = _selectional_ok(node, sig)
    lic = pred_ok and sel_ok
    return {
        "WELL_FORMED": True,
        "WELL_TYPED": True,
        "SEMANTICALLY_LICENSED": lic,
        "METAPHORICALLY_LICENSED": False,
        "type": typ,
        "predicates": preds,
        "status": "PASS_IN_DOMAIN" if lic else "INCOMPATIBLE",
        "reason": None if lic else ("selectional" if pred_ok else "pred_not_licensed"),
        "formula": formula,
    }


def formula_candidates(db, verb, subj, adv) -> list[tuple[str, dict]]:
    """Enumera sensi verb×subj×adv coerenti."""
    from lexobj.loader_v3 import get_sense
    out = []
    for vsid in verb.get("sense_ids") or []:
        for ssid in subj.get("sense_ids") or []:
            for asid in adv.get("sense_ids") or []:
                vs, ss, as_ = get_sense(db, vsid), get_sense(db, ssid), get_sense(db, asid)
                if not vs or not ss or not as_:
                    continue
                if vs.get("constant"):
                    continue
                pred = vs.get("predicate")
                if not pred:
                    continue
                if not ss.get("constant") or not as_.get("constant"):
                    continue
                if as_.get("result_type") not in {"TIME", "LOC"}:
                    continue
                req = as_.get("scope_required")
                if req and adv.get("scope") != req:
                    continue
                formula = f"AT({as_['predicate']}, {pred}({ss['predicate']}))"
                out.append((formula, {"verb_sense": vsid, "subj_sense": ssid, "adv_sense": asid, "frame_candidates": list(verb.get("frame_ids") or [])}))
    return out


def formula_from_senses(db, verb, subj, adv):
    cands = formula_candidates(db, verb, subj, adv)
    if not cands:
        return None, "no_sense_combo"
    # prefer first licensed
    for formula, meta in cands:
        g2 = analyze_formula(formula, db=db)
        if g2.get("WELL_TYPED") and g2.get("SEMANTICALLY_LICENSED"):
            return formula, None
    return cands[0][0], "no_licensed_sense_combo"


def regressions() -> list[dict]:
    cases = [
        ("NOT(TODAY)", False),
        ("CHANGE(TIME())", False),
        ("AT(TODAY, CHANGE(EVERYTHING))", True),
        ("AT(INSIDE, ARISE(QUIET))", True),
        ("AT(TODAY, ATTEND(EVERYTHING))", False),
        ("AT(TODAY, LAST(EVERYTHING))", True),
    ]
    rows = []
    for f, expect in cases:
        r = analyze_formula(f)
        ok_now = bool(r.get("WELL_FORMED") and r.get("WELL_TYPED") and r.get("SEMANTICALLY_LICENSED"))
        rows.append({"formula": f, "ok": ok_now == expect, "result": r})
    return rows


if __name__ == "__main__":
    import json as _json
    rows = regressions()
    print(_json.dumps({"passed": sum(1 for r in rows if r["ok"]), "n": len(rows)}, indent=2))
