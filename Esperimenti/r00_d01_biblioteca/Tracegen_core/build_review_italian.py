"""Genera REVIEW_ITALIAN_CORPUS.html/.md e CORPUS_INGESTION_REPORT.md."""
from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / "out"
RES = ROOT / "results"


def load_corpus() -> list[dict]:
    path = OUT / "ITALIAN_CORPUS.jsonl"
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def section(rows: list[dict], title: str, pred) -> tuple[str, str, int]:
    sel = [r for r in rows if pred(r)]
    md = [f"## {title} ({len(sel)})\n"]
    ht = [f"<h2>{html.escape(title)} ({len(sel)})</h2>"]
    for r in sel:
        md.append(f"### {r.get('record_id')}\n")
        md.append(f"- gate: `{r.get('gate')}`\n")
        md.append(f"- provenance: {r.get('provenance')}\n")
        md.append(f"- rights: {r.get('rights_status')} | editorial: {r.get('editorial_status')}\n")
        md.append(f"- lingua check: {r.get('language_check', {}).get('status')}\n")
        md.append(f"- morph: {r.get('morph_stats')}\n")
        md.append(f"\n{r.get('text_it','')}\n\n")
        if r.get("source_record_id"):
            md.append(f"_fonte: {r.get('source_record_id')} / {r.get('source_locator')}_\n\n")
        ht.append("<article class='card'>")
        ht.append(f"<h3>{html.escape(str(r.get('record_id')))}</h3>")
        ht.append(
            "<p class='meta'>"
            f"gate={html.escape(str(r.get('gate')))} | "
            f"prov={html.escape(str(r.get('provenance')))} | "
            f"rights={html.escape(str(r.get('rights_status')))} | "
            f"edit={html.escape(str(r.get('editorial_status')))} | "
            f"lang={html.escape(str(r.get('language_check',{}).get('status')))}"
            "</p>"
        )
        ht.append(f"<p class='it'>{html.escape(r.get('text_it') or '')}</p>")
        if r.get("token_preview"):
            bits = []
            for t in r["token_preview"][:25]:
                lemmas = ",".join(t.get("lemmas") or []) or "-"
                bits.append(f"{t['surface']}[{t['status']}/{lemmas}]")
            ht.append(f"<p class='morph'><code>{html.escape(' '.join(bits))}</code></p>")
        ht.append("</article>")
    return "".join(md), "\n".join(ht), len(sel)


def main() -> int:
    rows = load_corpus()
    OUT.mkdir(parents=True, exist_ok=True)
    RES.mkdir(exist_ok=True)

    parts_md = ["# REVIEW_ITALIAN_CORPUS\n\nCandidati italiani — NON auto-approvati.\n\n"]
    parts_ht = [
        "<!DOCTYPE html><html lang='it'><head><meta charset='utf-8'>",
        "<title>REVIEW_ITALIAN_CORPUS</title>",
        "<style>body{font-family:Georgia,serif;max-width:960px;margin:2rem auto;padding:0 1rem;background:#f7f3ea;color:#1a1a1a}",
        ".card{border-bottom:1px solid #ccc;padding:1rem 0}.meta{font-size:.9rem;color:#444}",
        ".it{font-size:1.15rem;line-height:1.5}.morph{font-size:.8rem;color:#333;overflow-wrap:anywhere}</style>",
        "</head><body><h1>REVIEW_ITALIAN_CORPUS</h1>",
        "<p>Corpus italiano candidato. Valutazione editoriale distinta dai test tecnici.</p>",
    ]

    buckets = [
        ("A. Testi italiani gia disponibili (AUTHOR_SUPPLIED / import)", lambda r: r.get("provenance") == "AUTHOR_SUPPLIED" and r.get("gate", "").startswith("ACCEPT")),
        ("B. Traduzioni dell'agente", lambda r: r.get("provenance") == "AGENT_TRANSLATION"),
        ("C. Fixture / benchmark", lambda r: r.get("provenance") in {"BENCHMARK_HELD_OUT", "IMPORT"} or str(r.get("record_id", "")).startswith(("BM-", "TXT-", "CSV-"))),
        ("D. Quarantena", lambda r: str(r.get("gate", "")).startswith("QUARANTINE")),
        ("E. Esclusi / non ACCEPT", lambda r: not str(r.get("gate", "")).startswith("ACCEPT") and not str(r.get("gate", "")).startswith("QUARANTINE")),
    ]
    counts = {}
    for title, pred in buckets:
        md, ht, n = section(rows, title, pred)
        counts[title] = n
        parts_md.append(md)
        parts_ht.append(ht)
    parts_ht.append("</body></html>")

    md_text = "".join(parts_md)
    ht_text = "\n".join(parts_ht)
    for dest in (OUT, RES):
        (dest / "REVIEW_ITALIAN_CORPUS.md").write_text(md_text, encoding="utf-8")
        (dest / "REVIEW_ITALIAN_CORPUS.html").write_text(ht_text, encoding="utf-8")

    spike = {}
    sp = OUT / "INGESTION_SPIKE_REPORT.json"
    if sp.exists():
        spike = json.loads(sp.read_text(encoding="utf-8"))
    report = [
        "# CORPUS_INGESTION_REPORT\n",
        "## Sintesi\n",
        f"- Record corpus: **{len(rows)}**\n",
        f"- Dual-run hash match: **{spike.get('dual_run_hash_match')}**\n",
        f"- Offline / no LLM: **{spike.get('offline')}** / **{not spike.get('llm_runtime', True)}**\n",
        f"- Gates: `{json.dumps(spike.get('gates', {}), ensure_ascii=False)}`\n",
        f"- Language status: `{json.dumps(spike.get('language_status', {}), ensure_ascii=False)}`\n",
        "\n## Bucket review\n",
    ]
    for k, v in counts.items():
        report.append(f"- {k}: {v}\n")
    report.append(
        "\n## Pipeline\nIMPORT -> SCHEMA -> LANGUAGE -> NORMALIZE -> SEGMENT -> DEDUPE -> MORPH -> GATE\n"
    )
    report.append("\n## Nota\nLe traduzioni agente restano PENDING_EDITORIAL_REVIEW.\n")
    text = "".join(report)
    (OUT / "CORPUS_INGESTION_REPORT.md").write_text(text, encoding="utf-8")
    (RES / "CORPUS_INGESTION_REPORT.md").write_text(text, encoding="utf-8")
    # copia corpus in results gia fatta dallo spike
    print(json.dumps({"n": len(rows), "counts": counts}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
