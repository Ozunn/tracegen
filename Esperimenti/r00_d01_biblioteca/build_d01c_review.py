"""Genera REVIEW_BIBLIOTECHE.md/html e campioni per review autoriale D01-C."""
from __future__ import annotations

import html
import json
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BIB = ROOT / "Biblioteca"
JSONL = BIB / "Candidati" / "CORPUS_CANDIDATI.jsonl"
REV = BIB / "Review"
OUT_MD = REV / "REVIEW_BIBLIOTECHE.md"
OUT_HTML = REV / "REVIEW_BIBLIOTECHE.html"
CAT = REV / "CATALOGO_FONTI.csv"
STATS = REV / "STATISTICHE.json"


def load_records():
    rows = []
    with JSONL.open(encoding="utf-8") as f:
        for line in f:
            rows.append(json.loads(line))
    return rows


def sample_groups(items, seed=42):
    """A rappresentativi, B campione deterministico, C dubbi/lunghi/corti."""
    rng = random.Random(seed)
    sorted_items = sorted(items, key=lambda r: r["record_id"])
    n = len(sorted_items)
    if n == 0:
        return [], [], []
    if n <= 30:
        return sorted_items, sorted_items, sorted_items
    # A: middle-ish evocative lengths 8-40 words preferred
    mid = [r for r in sorted_items if 8 <= r.get("word_count", 0) <= 60]
    if len(mid) < 10:
        mid = sorted_items
    a = mid[:: max(1, len(mid) // 12)][:12]
    # B: deterministic stride
    stride = max(1, n // 15)
    b = [sorted_items[i] for i in range(0, n, stride)][:15]
    # C: shortest + longest + first/last
    by_len = sorted(sorted_items, key=lambda r: r.get("word_count", 0))
    c = [by_len[0], by_len[1], by_len[-1], by_len[-2], sorted_items[0], sorted_items[-1]]
    # unique preserve order
    def uniq(seq):
        seen = set()
        out = []
        for r in seq:
            if r["record_id"] in seen:
                continue
            seen.add(r["record_id"])
            out.append(r)
        return out

    return uniq(a), uniq(b), uniq(c)


def md_escape(s: str) -> str:
    return s.replace("|", "\\|")


def build_md(groups, stats, catalog_note: str) -> str:
    lines = [
        "# REVIEW BIBLIOTECHE — D01-C",
        "",
        "Stato: **PENDING_EDITORIAL_REVIEW**. Nessuna auto-approvazione.",
        "Decisioni autore/supervisore: `EDITORIAL_DECISIONS.csv` (campi PENDING).",
        "",
        "## Statistiche sintetiche",
        "```json",
        json.dumps(stats, ensure_ascii=False, indent=2),
        "```",
        "",
        catalog_note,
        "",
        "## Raccolte acquisite (testi consultabili)",
        "",
    ]
    for cid, items in sorted(groups.items()):
        r0 = items[0]
        a, b, c = sample_groups(items)
        lines += [
            f"### {r0['work_title']} (`{cid}`)",
            "",
            f"- Tradizione: {r0['tradition']}",
            f"- Autore: {r0.get('author')}",
            f"- Traduttore: {r0.get('translator')}",
            f"- Lingua: {r0['language']}",
            f"- Edizione: {r0.get('edition')}",
            f"- Fonte: {r0.get('source_url')}",
            f"- Licenza: {r0.get('license')}",
            f"- Diritti: {r0.get('rights_status')}",
            f"- Unita: {len(items)}",
            f"- Stato editoriale: PENDING_EDITORIAL_REVIEW",
            f"- Note: {r0.get('notes')}",
            "",
            "#### A. Esempi rappresentativi",
            "",
        ]
        for r in a:
            lines.append(f"- **{r['source_locator']}** — {md_escape(r['normalized_text'][:500])}")
        lines += ["", "#### B. Campione deterministico", ""]
        for r in b:
            lines.append(f"- **{r['source_locator']}** — {md_escape(r['normalized_text'][:400])}")
        lines += ["", "#### C. Esempi dubbi / estremi (lunghezza)", ""]
        for r in c:
            lines.append(
                f"- **{r['source_locator']}** (wc={r.get('word_count')}) — {md_escape(r['normalized_text'][:400])}"
            )
        lines += ["", "---", ""]
    lines += [
        "## Fonti escluse / deferred",
        "Vedi `CATALOGO_FONTI.csv` e `catalog_excluded_d01c.py`.",
        "",
        "## STOP",
        "Attendere decisione congiunta autore + supervisore GPT. Non avviare D02.",
        "",
    ]
    return "\n".join(lines)


def build_html(groups, stats) -> str:
    parts = [
        "<!DOCTYPE html><html lang='it'><head><meta charset='utf-8'>",
        "<title>REVIEW BIBLIOTECHE D01-C</title>",
        "<style>",
        "body{font-family:Georgia,serif;max-width:920px;margin:2rem auto;padding:0 1rem;line-height:1.45;color:#222}",
        "h1,h2,h3{font-family:system-ui,sans-serif}",
        ".meta{background:#f6f3ee;padding:1rem;border-left:4px solid #6b5b4b}",
        ".card{border-top:1px solid #ddd;padding:1rem 0}",
        ".ex{margin:.4rem 0;padding:.6rem;background:#fafafa}",
        ".tag{display:inline-block;background:#e8e0d5;padding:.1rem .4rem;margin-right:.3rem;font-size:.85rem}",
        "details{margin:.5rem 0}",
        "</style></head><body>",
        "<h1>Review biblioteche — Tracegen D01-C</h1>",
        "<div class='meta'><p>Tutti i contenuti sono <strong>PENDING_EDITORIAL_REVIEW</strong>.",
        " Non auto-approvati. Apri anche CATALOGO_FONTI.csv e EDITORIAL_DECISIONS.csv.</p>",
        f"<pre>{html.escape(json.dumps(stats, ensure_ascii=False, indent=2))}</pre></div>",
    ]
    for cid, items in sorted(groups.items()):
        r0 = items[0]
        a, b, c = sample_groups(items)
        parts.append("<div class='card'>")
        parts.append(f"<h2>{html.escape(r0['work_title'])}</h2>")
        parts.append(
            f"<p><span class='tag'>{html.escape(r0['tradition'])}</span>"
            f"<span class='tag'>{html.escape(r0['language'])}</span>"
            f"<span class='tag'>{html.escape(r0['rights_status'])}</span>"
            f"<span class='tag'>{len(items)} unita</span></p>"
        )
        parts.append(
            "<ul>"
            f"<li>Autore: {html.escape(str(r0.get('author')))}</li>"
            f"<li>Traduttore: {html.escape(str(r0.get('translator')))}</li>"
            f"<li>Edizione: {html.escape(str(r0.get('edition')))}</li>"
            f"<li>Fonte: {html.escape(str(r0.get('source_url')))}</li>"
            f"<li>Licenza: {html.escape(str(r0.get('license')))}</li>"
            f"<li>Note: {html.escape(str(r0.get('notes')))}</li>"
            "</ul>"
        )
        for label, bucket in [("A — rappresentativi", a), ("B — campione", b), ("C — dubbi/estremi", c)]:
            parts.append(f"<h3>{label}</h3>")
            for r in bucket:
                parts.append(
                    "<div class='ex'><div><em>"
                    + html.escape(str(r["source_locator"]))
                    + f"</em> · {r.get('word_count')} parole</div><div>"
                    + html.escape(r["normalized_text"][:800])
                    + "</div></div>"
                )
        # full corpus if small enough or redistributable sample list
        parts.append("<details><summary>Elenco completo ID/locator (testo in JSONL)</summary><ol>")
        for r in sorted(items, key=lambda x: x["record_id"]):
            parts.append(
                f"<li><code>{html.escape(r['record_id'])}</code> — "
                f"{html.escape(str(r['source_locator']))} — "
                f"{html.escape(r['normalized_text'][:180])}...</li>"
            )
        parts.append("</ol></details></div>")
    parts.append("<p><strong>STOP.</strong> Attendere autore + supervisore. Non avviare D02.</p>")
    parts.append("</body></html>")
    return "\n".join(parts)


def main() -> None:
    records = load_records()
    groups = defaultdict(list)
    for r in records:
        groups[r["collection_id"]].append(r)
    stats = json.loads(STATS.read_text(encoding="utf-8")) if STATS.exists() else {}
    note = f"Catalogo: `{CAT.name}`. Corpus completo: `{JSONL.relative_to(ROOT)}`."
    REV.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text(build_md(groups, stats, note), encoding="utf-8")
    OUT_HTML.write_text(build_html(groups, stats), encoding="utf-8")
    # mirror expected root names for Must review packing
    (ROOT / "REVIEW_BIBLIOTECHE.md").write_text(OUT_MD.read_text(encoding="utf-8"), encoding="utf-8")
    (ROOT / "REVIEW_BIBLIOTECHE.html").write_text(OUT_HTML.read_text(encoding="utf-8"), encoding="utf-8")
    for name in ["CATALOGO_FONTI.csv", "EDITORIAL_DECISIONS.csv", "STATISTICHE.json"]:
        src = REV / name
        if src.exists():
            (ROOT / name).write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
    (ROOT / "CORPUS_CANDIDATI.jsonl").write_text(JSONL.read_text(encoding="utf-8"), encoding="utf-8")
    print({"collections": len(groups), "records": len(records), "md": str(OUT_MD), "html": str(OUT_HTML)})


if __name__ == "__main__":
    main()
