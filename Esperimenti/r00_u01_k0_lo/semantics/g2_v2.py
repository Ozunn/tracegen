"""G2 fail-closed: WELL_TYPED vs SEMANTICALLY_LICENSED (LO-03)."""
from __future__ import annotations

from dataclasses import dataclass

KNOWN_PREDICATES = {
    "CHANGE": 1,
    "LAST": 1,
    "ARISE": 1,
    "ATTEND": 1,
    "HEAL": 2,
    "DETACH": 2,
    "FIND": 2,
    "HIDE": 2,
    "BECOME": 2,
    "BE": 2,
    "REQUIRES": 2,
    "EQUIV": 2,
    "CAUSES": 2,
    "CALMS": 1,
    "CONTEMPLATE": 1,
    "APPROACH": 1,
    "ORNAMENT": 2,
    "FEAR": 1,
    "VOICE_OF": 1,
    "SHAME": 2,
    "APPEAR_AS": 2,
    "MANIFEST_IN": 2,
    "STRUGGLE_THROUGH": 2,
    "FOR_LOVE_OF": 1,
    "FREQUENT": 1,
    "THINK": 1,
    "INCLINATION": 1,
    "ABANDON": 1,
    "ATTACHMENT": 1,
    "WITHOUT": 1,
    "EVERY": 1,
}
KNOWN_TYPES = {"ENTITY", "PROPERTY", "REL", "PROCESS", "POLARITY"}
KNOWN_CONSTANTS = {
    "TIME", "SILENCE", "MEMORY", "MIND", "THOUGHT", "DOUBT", "QUIET", "FEAR",
    "SKY", "EARTH", "PATH", "WORLD", "GAZE", "DISTANCE", "WOUND", "STAR",
    "FIREFLY", "GREAT", "HUMILITY", "HUMAN", "HISTORY", "PERFECTION",
    "IMPERFECTION", "INSTANT", "ETERNAL", "GOOD", "BAD_THOUGHT", "BODY",
    "FRAGILE", "NEW", "CARE_N", "CARE_V", "TODAY", "EVERYTHING",
}


@dataclass
class AstNode:
    op: str
    args: tuple


def parse_formula(s: str) -> AstNode | None:
    """Parser minimo NOT(F) | PRED(a,b,...) | CONST."""
    s = s.strip()
    if not s:
        return None
    if "(" not in s:
        return AstNode(s, ())
    name, rest = s.split("(", 1)
    if not rest.endswith(")"):
        return None
    inner = rest[:-1]
    args = []
    depth = 0
    cur = []
    for ch in inner:
        if ch == "(":
            depth += 1
            cur.append(ch)
        elif ch == ")":
            depth -= 1
            cur.append(ch)
        elif ch == "," and depth == 0:
            args.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
    if cur:
        args.append("".join(cur).strip())
    parsed = []
    for a in args:
        p = parse_formula(a)
        if p is None:
            return None
        parsed.append(p)
    return AstNode(name.strip(), tuple(parsed))


def well_typed(node: AstNode | None) -> dict:
    if node is None:
        return {"ok": False, "reason": "parse_fail"}
    if node.op == "NOT":
        if len(node.args) != 1:
            return {"ok": False, "reason": "not_arity"}
        return well_typed(node.args[0])
    if node.op == "AND":
        if len(node.args) < 2:
            return {"ok": False, "reason": "and_arity"}
        for a in node.args:
            r = well_typed(a)
            if not r["ok"]:
                return r
        return {"ok": True}
    if not node.args:
        # constant
        if node.op not in KNOWN_CONSTANTS and node.op not in KNOWN_TYPES:
            return {"ok": False, "reason": f"unknown_constant:{node.op}"}
        return {"ok": True, "kind": "CONST"}
    if node.op not in KNOWN_PREDICATES:
        return {"ok": False, "reason": f"unknown_predicate:{node.op}"}
    arity = KNOWN_PREDICATES[node.op]
    if len(node.args) != arity:
        return {"ok": False, "reason": "arity"}
    for a in node.args:
        r = well_typed(a)
        if not r["ok"]:
            return r
    return {"ok": True, "kind": "PRED", "pred": node.op}


def analyze_formula(formula: str, licensed_preds: set[str] | None = None) -> dict:
    node = parse_formula(formula)
    wt = well_typed(node)
    if not wt.get("ok"):
        return {
            "WELL_TYPED": False,
            "SEMANTICALLY_LICENSED": False,
            "reason": wt.get("reason"),
            "status": "FAIL_IN_DOMAIN",
        }
    licensed_preds = licensed_preds or set(KNOWN_PREDICATES)
    # collect predicates
    preds = []

    def walk(n: AstNode):
        if n.args and n.op not in {"NOT", "AND"}:
            preds.append(n.op)
        for a in n.args:
            walk(a)

    if node:
        walk(node)
    lic = all(p in licensed_preds for p in preds)
    return {
        "WELL_TYPED": True,
        "SEMANTICALLY_LICENSED": lic,
        "predicates": preds,
        "status": "PASS_IN_DOMAIN" if lic else "FAIL_IN_DOMAIN",
        "ast": formula,
    }


def regressions() -> list[dict]:
    cases = [
        ("BOGUS(XYZ)", False),
        ("BE(XYZ,ABC)", False),
        ("NOT(EQUIV(DETACHMENT, FORGETTING))", False),  # DETACHMENT not in constants unless added
        ("CHANGE(TIME)", True),
        ("NOT(HIDE(GAZE, DISTANCE))", True),
        ("BE(SKY, FRAGILE)", True),
        ("HEAL(QUIET, WOUND)", True),
    ]
    # add DETACHMENT/FORGETTING as known for one positive control separately
    out = []
    for f, expect_wt in cases:
        r = analyze_formula(f)
        ok = r["WELL_TYPED"] == expect_wt if f != "NOT(EQUIV(DETACHMENT, FORGETTING))" else (r["WELL_TYPED"] is False)
        out.append({"formula": f, "result": r, "ok": ok})
    # explicit BOGUS
    assert analyze_formula("BOGUS(XYZ)")["WELL_TYPED"] is False
    assert analyze_formula("BE(XYZ,ABC)")["WELL_TYPED"] is False
    return out


if __name__ == "__main__":
    import json
    rows = regressions()
    print(json.dumps({"n": len(rows), "ok": all(x["ok"] for x in rows), "rows": rows}, indent=2))
