"""G2 tipizzato K0.2 — firme reali; None != insieme vuoto."""
from __future__ import annotations

import re
from dataclasses import dataclass

# tipi
PROP, TIME, ENTITY, EVENT = "PROP", "TIME", "ENTITY", "EVENT"

SIGNATURES = {
    "NOT": ([PROP], PROP),
    "AND": ([PROP, PROP], PROP),
    "AT": ([TIME, PROP], PROP),
    "CHANGE": ([ENTITY], PROP),
    "ARISE": ([ENTITY], PROP),
    "LAST": ([ENTITY], PROP),
    "ATTEND": ([ENTITY], PROP),
    "HEAL": ([ENTITY, ENTITY], PROP),
    "BE": ([ENTITY, ENTITY], PROP),
}

CONST_TYPES = {
    "EVERYTHING": ENTITY,
    "TODAY": TIME,
    "TIME": ENTITY,
    "SKY": ENTITY,
    "WOUND": ENTITY,
    "QUIET": ENTITY,
    "GAZE": ENTITY,
    "DISTANCE": ENTITY,
    "MIND": ENTITY,
    "THOUGHT": ENTITY,
}


@dataclass
class Node:
    op: str
    args: tuple


def parse_formula(s: str) -> Node | None:
    s = s.strip()
    if not s or s.endswith(",") or ",)" in s or s.endswith("(,"):
        return None
    if re.search(r",\s*\)", s) or re.search(r"\(\s*,", s):
        return None
    if "(" not in s:
        return Node(s, ())
    if not s.endswith(")"):
        return None
    name, rest = s.split("(", 1)
    inner = rest[:-1]
    if inner.strip() == "":
        return Node(name.strip(), ())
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
    return Node(name.strip(), tuple(parsed))


def infer_type(node: Node) -> str | None:
    if not node.args:
        return CONST_TYPES.get(node.op)
    sig = SIGNATURES.get(node.op)
    if sig is None:
        return None
    arg_types, ret = sig
    if len(node.args) != len(arg_types):
        return None
    for a, expected in zip(node.args, arg_types):
        got = infer_type(a)
        if got != expected:
            return None
    return ret


def analyze_formula(formula: str, licensed_preds: set[str] | None = None) -> dict:
    """licensed_preds=None → usa default K0; licensed_preds=set() → nessuno autorizzato."""
    node = parse_formula(formula)
    if node is None:
        return {"WELL_FORMED": False, "WELL_TYPED": False, "SEMANTICALLY_LICENSED": False, "status": "INCOMPATIBLE", "reason": "malformed"}
    typ = infer_type(node)
    if typ is None:
        return {"WELL_FORMED": True, "WELL_TYPED": False, "SEMANTICALLY_LICENSED": False, "status": "INCOMPATIBLE", "reason": "type_error"}
    if typ != PROP:
        return {"WELL_FORMED": True, "WELL_TYPED": False, "SEMANTICALLY_LICENSED": False, "status": "INCOMPATIBLE", "reason": "not_prop"}

    preds = []

    def walk(n: Node):
        if n.args:
            preds.append(n.op)
            for a in n.args:
                walk(a)

    walk(node)
    if licensed_preds is None:
        allowed = set(SIGNATURES) - {"NOT", "AND", "AT", "BE"}
        allowed |= {"CHANGE", "ARISE", "LAST", "ATTEND", "HEAL"}
    else:
        allowed = licensed_preds  # empty set means none licensed
    lic = all(p in allowed or p in {"NOT", "AND", "AT"} for p in preds)
    return {
        "WELL_FORMED": True,
        "WELL_TYPED": True,
        "SEMANTICALLY_LICENSED": lic,
        "type": typ,
        "predicates": preds,
        "status": "PASS_IN_DOMAIN" if lic else "INCOMPATIBLE",
        "formula": formula,
    }


def regressions() -> list[dict]:
    cases = [
        ("NOT(TODAY)", False),
        ("AND(TIME,SKY)", False),
        ("CHANGE(TIME,)", False),
        ("BE(TODAY,EVERYTHING)", False),
        ("CHANGE(HEAL(TIME,WOUND))", False),
        ("AT(TODAY, CHANGE(EVERYTHING))", True),
        ("AT(TODAY, ARISE(EVERYTHING))", True),
        ("AT(TODAY, LAST(EVERYTHING))", True),
        ("BOGUS(XYZ)", False),
    ]
    rows = []
    for f, expect_ok in cases:
        r = analyze_formula(f)
        ok = (r["WELL_TYPED"] and r["SEMANTICALLY_LICENSED"]) == expect_ok if expect_ok else (not r["WELL_TYPED"] or not r.get("WELL_FORMED", True) or not r["SEMANTICALLY_LICENSED"])
        # for negative expect: must fail typed or formed
        if not expect_ok:
            ok = not (r.get("WELL_TYPED") and r.get("SEMANTICALLY_LICENSED") and r.get("WELL_FORMED"))
        rows.append({"formula": f, "result": r, "ok": ok})
    # empty license set must not license CHANGE
    r_empty = analyze_formula("AT(TODAY, CHANGE(EVERYTHING))", licensed_preds=set())
    rows.append({"formula": "empty_license", "ok": r_empty["SEMANTICALLY_LICENSED"] is False, "result": r_empty})
    return rows


if __name__ == "__main__":
    import json
    rows = regressions()
    print(json.dumps({"passed": sum(1 for r in rows if r["ok"]), "n": len(rows), "rows": rows}, indent=2, ensure_ascii=False))
