"""REVIEW_ITALIAN_LIBRARY.html/.md + EDITORIAL_DECISIONS.csv + report fonti mancanti."""
from __future__ import annotations

import csv
import html
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LIB = ROOT / "Biblioteca" / "ITALIAN_LIBRARY" / "ITALIAN_LIBRARY.jsonl"
ING = ROOT / "Tracegen_core" / "out" / "ITALIAN_LIBRARY_INGESTED.jsonl"
RES = ROOT / "results"
REG = json.loads((ROOT / "sources" / "SOURCE_REGISTRY.json").read_text(encoding="utf-8"))


def main() -> int:
    RES.mkdir(exist_ok=True)
    rows = [json.loads(l) for l in LIB.read_text(encoding="utf-8").splitlines() if l.strip()]
    ing = {}
    if ING.exists():
        for l in ING.read_text(encoding="utf-8").splitlines():
            if l.strip():
                r = json.loads(l)
                ing[r["record_id"]] = r

    by = defaultdict(list)
    for r in rows:
        by[r.get("source_id") or "?"].append(r)

    # EDITORIAL_DECISIONS — non auto-compilare APPROVED
    decisions = [
        {
            "source_id": "sc_bilara_it_giovannizappa",
            "work": "MN selezione Zappa",
            "artistic_fit": "contemplative",
            "rights": "ADMISSIBLE CC0",
            "acquired": "yes",
            "editorial_decision": "PENDING",
            "notes": "Pilota CC0; selezione MN meditativi",
        },
        {
            "source_id": "ia_tagore_uccelli_migranti_1918",
            "work": "Uccelli migranti / Taglialatela 1918",
            "artistic_fit": "preferred_ref",
            "rights": "ADMISSIBLE PD translator",
            "acquired": "yes_ocr",
            "editorial_decision": "PENDING",
            "notes": "OCR da verificare; non auto-approvato",
        },
        {
            "source_id": "ia_castellani_regola_celeste",
            "work": "La regola celeste / Castellani",
            "artistic_fit": "preferred_ref",
            "rights": "ADMISSIBLE PD translator",
            "acquired": "yes_ocr",
            "editorial_decision": "PENDING",
            "notes": "OCR; packaging Liber Liber non usato",
        },
        {
            "source_id": "heusos_xinxin_ming",
            "work": "Xin Xin Ming IT Heusos",
            "artistic_fit": "preferred_ref",
            "rights": "RIGHTS_UNKNOWN",
            "acquired": "yes_quarantine",
            "editorial_decision": "PENDING",
            "notes": "Traduzione sito; non commerciale auto",
        },
        {
            "source_id": "pavolini_dhp_1912",
            "work": "Pavolini Testi di morale buddistica",
            "artistic_fit": "preferred_ref",
            "rights": "PD plausibile",
            "acquired": "no",
            "editorial_decision": "NOT_ACQUIRED",
            "notes": "Puntatori trovati; testo strutturato non acquisito in questo ciclo",
        },
        {
            "source_id": "gibran_niosi_risos_1936",
            "work": "Il Profeta Niosi-Risos 1936",
            "artistic_fit": "preferred_ref",
            "rights": "RIGHTS_UNKNOWN",
            "acquired": "no",
            "editorial_decision": "EXCLUDED_RIGHTS",
            "notes": "Morte traduttrice non verificata",
        },
        {
            "source_id": "canonepali_net_generic",
            "work": "canonepali.net",
            "artistic_fit": "mixed",
            "rights": "RESTRICTED/mixed",
            "acquired": "no",
            "editorial_decision": "EXCLUDED",
            "notes": "Licenze eterogenee incl. NC",
        },
        {
            "source_id": "author_supplied_pilot",
            "work": "AUTHOR_SUPPLIED",
            "artistic_fit": "pilot",
            "rights": "ADMISSIBLE",
            "acquired": "yes",
            "editorial_decision": "PENDING",
            "notes": "Campioni autore",
        },
    ]
    with (RES / "EDITORIAL_DECISIONS.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(decisions[0].keys()))
        w.writeheader()
        w.writerows(decisions)
    (ROOT / "Biblioteca" / "ITALIAN_LIBRARY" / "EDITORIAL_DECISIONS.csv").write_text(
        (RES / "EDITORIAL_DECISIONS.csv").read_text(encoding="utf-8"), encoding="utf-8"
    )

    missing = [
        "# FONTI NON REPERIBILI / NON ACQUISITE (D01-F)\n",
        "- Pavolini 1912: segnalato su Ars Vajrae/HathiTrust/IA, ma nessuna unità strutturata acquisita qui.\n",
        "- Gibran Niosi-Risos 1936: edizione storica citata; diritti traduzione non chiariti → non acquisita.\n",
        "- Chandra Candiani Dhammapada su SC: presente in UI; NON nel tree Bilara `translation/it` published (solo Zappa+site).\n",
        "- CanonePali: licenze miste → non acquisito come blocco.\n",
        "- Faith in Mind EN storico: rimosso; Heusos IT in quarantena diritti.\n",
    ]
    (RES / "SOURCES_NOT_ACQUIRED.md").write_text("".join(missing), encoding="utf-8")

    # Markdown + HTML review
    md = ["# REVIEW_ITALIAN_LIBRARY\n\nCorpus italiano candidato — NON auto-approvato.\n\n"]
    ht = [
        "<!DOCTYPE html><html lang='it'><head><meta charset='utf-8'><title>REVIEW_ITALIAN_LIBRARY</title>",
        "<style>body{font-family:Georgia,serif;max-width:980px;margin:2rem auto;padding:0 1rem;background:#f6f1e7;color:#222}",
        "h2{margin-top:2.5rem;border-bottom:1px solid #bbb}.unit{padding:.8rem 0;border-bottom:1px dotted #ccc}",
        ".meta{color:#444;font-size:.9rem}.it{font-size:1.1rem;line-height:1.45}</style></head><body>",
        "<h1>REVIEW_ITALIAN_LIBRARY</h1><p>Biblioteca pilota italiana. Decisioni editoriali: PENDING.</p>",
    ]
    for sid, items in sorted(by.items(), key=lambda x: (-len(x[1]), x[0])):
        src = next((s for s in REG["sources"] if s["source_id"] == sid), {})
        title = src.get("title") or sid
        md.append(f"## {title}\n")
        md.append(f"- source_id: `{sid}`\n")
        md.append(f"- translator: {src.get('translator') or items[0].get('translator')}\n")
        md.append(f"- license/rights: {src.get('license_id')} / {src.get('rights_status')}\n")
        md.append(f"- units: {len(items)}\n")
        md.append(f"- notes: {src.get('notes','')}\n\n")
        ht.append(f"<h2>{html.escape(title)} ({len(items)})</h2>")
        ht.append(
            f"<p class='meta'>{html.escape(sid)} | rights={html.escape(str(src.get('rights_status')))} | "
            f"{html.escape(str(src.get('license_id')))}</p>"
        )
        ht.append(f"<p class='meta'>{html.escape(str(src.get('notes') or ''))}</p>")
        for r in items:
            g = ing.get(r["record_id"], {})
            md.append(f"### {r['record_id']}\n{r.get('text_it','')}\n\n")
            if g:
                md.append(f"- ingest gate: `{g.get('gate')}` lang={g.get('language_check',{}).get('status')}\n\n")
            ht.append("<div class='unit'>")
            ht.append(f"<div class='meta'>{html.escape(r['record_id'])} | gate={html.escape(str(g.get('gate')))}</div>")
            ht.append(f"<div class='it'>{html.escape(r.get('text_it') or '')}</div>")
            ht.append("</div>")
    ht.append("</body></html>")
    md_text = "".join(md)
    ht_text = "\n".join(ht)
    for dest in (RES, ROOT / "Biblioteca" / "ITALIAN_LIBRARY"):
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "REVIEW_ITALIAN_LIBRARY.md").write_text(md_text, encoding="utf-8")
        (dest / "REVIEW_ITALIAN_LIBRARY.html").write_text(ht_text, encoding="utf-8")

    # copy registry
    (RES / "SOURCE_REGISTRY.json").write_text(json.dumps(REG, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"collections": {k: len(v) for k, v in by.items()}, "n": len(rows)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
