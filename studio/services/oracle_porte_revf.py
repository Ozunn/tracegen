"""Porta A, REV.F. I pezzi arrivano dal serbatoio strutturato, non dal PDF.

Ogni frammento viene letto per intero. Poi restano solo gli incroci
in cui soggetto, predicato e oggetto sono compatibili.
UNKNOWN non entra. Non e il libro e non e un LOCK.
"""
from __future__ import annotations

import hashlib
import json
import zipfile
from functools import lru_cache
from pathlib import Path
from typing import Any

from studio.services import oracle_porte_context as Ctx
from studio.services import oracle_porte_verify as V

ROOT = Path(__file__).resolve().parents[2]
LAB = ROOT / "Esperimenti" / "oracolo_porte"
SNAP = LAB / "serbatoio" / "porta_A_100.json"
EDITION = "PORTE-REVF-20261215"
ROLES = ("SQUARE", "TRIANGLE", "CIRCLE")
_SYMBOL = {"square": "SQUARE", "triangle": "TRIANGLE", "circle": "CIRCLE"}
_CACHE: dict[str, Any] = {}


def clear_cache() -> None:
    _CACHE.clear()
    _govern_cached.cache_clear()
    Ctx.clear_cache()


def _zip_path() -> Path | None:
    found = [
        ROOT / "Must review" / "da smistare" / "Tracegen_D4_RevC_24_Porte.zip",
        ROOT / "Must review" / "Tracegen_D4_RevC_24_Porte.zip",
    ]
    return next((path for path in found if path.is_file()), None)


def source_rows() -> dict[str, Any]:
    path = _zip_path()
    if path is None:
        return {"ok": False, "rows": [], "plain": "Manca lo ZIP del serbatoio originale."}
    blob = path.read_bytes()
    rows = []
    with zipfile.ZipFile(path) as archive:
        for line in archive.read("frammenti.jsonl").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            text = str(row["text"])
            digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
            if digest != row["sha256"]:
                return {"ok": False, "rows": [], "plain": "Un pezzo del serbatoio non torna."}
            if row.get("family") != "A":
                continue
            rows.append({
                "source_id": row["id"],
                "letter": "A",
                "role": _SYMBOL[str(row["symbol"])],
                "source_number": int(row["number"]),
                "text": text,
                "structure": row.get("structure") or "",
            })
    return {
        "ok": True,
        "rows": rows,
        "zip_sha256": hashlib.sha256(blob).hexdigest(),
        "pdf_extracted": False,
    }


@lru_cache(maxsize=8192)
def _govern_cached(lemma: str, text: str) -> tuple[str, str, int]:
    governed = V._government(lemma, text, lemma)
    semantic = "SEMANTIC_UNKNOWN"
    if governed["state"] == "PASS":
        semantic = V._semantic(text, list(governed["types"]))
    return str(governed["state"]), semantic, int(governed["patterns"])


def _govern(profile: dict[str, Any], text: str) -> tuple[str, str, int]:
    state, semantic, patterns = _govern_cached(str(profile.get("governor") or ""), text)
    fallback = str(profile.get("fallback") or "")
    if state != "PASS" and fallback:
        other = _govern_cached(fallback, text)
        if other[0] == "PASS" or (state == "UNKNOWN" and other[0] != "UNKNOWN"):
            return other
    return state, semantic, patterns


def judge_profiles(square: dict[str, Any], triangle: dict[str, Any], circle: dict[str, Any], circle_text: str) -> dict[str, Any]:
    reasons: list[str] = []
    unknown: list[str] = []
    if square.get("function") != "nominal" or square.get("closes") or square.get("person") != "3":
        reasons.append("soggetto")
    if triangle.get("function") != "predicate" or triangle.get("closes") or triangle.get("mood") != "Ind":
        reasons.append("predicato")
    if circle.get("function") != "nominal" or not circle.get("closes"):
        reasons.append("oggetto")
    if "internal" in {square.get("boundary"), triangle.get("boundary"), circle.get("boundary")}:
        reasons.append("frase")
    if square.get("function") == "nominal" and triangle.get("function") == "predicate":
        if square.get("number") and triangle.get("number") and square["number"] != triangle["number"]:
            reasons.append("accordo")
        if triangle.get("person") and triangle["person"] != "3":
            reasons.append("accordo")
        if not square.get("number") or not triangle.get("number") or not triangle.get("person"):
            unknown.append("accordo")
    semantic = "SEMANTIC_UNKNOWN"
    patterns = 0
    if "predicato" not in reasons and "oggetto" not in reasons and triangle.get("governor"):
        state, semantic, patterns = _govern(triangle, circle_text)
        if state == "UNKNOWN":
            unknown.append("scheda")
        elif state != "PASS":
            reasons.append("reggenza")
    if reasons:
        formal = "FORMAL_FAIL"
    elif unknown:
        formal = "FORMAL_UNKNOWN"
    else:
        formal = "FORMAL_PASS"
    return {
        "formal": formal,
        "formal_reasons": reasons,
        "unknown_reasons": unknown,
        "semantic": semantic,
        "tpas_patterns": patterns,
        "admitted": formal == "FORMAL_PASS" and semantic != "SEMANTIC_FAIL",
        "approved": False,
        "philosophy_certified": False,
    }


