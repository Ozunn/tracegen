# -*- coding: utf-8 -*-
"""Costruisce Alias_Input_B001 da fonti gia in casa e da Wikisource riletto.

Non inventa frasi. Non tocca Mix, Stanza, Gold, hold-out.
"""
from __future__ import annotations

import hashlib
import json
import re
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

from b001_parse import guicciardini_rows, load_jsonl, norm_key

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
LIC = HERE / "licenze"
STAGE = HERE / "stage"
CURATED = ROOT / "studio" / "data" / "sources" / "curated"
LEO_LOCAL = ROOT / "Esperimenti/r00_d01_biblioteca/Biblioteca/Quarantena/leopardi_excluded_verified.jsonl"
UA = "TracegenPatrimonio/1.0 (local inventory; contact: tracegen-local)"
READ_ON = "2026-12-15"
ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}


def roman_value(token: str) -> int:
    s = token.strip().strip(".").upper()
    if not re.fullmatch(r"[IVXLCDM]+", s):
        return 10_000
    total = prev = 0
    for ch in reversed(s):
        val = ROMAN[ch]
        total, prev = (total - val, prev) if val < prev else (total + val, val)
    return total



def api_revids(titles: list[str]) -> dict[str, str]:
    found: dict[str, str] = {}
    for start in range(0, len(titles), 40):
        chunk = titles[start : start + 40]
        url = "https://it.wikisource.org/w/api.php?" + urllib.parse.urlencode(
            {
                "action": "query",
                "format": "json",
                "formatversion": "2",
                "prop": "revisions",
                "rvprop": "ids",
                "titles": "|".join(chunk),
            }
        )
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=90) as resp:
            data = json.load(resp)
        for page in data["query"]["pages"]:
            revs = page.get("revisions") or []
            if revs:
                found[page["title"]] = str(revs[0]["revid"])
    return found


