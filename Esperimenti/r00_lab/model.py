"""Identita distinte: pagina, occorrenza fisica, forma, lemma, sensi, funzioni."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, FrozenSet, Iterable, List, Optional, Sequence, Set, Tuple


@dataclass(frozen=True)
class Occurrence:
    occ_id: str
    page_id: int
    surface: str
    lemma: str
    functions: FrozenSet[str]
    senses: FrozenSet[str]
    polarities: FrozenSet[str] = frozenset({"neutral"})


@dataclass
class Book:
    pages: Dict[int, List[Occurrence]]

    def all_occs(self) -> List[Occurrence]:
        out: List[Occurrence] = []
        for pid in sorted(self.pages):
            out.extend(self.pages[pid])
        return out

    def occ(self, occ_id: str) -> Occurrence:
        for o in self.all_occs():
            if o.occ_id == occ_id:
                return o
        raise KeyError(occ_id)


@dataclass
class TraceState:
    page: Optional[int]
    used_occs: FrozenSet[str]
    words: Tuple[str, ...]
    functions: Tuple[FrozenSet[str], ...]
    closed_at: Tuple[int, ...] = ()
    direction: Optional[int] = None

    def available_on_page(self, book: Book, page: int) -> List[Occurrence]:
        return [o for o in book.pages[page] if o.occ_id not in self.used_occs]


def make_occ(page: int, idx: int, surface: str, lemma: str,
             functions: Iterable[str], senses: Iterable[str],
             polarities: Iterable[str] = ("neutral",)) -> Occurrence:
    return Occurrence(
        occ_id=f"p{page}_i{idx}",
        page_id=page,
        surface=surface,
        lemma=lemma,
        functions=frozenset(functions),
        senses=frozenset(senses),
        polarities=frozenset(polarities),
    )


# Navigazione: profili fisici
NavMode = str  # linear|circular|free|limited_jump


def neighbors(n: int, page: int, mode: NavMode, jump: int = 1,
              allow_same: bool = True) -> List[int]:
    out: Set[int] = set()
    if mode == "free":
        return list(range(n))
    if mode == "linear":
        if page - 1 >= 0:
            out.add(page - 1)
        if page + 1 < n:
            out.add(page + 1)
    elif mode == "circular":
        out.add((page - 1) % n)
        out.add((page + 1) % n)
    elif mode == "limited_jump":
        for d in range(1, jump + 1):
            if page - d >= 0:
                out.add(page - d)
            if page + d < n:
                out.add(page + d)
            out.add((page - d) % n)
            out.add((page + d) % n)
    if allow_same:
        out.add(page)
    return sorted(out)


def step(book: Book, state: TraceState, page: int, occ: Occurrence,
         mode: NavMode) -> TraceState:
    n = len(book.pages)
    if page not in neighbors(n, state.page if state.page is not None else page,
                             mode, allow_same=True) and state.page is not None:
        # free mode always ok; for first step any page ok
        if mode != "free":
            raise ValueError("illegal_page_move")
    if occ.occ_id in state.used_occs:
        raise ValueError("occurrence_reuse")
    if occ.page_id != page:
        raise ValueError("occ_page_mismatch")
    return TraceState(
        page=page,
        used_occs=frozenset(set(state.used_occs) | {occ.occ_id}),
        words=state.words + (occ.surface,),
        functions=state.functions + (occ.functions,),
        closed_at=state.closed_at,
        direction=state.direction,
    )


def initial(page: Optional[int] = None) -> TraceState:
    return TraceState(page=page, used_occs=frozenset(), words=(), functions=())
