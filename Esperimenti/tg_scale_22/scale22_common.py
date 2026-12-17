"""Costanti del recupero. Non allarga la grammatica e non pubblica."""
from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
for folder in (ROOT, ROOT / "Esperimenti" / "tg_scale_17"):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

from scale17_solve import ROLES
from scale17_walk import KIND, canon
from studio.services.scale_measures import _tokens

FROZEN = ("T", "Z")
PRIORITY = ("Q", "P", "M", "A", "C", "F", "G")
POOR_COLUMNS = (
    ("Q", "predicate"), ("P", "predicate"), ("M", "predicate"), ("A", "predicate"),
    ("C", "predicate"), ("F", "predicate"), ("G", "subject"),
)
HINT_KIND = {
    "NP_V_OBJ": ("N", "P"), "N": ("N",), "D": ("D",), "T": ("T",),
    "NP_V_A_INF": ("NP_V_A_INF",), "NP_MODAL_INF_OBJ_CANDIDATE": ("NP_V_A_INF",),
    "INF_V_OBJ_CANDIDATE": ("NP_V_A_INF",),
    "CONTEXT_NP_VP_CANDIDATE": ("NP_VP_ADJ",), "CLAUSE_NP_VP_CANDIDATE": ("NP_VP_ADJ",),
    "CONTEXT_IMP_NP_CANDIDATE": ("CIRC_IMP_ADJ",),
}
BLOCKED_CAUSES = {"variante", "duplicato"}


def open_doors() -> list[str]:
    """Porte apribili, prima le pagine piu' corte."""
    head = [letter for letter in PRIORITY if letter not in FROZEN]
    tail = [letter for letter in KIND if letter not in FROZEN and letter not in head]
    return head + tail


def attempt_slots(hints: set[str], positions: set[int]) -> list[tuple[str, int]]:
    """Tutte le 66 posizioni. L'indizio ordina i tentativi e non ne cancella nessuno."""
    preferred = {kind for hint in hints for kind in HINT_KIND.get(str(hint), ())}
    first: list[tuple[str, int]] = []
    rest: list[tuple[str, int]] = []
    for letter in open_doors():
        roles = list(range(3))
        if positions:
            roles.sort(key=lambda index: (index not in positions, index))
        bucket = first if KIND[letter] in preferred else rest
        bucket.extend((letter, index) for index in roles)
    return first + rest


def good(row: dict, sense: str, kind: str) -> bool:
    editorial = row.get("editorial") or []
    agree = kind not in {"T", "NP_VP_ADJ"} or row.get("agreement") == "PASS"
    return (
        row["formal"] == "FORMAL_PASS" and row["semantic"] == "SEMANTIC_TYPED_PASS"
        and row.get("sense_id") == sense and row.get("printable") is False and agree
        and "EDITORIAL_REVIEW" in editorial and "EDITORIAL_CLEAR" not in editorial
    )


def cause(hit: dict, sense: str) -> str:
    if hit.get("sense_id") and hit.get("sense_id") != sense:
        return "altro_senso"
    reasons = hit.get("formal_reasons") or []
    if reasons:
        return str(reasons[0])
    if hit.get("unknown_reasons"):
        return "sconosciuto"
    return "non_tipata"


def close(left: str, right: str) -> bool:
    """Una o due parole diverse da una riga gia' stampata."""
    a, b = canon(left).split(), canon(right).split()
    if not a or not b:
        return False
    shared = set(a) & set(b)
    changed = set(a) ^ set(b)
    return len(changed) <= 2 and len(shared) >= max(1, min(len(a), len(b)) - 1)


def load_families(path: Path) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))


def thoughts() -> set[str]:
    path = ROOT / "Evergreen/archive_must_review/ingresso_smistato/TRACEGEN_CORPUS_CUMULATIVO_P001_P006.zip"
    found = set()
    with zipfile.ZipFile(path) as bundle:
        for name in bundle.namelist():
            if name.startswith("TRACEGEN_PACK_") and name.endswith(".json"):
                for row in json.loads(bundle.read(name))["candidates"]:
                    found.add(canon(row.get("text") or ""))
    return found


def words(text: str) -> int:
    return len(_tokens(text))