def leopardi_rows() -> tuple[list[dict], dict]:
    local = load_jsonl(LEO_LOCAL)
    titles = []
    for row in local:
        heading = str(row.get("heading_removed") or "").strip(".")
        titles.append(f"Pensieri (Leopardi)/{heading}")
    live = api_revids(titles)
    (LIC / "leopardi_revid_20261215.json").write_text(
        json.dumps(live, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    mismatches = []
    rows = []
    for row in local:
        heading = str(row.get("heading_removed") or "").strip(".")
        title = f"Pensieri (Leopardi)/{heading}"
        old = str(row.get("source_revision") or "")
        now = live.get(title, "")
        if now != old:
            mismatches.append({"title": title, "stored": old, "live": now})
            continue
        text = str(row.get("linguistic_text") or "").strip()
        if not text:
            continue
        rows.append(
            {
                "text": text,
                "author": "Giacomo Leopardi",
                "source_title": "Pensieri",
                "source_url": row.get("source_url") or f"https://it.wikisource.org/wiki/{title.replace(' ', '_')}",
                "edition": (
                    "Giacomo Leopardi, Pensieri; trascrizione da "
                    "Pensieri, Moralisti greci, 1932, BEIC 1858513. "
                    "Numero romano di indice escluso. Nessun commento moderno."
                ),
                "license": "PD-IT-UE-author-1837",
                "rights": "ADMISSIBLE",
                "provenance": (
                    f"it.wikisource {title}; revid {now} invariata al {READ_ON}; "
                    "SAL 100%; CC BY-SA 3.0 sulla trascrizione; "
                    "non inserito nel catalogo produttivo: "
                    "EDITORIAL_POLICY lo segna REJECTED per la libreria"
                ),
                "collection_id": "leopardi_pensieri_export",
                "_sort": roman_value(heading),
            }
        )
    rows.sort(key=lambda item: int(item["_sort"]))
    for item in rows:
        item.pop("_sort", None)
    report = {
        "local_rows": len(local),
        "live_pages": len(live),
        "mismatches": mismatches,
        "kept": len(rows),
    }
    return rows, report


def curated_rows() -> list[dict]:
    specs = [
        (
            "tagore_uccelli_migranti.jsonl",
            "Uccelli migranti",
            "https://archive.org/details/tagoreuccellimigranti/",
            "Eduardo Taglialatela, Carabba, Lanciano, 1918. Traduttore morto nel 1937.",
        ),
        (
            "leonardo_aforismi.jsonl",
            "Aforismi, novelle e profezie",
            "https://it.wikisource.org/wiki/Aforismi,_novelle_e_profezie",
            "Leonardo da Vinci, testo italiano su Wikisource. Autore morto nel 1519.",
        ),
    ]
    rows = []
    for name, title, url, edition in specs:
        for row in load_jsonl(CURATED / name):
            rows.append(
                {
                    "text": row["text"],
                    "author": row["author"],
                    "source_title": title,
                    "source_url": url,
                    "edition": edition,
                    "license": row["license"],
                    "rights": row["rights"],
                    "provenance": row.get("provenance") or name,
                    "collection_id": row.get("collection_id") or name,
                }
            )
    return rows


def dedup(rows: list[dict]) -> tuple[list[dict], int]:
    kept: list[dict] = []
    index: dict[str, dict] = {}
    merged = 0
    for row in rows:
        key = norm_key(row["text"])
        if not key:
            continue
        prev = index.get(key)
        if prev is None:
            index[key] = row
            kept.append(row)
            continue
        merged += 1
        extra = f"{row['author']} | {row['source_title']} | {row['source_url']}"
        note = prev.get("also_provenance") or ""
        prev["also_provenance"] = (note + " || " + extra).strip(" |")
        prev["provenance"] = prev["provenance"] + " | stesso testo anche in: " + extra
    return kept, merged


def write_curated(rows: list[dict]) -> None:
    path = CURATED / "guicciardini_ricordi.jsonl"
    lines = []
    for row in rows:
        if row.get("collection_id") != "guicciardini_ricordi":
            continue
        lines.append(
            json.dumps(
                {
                    "text": row["text"],
                    "author": row["author"],
                    "rights": "ADMISSIBLE",
                    "license": row["license"],
                    "rights_verified": True,
                    "provenance": row["provenance"],
                    "source_url": row["source_url"],
                    "source_title": row["source_title"],
                    "edition": row["edition"],
                    "collection_id": "guicciardini_ricordi",
                },
                ensure_ascii=False,
            )
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def assign_ids(rows: list[dict]) -> list[dict]:
    out = []
    for n, row in enumerate(rows, start=1):
        item = {
            "id": f"B001-{n:04d}",
            "text": row["text"],
            "author": row["author"],
            "source_title": row["source_title"],
            "source_url": row["source_url"],
            "edition": row["edition"],
            "license": row["license"],
            "rights": row["rights"],
            "provenance": row["provenance"],
        }
        if row.get("also_provenance"):
            item["also_provenance"] = row["also_provenance"]
        out.append(item)
    return out


def inventory(counts: dict) -> dict:
    return {
        "schema": "alias_b001_inventario_v1",
        "read_on": READ_ON,
        "included_in_lot": counts["by_author"],
        "lot_rows": counts["lot_rows"],
        "merged_same_text": counts["merged"],
        "sources": [
            {
                "id": "tagore_uccelli_migranti",
                "where": "studio/data/sources/curated/tagore_uccelli_migranti.jsonl",
                "rows": 285,
                "in_lot": True,
                "why": "Aforismi gia curati, diritti ADMISSIBLE, traduzione Taglialatela 1918, traduttore morto nel 1937.",
            },
            {
                "id": "leonardo_aforismi",
                "where": "studio/data/sources/curated/leonardo_aforismi.jsonl",
                "rows": 129,
                "in_lot": True,
                "why": "Aforismi Wikisource gia in casa. Autore morto nel 1519, pubblico dominio.",
            },
            {
                "id": "guicciardini_ricordi",
                "where": "studio/data/sources/curated/guicciardini_ricordi.jsonl",
                "rows": counts["guicciardini_raw"],
                "in_lot": True,
                "why": "Acquisito il 2026-12-15 da Wikisource SAL 100%. Testo italiano dell'autore. Note di Palmarocchi escluse.",
            },
            {
                "id": "leopardi_pensieri",
                "where": "Esperimenti/r00_d01_biblioteca/Biblioteca/Quarantena/leopardi_excluded_verified.jsonl",
                "rows": counts["leopardi_kept"],
                "in_lot": True,
                "in_productive_catalog": False,
                "why": "Testo PD (morto 1837), SAL 100%, revisioni invariate al 2026-12-15. Resta fuori dal catalogo produttivo perche EDITORIAL_POLICY lo segna REJECTED.",
            },
            {
                "id": "laozi_castellani_capitoli",
                "where": "studio/data/sources/curated/laozi_castellani_capitoli.jsonl",
                "rows": 344,
                "in_lot": False,
                "why": "Versi di capitolo spezzati, spesso a meta frase, con errori di OCR. Non sono pensieri autonomi. Non usati per riempire.",
            },
            {
                "id": "oracolo_riflessioni",
                "where": "studio/data/sources/curated/oracolo_riflessioni.jsonl",
                "rows": 40,
                "in_lot": False,
                "why": "Materiale interno author_owned, senza edizione esterna. Inventariato, non nel migliaio storico.",
            },
            {
                "id": "P001",
                "where": "Esperimenti/p001_corpus_chiuso/input/P001.txt",
                "rows": 1000,
                "in_lot": False,
                "why": "Pack dell'autore, candidato non approvato. Non e patrimonio storico verificato.",
            },
            {
                "id": "i_ricordi_moricca",
                "where": "https://it.wikisource.org/wiki/I_Ricordi",
                "rows": 0,
                "in_lot": False,
                "why": "Non e Guicciardini. E la traduzione di Marco Aurelio di Umberto Moricca, 1923. Moricca morto il 24 luglio 1948: la traduzione e in PD dal 1 gennaio 2019. La pagina dei libri e segnata completa ma ancora da rileggere, non SAL 100%. Esclusa: meglio non marchiare ADMISSIBLE un testo non riletto.",
            },
            {
                "id": "suttacentral_bilara",
                "where": "rimosso dal catalogo il 2026-12-12",
                "rows": 0,
                "in_lot": False,
                "why": "Non riaperto nel catalogo. Il 2026-12-15 la pagina licensing ha restituito solo il guscio dell'applicazione, senza il testo della licenza. Licenza non verificata: testi esclusi.",
            },
            {
                "id": "wikiquote_dump",
                "where": "studio/data/corpus/10_raw_downloads (assente)",
                "rows": 0,
                "in_lot": False,
                "why": "Nel registro e previsto, il file non e sul disco. Diritti non verificati.",
            },
            {
                "id": "goldprep_p000_sample_phrases",
                "where": "studio/data/goldprep e studio/data/sample_phrases.txt",
                "rows": 0,
                "in_lot": False,
                "why": "Gold, candidati e fixture esclusi dal mandato.",
            },
        ],
        "leopardi_revid_check": counts["leopardi_report"],
    }


def main() -> None:
    STAGE.mkdir(parents=True, exist_ok=True)
    g_rows = guicciardini_rows()
    l_rows, l_report = leopardi_rows()
    if l_report["mismatches"]:
        raise SystemExit("Leopardi: revisioni cambiate, non uso il testo locale: " + json.dumps(l_report["mismatches"]))
    base = curated_rows()
    ordered = []
    ordered.extend([r for r in base if r["collection_id"] == "tagore_uccelli_migranti"])
    ordered.extend([r for r in base if r["collection_id"] == "leonardo_aforismi"])
    ordered.extend(g_rows)
    ordered.extend(l_rows)
    merged_rows, merged = dedup(ordered)
    if len(merged_rows) > 1000:
        merged_rows = merged_rows[:1000]
    lot = assign_ids(merged_rows)
    write_curated(g_rows)
    by_author: dict[str, int] = {}
    for row in lot:
        by_author[row["author"]] = by_author.get(row["author"], 0) + 1
    counts = {
        "by_author": by_author,
        "lot_rows": len(lot),
        "merged": merged,
        "guicciardini_raw": len(g_rows),
        "leopardi_kept": len(l_rows),
        "leopardi_report": l_report,
    }
    body = "\n".join(json.dumps(row, ensure_ascii=False) for row in lot) + "\n"
    jsonl_path = STAGE / "pensieri.jsonl"
    jsonl_path.write_text(body, encoding="utf-8", newline="\n")
    jsonl_sha = hashlib.sha256(jsonl_path.read_bytes()).hexdigest()
    inv = inventory(counts)
    (STAGE / "inventario.json").write_text(
        json.dumps(inv, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    licenze = (HERE / "licenze_body.md").read_text(encoding="utf-8")
    (STAGE / "licenze.md").write_text(licenze, encoding="utf-8")
    (LIC / "licenze.md").write_text(licenze, encoding="utf-8")
    readme = (
        "# Lotto Alias B001\n\n"
        f"Righe nel file pensieri.jsonl: **{len(lot)}**.\n\n"
        "Questo non è un libro. È un export di pensieri già esistenti, "
        "per un lavoro Alias esterno.\n\n"
        "## Da quali opere\n\n"
    )
    for author, n in sorted(by_author.items(), key=lambda kv: (-kv[1], kv[0])):
        readme += f"- {author}: {n}\n"
    readme += (
        f"\nTesti uguali trovati in due fonti e tenuti in una sola riga: {merged}.\n\n"
        "## Cosa è escluso\n\n"
        "- Laozi Castellani: 344 versi spezzati, non pensieri interi.\n"
        "- Oracolo: 40 righe interne, senza edizione esterna.\n"
        "- P001: 1000 frasi del pack dell'autore, non patrimonio storico.\n"
        "- I Ricordi di Moricca (Marco Aurelio): traduzione in pubblico dominio, "
        "ma la copia Wikisource non è ancora riletta. Non entra.\n"
        "- SuttaCentral / Bilara: non riaperto.\n"
        "- Gold, hold-out, fixture demo, sample_phrases: non usati.\n\n"
        "## Licenze\n\n"
        "Vedi licenze.md. Nel lotto entrano solo righe con diritti ADMISSIBLE, "
        "cioè testo di cui si è verificata l'edizione.\n\n"
        "## Come è stato verificato\n\n"
        "Le righe di Tagore e Leonardo erano già nei file curati.\n"
        "Guicciardini è stato letto il 2026-12-15 dalle pagine Wikisource "
        "già segnate rilette e controllate. Le note del curatore sono state lasciate fuori.\n"
        "Leopardi: 111 pensieri già scaricati; il 2026-12-15 le revisioni "
        "delle pagine risultano le stesse.\n\n"
        f"SHA256 di pensieri.jsonl: `{jsonl_sha}`\n"
    )
    (STAGE / "README.md").write_text(readme, encoding="utf-8")
    zip_path = HERE / "Alias_Input_B001.zip"
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name in ("README.md", "pensieri.jsonl", "inventario.json", "licenze.md"):
            zf.write(STAGE / name, arcname=name)
    digest = hashlib.sha256(zip_path.read_bytes()).hexdigest()
    (HERE / "SHA256.txt").write_text(digest + "  Alias_Input_B001.zip\n", encoding="utf-8")
    print(json.dumps({"rows": len(lot), "by_author": by_author, "merged": merged, "sha256": digest, "jsonl_sha": jsonl_sha}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
