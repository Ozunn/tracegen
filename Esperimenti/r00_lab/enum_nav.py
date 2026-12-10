"""Enumerazione percorsi con memoria delle occorrenze (no reuse occ_id)."""
from __future__ import annotations

from collections import Counter, deque
from typing import Dict, Iterable, List, Optional, Set, Tuple

from acceptors import abstract_svtm_closed
from model import Book, Occurrence, TraceState, initial, neighbors, step


def enumerate_maximal(
    book: Book,
    mode: str,
    start_pages: Optional[Iterable[int]] = None,
    max_len: Optional[int] = None,
    allow_same_page: bool = True,
) -> List[TraceState]:
    """DFS di percorsi massimali: non si puo aggiungere alcuna occorrenza legale."""
    n = len(book.pages)
    starts = list(start_pages) if start_pages is not None else list(range(n))
    results: List[TraceState] = []
    limit = max_len if max_len is not None else sum(len(v) for v in book.pages.values())

    def extend(st: TraceState):
        if len(st.words) >= limit:
            results.append(st)
            return
        moved = False
        cur = st.page
        pages = range(n) if cur is None else neighbors(
            n, cur, mode, allow_same=allow_same_page
        )
        # Prima mossa: qualsiasi start
        if cur is None:
            pages = starts
        for p in pages:
            for occ in st.available_on_page(book, p):
                moved = True
                extend(step(book, st, p, occ, mode if cur is not None else "free"))
        if not moved:
            results.append(st)

    extend(initial(None))
    return results


def first_closure_stats(
    paths: List[TraceState],
    role_of_surface: Dict[str, str],
) -> Dict[str, object]:
    """Usa il modello astratto S/V/T/M dell'Addendum sulle forme."""
    counts = Counter()
    no_close = 0
    examples_open = []
    for st in paths:
        roles = [role_of_surface[w] for w in st.words]
        hit = None
        for k in range(3, len(roles) + 1):
            if abstract_svtm_closed(roles, k):
                hit = k
                break
        if hit is None:
            no_close += 1
            if len(examples_open) < 5:
                examples_open.append(" ".join(st.words))
        else:
            counts[hit] += 1
    return {
        "paths": len(paths),
        "closure_counts": dict(counts),
        "no_closure": no_close,
        "open_examples": examples_open,
    }


def adversarial_delay_example(book: Book, mode: str = "free") -> Dict[str, object]:
    """Scelte che evitano V il piu a lungo possibile."""
    n = len(book.pages)
    st = initial(None)
    log = []
    while True:
        progressed = False
        pages = range(n) if st.page is None else neighbors(n, st.page, mode, True)
        candidates: List[Tuple[int, Occurrence]] = []
        for p in pages:
            for occ in st.available_on_page(book, p):
                candidates.append((p, occ))
        if not candidates:
            break
        # preferisci occorrenze senza V
        candidates.sort(key=lambda x: ("V" in x[1].functions, x[0], x[1].occ_id))
        p, occ = candidates[0]
        st = step(book, st, p, occ, mode if st.page is not None else "free")
        log.append(occ.surface)
        progressed = True
        if not progressed:
            break
    roles = []
    for w in st.words:
        # derive from book
        for o in book.all_occs():
            if o.surface == w and o.occ_id in st.used_occs:
                roles.append(next(iter(o.functions)))
                break
    first = None
    for k in range(3, len(st.words) + 1):
        # rebuild roles properly
        pass
    # rebuild roles sequence from used order
    role_seq = []
    used_list = []
    # words order already in st.words; map via walking pages history impossible;
    # use functions in state
    for fs in st.functions:
        role_seq.append(sorted(fs)[0])
    for k in range(3, len(role_seq) + 1):
        if abstract_svtm_closed(role_seq, k):
            first = k
            break
    return {
        "path": log,
        "roles": role_seq,
        "first_closure": first,
        "length": len(log),
        "exhausted_without_closure": first is None,
    }


def reachability_properties(stats: Dict[str, object]) -> Dict[str, str]:
    """Separa esistenziale / inevitabile / distanza."""
    out = {}
    total = stats["paths"]
    no_c = stats["no_closure"]
    out["existential_some_closure"] = "PASS" if total - no_c > 0 else "FAIL"
    out["inevitable_all_maximal"] = "PASS" if no_c == 0 and total > 0 else "FAIL"
    if stats["closure_counts"]:
        out["max_first_closure_bound"] = str(max(stats["closure_counts"]))
    else:
        out["max_first_closure_bound"] = "NONE"
    out["note"] = (
        "Inevitabile != ogni arresto valido; prefissi aperti possono esistere."
    )
    return out
