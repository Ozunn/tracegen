"""Allomorfi / varianti ortografiche: Morph-it stesso lemma+tag, forme diverse."""
from __future__ import annotations

from typing import Any, Callable


def apply_morph_variants(
    form: str,
    lemmas: list[str],
    set_door: Callable[..., None],
) -> None:
    """Se esistono altre forme stesso lemma+tag → allomorph OBSERVED (lista)."""
    from studio.services.rastrello_morph import _connect

    form_cf = str(form or "").casefold()
    lems = [str(x).casefold() for x in (lemmas or []) if x]
    if not form_cf or not lems:
        return
    con = _connect()
    if con is None:
        return
    variants: list[dict[str, str]] = []
    try:
        for lem in lems[:4]:
            rows = con.execute(
                "SELECT form, tag FROM morph WHERE lower(lemma)=? LIMIT 80",
                (lem,),
            ).fetchall()
            # raggruppa per tag
            by_tag: dict[str, set[str]] = {}
            for f, tag in rows:
                t = str(tag or "")
                by_tag.setdefault(t, set()).add(str(f).casefold())
            for tag, forms in by_tag.items():
                if form_cf in forms and len(forms) > 1:
                    others = sorted(x for x in forms if x != form_cf)
                    variants.append(
                        {
                            "tag": tag,
                            "alternates": ",".join(others[:8]),
                        }
                    )
    finally:
        con.close()
    if variants:
        set_door(
            "morphology.allomorph_condition",
            variants[:6],
            "morphit_variants",
            "stesso lemma+tag, forme grafiche diverse (senza regola fonologica)",
        )
        return
    # Morph consultato: nessuna variante stessa cella → evidenza negativa
    set_door(
        "morphology.allomorph_condition",
        False,
        "morphit_variants",
        "nessuna variante grafica stesso lemma+tag in Morph-it",
    )