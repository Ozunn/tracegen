"""Testi meta Book Studio: messaggi chiari per l'autore."""
from __future__ import annotations


def verification_meta(bundle: dict) -> str:
    ver = bundle.get("verification") or {}
    pages = bundle.get("n_pages")
    dens = None
    pages_list = bundle.get("pages") or []
    if pages_list:
        dens = len((pages_list[0].get("occurrences") or pages_list[0].get("multiset") or []))
    eng_raw = bundle.get("engine") or {}
    if isinstance(eng_raw, dict):
        eng = eng_raw.get("engine_id") or "—"
    else:
        eng = str(eng_raw) if eng_raw else "—"
    cat_n = len(bundle.get("active_catalog_L") or [])
    lines = [
        f"Pagine: {pages} · Parole per pagina: {dens if dens is not None else '—'}",
        f"Motore: {eng} · Formulazioni in catalogo: {cat_n or '—'}",
    ]
    if ver.get("ok") is True:
        lines.append("Verifica pagine: PASS")
    elif ver.get("ok") is False:
        lines.append("Verifica pagine: FAIL")
    if ver.get("editorial_claim"):
        lines.append(f"Stato editoriale: {ver.get('editorial_claim')}")
    if ver.get("P3_UNIVERSAL"):
        lines.append(f"P3 universale: {ver.get('P3_UNIVERSAL')}")
    # nasconde la riga tecnica M4 se assente
    if ver.get("BOOK_M4_GLOBAL") is not None:
        lines.append(f"M4 globale (ricerca storica): {ver.get('BOOK_M4_GLOBAL')}")
    return "\n".join(lines)


def first_failing_gpt_cex(bundle: dict) -> dict | None:
    cexs = (bundle.get("verification") or {}).get("gpt_counterexamples") or []
    for c in cexs:
        if c.get("fails_recovery"):
            return c
    return None


def status_human(ev: dict) -> str:
    st = ev.get("status") or ""
    mapping = {
        "NOT_EVALUATED": "Inizia: scegli una parola",
        "OPEN": "Aperta: puoi continuare",
        "CLOSED": "Chiusa: pensiero del catalogo",
        "DEAD": "Bloccata: nessuna continuazione sulle pagine",
        "OUT_OF_CATALOG": "Fuori catalogo: scelta libera non garantita",
        "UNKNOWN": "Stato non determinato",
    }
    base = mapping.get(st, st)
    inter = ev.get("interpretation") or {}
    cont = inter.get("continuations") or (ev.get("recover_info") or {}).get("continuations_on_pages")
    if cont and st == "OPEN":
        base += f" · possibili: {', '.join(cont[:8])}"
    return base