def judge_texts(square: str, triangle: str, circle: str) -> dict[str, Any]:
    return judge_profiles(Ctx.analyze(square), Ctx.analyze(triangle), Ctx.analyze(circle), circle)


def _one(rows: list[dict[str, Any]], key) -> list[dict[str, Any]]:
    best: dict[Any, dict[str, Any]] = {}
    for row in rows:
        mark = key(row)
        old = best.get(mark)
        rank = (int(row["profile"].get("fillers") or 0), len(row["text"]), int(row["source_number"]))
        if old is None or rank < old["_rank"]:
            row = dict(row)
            row["_rank"] = rank
            best[mark] = row
    return list(best.values())


def _shrink(triangles: list[dict[str, Any]], circles: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    tris = list(triangles)
    circ = list(circles)

    def ok(tri: dict[str, Any], item: dict[str, Any]) -> bool:
        fake_square = {"function": "nominal", "closes": False, "person": "3", "number": tri["profile"].get("number"), "boundary": ""}
        verdict = judge_profiles(fake_square, tri["profile"], item["profile"], item["text"])
        return bool(verdict["admitted"])

    tris = [tri for tri in tris if any(ok(tri, item) for item in circ)]
    circ = [item for item in circ if any(ok(tri, item) for tri in tris)]
    while tris and circ:
        inter: set[str] | None = None
        for tri in tris:
            got = {item["source_id"] for item in circ if ok(tri, item)}
            inter = got if inter is None else inter & got
        inter = inter or set()
        if len(inter) == len(circ):
            break
        base = len(tris) * len(inter)
        drop = None
        best = base
        for tri in tris:
            others = [item for item in tris if item["source_id"] != tri["source_id"]]
            shared: set[str] | None = None
            for item in others:
                got = {row["source_id"] for row in circ if ok(item, row)}
                shared = got if shared is None else shared & got
            prod = len(others) * len(shared or set())
            if prod > best:
                best = prod
                drop = tri["source_id"]
        if drop is None:
            circ = [item for item in circ if item["source_id"] in inter]
            break
        tris = [item for item in tris if item["source_id"] != drop]
    return tris, circ


def _cap(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows = sorted(rows, key=lambda row: (str(row["profile"].get("head") or ""), int(row["source_number"])))
    return rows[:100]


def _renumber(rows: list[dict[str, Any]], role: str) -> list[dict[str, Any]]:
    done = []
    for number, row in enumerate(rows, start=1):
        done.append({
            "id": f"REVF-A-{role}-{number:03d}",
            "letter": "A",
            "role": role,
            "number": number,
            "text": row["text"],
            "source_id": row["source_id"],
            "source_number": row["source_number"],
            "function": row["profile"].get("function"),
            "head": row["profile"].get("head") or "",
            "governor": row["profile"].get("governor") or "",
            "number_feat": row["profile"].get("number") or "",
            "person": row["profile"].get("person") or "",
            "particles": list(row["profile"].get("particles") or []),
            "blocked_verbs": list(row["profile"].get("blocked_verbs") or []),
        })
    return done


def _digest(roles: dict[str, list[dict[str, Any]]]) -> str:
    payload = [[role, row["number"], row["text"]] for role in ROLES for row in roles[role]]
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def build() -> dict[str, Any]:
    loaded = source_rows()
    if not loaded["ok"]:
        return loaded
    pooled: dict[str, list[dict[str, Any]]] = {role: [] for role in ROLES}
    for row in loaded["rows"]:
        row["profile"] = Ctx.analyze(row["text"])
        pooled[row["role"]].append(row)
    squares = [row for row in pooled["SQUARE"] if row["profile"].get("function") == "nominal" and not row["profile"].get("closes")]
    triangles = [row for row in pooled["TRIANGLE"] if row["profile"].get("function") == "predicate" and not row["profile"].get("closes")]
    circles = [row for row in pooled["CIRCLE"] if row["profile"].get("function") == "nominal" and row["profile"].get("closes")]
    before = (len(squares), len(triangles), len(circles))
    squares = _one(squares, lambda row: row["profile"].get("head"))
    triangles = _one(triangles, lambda row: (row["profile"].get("governor"), tuple(row["profile"].get("particles") or [])))
    circles = _one(circles, lambda row: row["profile"].get("head"))
    probe = circles[0]["text"] if circles else ""
    gaps = sorted({
        str(row["profile"].get("governor") or "")
        for row in triangles
        if probe and _govern(row["profile"], probe)[2] == 0
    })
    best: tuple[int, list, list, list] | None = None
    for number in ("sg", "pl"):
        group_s = [row for row in squares if row["profile"].get("number") == number and row["profile"].get("person") == "3"]
        group_t = [row for row in triangles if row["profile"].get("number") == number and row["profile"].get("person") == "3"]
        kept_t, kept_c = _shrink(group_t, circles)
        prod = len(group_s) * len(kept_t) * len(kept_c)
        if best is None or prod > best[0]:
            best = (prod, group_s, kept_t, kept_c)
    _prod, squares, triangles, circles = best or (0, [], [], [])
    square_heads = {row["profile"].get("head") for row in squares}
    overlap = [row for row in circles if row["profile"].get("head") in square_heads]
    removed_overlap = 0
    if overlap and len(circles) - len(overlap) > 0:
        removed_overlap = len(overlap)
        circles = [row for row in circles if row["profile"].get("head") not in square_heads]
    roles = {
        "SQUARE": _renumber(_cap(squares), "SQUARE"),
        "TRIANGLE": _renumber(_cap(triangles), "TRIANGLE"),
        "CIRCLE": _renumber(_cap(circles), "CIRCLE"),
    }
    if SNAP.is_file():
        previous = json.loads(SNAP.read_text(encoding="utf-8"))
        if not str(previous.get("edition") or "").startswith("PORTE-REVF"):
            backup = SNAP.with_name("porta_A_100_reve.json")
            if not backup.is_file():
                backup.write_text(SNAP.read_text(encoding="utf-8"), encoding="utf-8")
    report = {
        "edition": EDITION,
        "letter": "A",
        "approved": False,
        "certified": False,
        "lock": False,
        "current": False,
        "philosophy_certified": False,
        "pdf_extracted": False,
        "zip_sha256": loaded["zip_sha256"],
        "snapshot_sha256": _digest(roles),
        "sizes": [len(roles[role]) for role in ROLES],
        "eligible_before_diversity": list(before),
        "conceptual_overlap_removed": removed_overlap,
        "missing_cards": gaps,
        "source": "Tracegen_D4_RevC_24_Porte.zip:frammenti.jsonl",
        "tpas_license": "CC BY-NC 4.0 non inclusa: resta nel file locale gia autorizzato",
        "plain": "Porta A ricontrollata sui pezzi originali. Non e il libro.",
    }
    SNAP.parent.mkdir(parents=True, exist_ok=True)
    SNAP.write_text(json.dumps({"report": report, "roles": roles}, ensure_ascii=False, indent=2), encoding="utf-8")
    _CACHE.clear()
    return report


def snapshot() -> dict[str, Any]:
    if _CACHE.get("data") is None:
        if not SNAP.is_file():
            build()
        _CACHE["data"] = json.loads(SNAP.read_text(encoding="utf-8"))
    return _CACHE["data"]


def bank(role: str) -> list[dict[str, Any]]:
    return list(snapshot()["roles"].get(role) or [])


def read_sentence(parts: list[str]) -> dict[str, Any]:
    verdict = judge_texts(parts[0], parts[1], parts[2])
    legal = bool(verdict["admitted"])
    if not legal:
        plain = "Questi tre pezzi non stanno bene insieme."
    elif verdict["semantic"] != "SEMANTIC_PASS":
        plain = "Frase possibile. Il senso non è verificato. Non è il libro."
    else:
        plain = "Frase possibile. Il senso non è una certificazione. Non è il libro."
    return {
        "legal": legal,
        "parts": list(parts),
        "text": " ".join(parts),
        "formal": verdict["formal"],
        "semantic": verdict["semantic"],
        "plain": plain,
        "approved": False,
        "philosophy_certified": False,
    }
