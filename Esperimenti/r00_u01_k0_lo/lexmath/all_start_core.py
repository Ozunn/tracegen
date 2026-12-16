"""Preflight all-start: nucleo a punto fisso sul catalogo finito."""
from __future__ import annotations


def all_start_core(sentences) -> tuple[set[tuple], list[dict]]:
    """
    Riduce le formulazioni finche' ogni forma usata e' anche un inizio.

    Correttezza: una forma non-inizio non puo' comparire su pagine all-start;
    ogni formulazione che la contiene e' incompatibile col dominio operativo.
    Iterando si ottiene il massimo sottoinsieme chiuso. Non certifica copertura pagine.
    """
    active = {tuple(s) for s in sentences if s}
    history: list[dict] = []
    while active:
        words = {w for s in active for w in s}
        starts = {s[0] for s in active}
        blocked = words - starts
        history.append({
            "sentences": len(active),
            "words": len(words),
            "starts": len(starts),
            "blocked_n": len(blocked),
            "blocked": sorted(blocked)[:80],
        })
        reduced = {s for s in active if set(s) <= starts}
        if reduced == active:
            break
        active = reduced
    return active, history


def all_start_core_min_starts(sentences, min_start_concepts: int = 1) -> tuple[set[tuple], list[dict]]:
    """Estensione sperimentale: richiede almeno N inizi distinti nel nucleo (soglia pluralita')."""
    core, hist = all_start_core(sentences)
    starts = {s[0] for s in core}
    hist.append({
        "phase": "plurality_check",
        "min_start_concepts": min_start_concepts,
        "starts_in_core": len(starts),
        "pass": len(starts) >= min_start_concepts if core else False,
        "core_empty": len(core) == 0,
    })
    return core, hist
