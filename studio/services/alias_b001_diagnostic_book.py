"""PDF e fogli della prova B001.01. Non certifica e non copia il PDF di riferimento."""
from __future__ import annotations

import hashlib
import itertools
import json
import unicodedata
import uuid
from pathlib import Path
from typing import Any

from studio.services.alias_b001_diagnostic import (
    EVIDENCE,
    INCOMING,
    PACK,
    PILOT,
    compare_originals,
    formal_counts,
    judgments,
    pilot,
)

PDF_NAME = "Oracolo_B001_01_DIAGNOSTICO.pdf"
DPI = 110
_FOOTER = "Prova diagnostica, non versione ufficiale."


def pdf_path() -> Path:
    return EVIDENCE / PDF_NAME


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canon(text: str) -> str:
    folded = unicodedata.normalize("NFC", text).casefold().replace("’", "'")
    return " ".join(folded.split())


def verify_pdf(pdf: Path, manifest: Path | None = None) -> dict[str, Any]:
    """Stessi controlli del plico, sul PDF appena generato."""
    import fitz

    page_manifest = manifest or (pdf.parent / "page_manifest.json")
    try:
        data = json.loads(PILOT.read_text(encoding="utf-8"))
        pages = json.loads(page_manifest.read_text(encoding="utf-8"))
        doc = fitz.open(pdf)
        incoming = INCOMING
        assert hashlib.sha256(incoming.read_bytes()).hexdigest() == data["source_sha256"]
        source = {row["id"]: row for row in map(json.loads, incoming.read_text(encoding="utf-8").splitlines())}
        assert len(doc) == 100
        assert all(abs(page.rect.width - 419.5276) < 0.01 and abs(page.rect.height - 595.2756) < 0.01 for page in doc)
        assert len(pages) == 96
        domains = {family["letter"]: family["banks"] for family in data["families"]}
        assert len(domains) == 24
        texts: dict[str, Any] = {}
        fragments: list[str] = []
        printed = 0
        links = 0
        for index, family in enumerate(data["families"]):
            letter, banks = family["letter"], family["banks"]
            choice = doc[4 + index]
            chapter = pages[index]
            assert chapter["family"] == letter and chapter["counts"] == list(map(len, banks))
            assert len(choice.get_links()) == 3 + sum(map(len, banks))
            for role, bank in enumerate(banks):
                page_i = 28 + 3 * index + role
                entry = pages[24 + 3 * index + role]
                leaf = doc[page_i]
                assert entry["page"] == page_i + 1 and entry["family"] == letter and entry["role"] == role
                assert [record["text"] for record in entry["records"]] == bank
                words = leaf.get_text("words")
                del words
                for number, record in enumerate(entry["records"], 1):
                    x, y = record["x"], leaf.rect.height - record["y"]
                    right = x + record["label_width"] + record["text_width"]
                    shown = leaf.get_textbox(fitz.Rect(x - 0.3, y - 14, right + 0.4, y + 4)).strip()
                    assert _canon(shown) == _canon(f"{number} {record['text']}"), (letter, role, number, shown)
                    printed += 1
                destinations = [
                    link for link in choice.get_links()
                    if link.get("page") == page_i or link.get("page") == str(page_i + 1)
                ]
                assert len(destinations) == len(bank) + 1
                for link in destinations:
                    rect = link["from"]
                    label = choice.get_textbox(rect).strip()
                    if label.startswith("p."):
                        continue
                    assert label.isdigit(), (letter, role, label)
                    number = int(label)
                    assert 1 <= number <= len(bank)
                    target_y = leaf.rect.height - min(leaf.rect.height, entry["records"][number - 1]["y"] + 20)
                    assert abs(link["to"].y - target_y) < 1
                    links += 1
                fragments.extend(bank)
            for coords in itertools.product(*(range(1, len(bank) + 1) for bank in banks)):
                text = " ".join(banks[pos][n - 1] for pos, n in enumerate(coords))
                assert _canon(text) not in texts
                texts[_canon(text)] = (letter, coords)
        assert len(fragments) == len(set(map(_canon, fragments))) == 25
        assert len(texts) == len(data["tuples"]) == 20
        assert {_canon(row["text"]) for row in data["tuples"]} == set(texts)
        for row in data["originals"]:
            assert row["text"] == source[row["id"]]["text"]
            assert row["text_sha256"] == source[row["id"]]["text_sha256"]
            assert texts[_canon(row["text"])] == (row["door"], tuple(row["coordinates"]))
        assert sum(row["type"] == "ADVICE" for row in data["tuples"]) == 4
        assert all(row["production_allowed"] is False for row in data["tuples"])
        doc.close()
    except Exception as exc:
        return {"ok": False, "blocco": f"{type(exc).__name__}: {exc}", "pdf": str(pdf)}
    reference = PACK / PDF_NAME
    same = reference.is_file() and _sha(reference) == _sha(pdf)
    return {
        "ok": True,
        "pages": 100,
        "printed_fragments": printed,
        "verified_number_links": links,
        "distinct_fragments": 25,
        "distinct_texts": 20,
        "originals_preserved": 10,
        "advice": 4,
        "production": False,
        "pdf_sha256": _sha(pdf),
        "renderer_deterministico": same,
        "copiato": False,
    }


def ensure_sheets(pdf: Path) -> dict[str, Any]:
    import fitz

    digest = _sha(pdf)
    cache = EVIDENCE / "fogli"
    cache.mkdir(parents=True, exist_ok=True)
    paths = [cache / f"p{i:03d}.png" for i in range(1, 101)]
    stamp = cache / "source.sha256"
    ready = stamp.is_file() and stamp.read_text(encoding="utf-8").strip() == digest
    ready = ready and all(path.is_file() for path in paths)
    if not ready:
        with fitz.open(pdf) as doc:
            if len(doc) != 100:
                return {"ok": False, "reason": "pdf_non_da_100_pagine", "pages": len(doc)}
            for index, page in enumerate(doc):
                page.get_pixmap(dpi=DPI, alpha=False).save(paths[index])
        stamp.write_text(digest, encoding="utf-8")
    return {"ok": True, "sha256": digest, "paths": paths, "pdf": pdf}


def payload() -> dict[str, Any]:
    pdf = pdf_path()
    if not pdf.is_file():
        return {
            "ok": False,
            "present": False,
            "reason": "pdf_diagnostico_assente",
            "diagnostic": True,
            "approved": False,
            "certified": False,
            "production_allowed": False,
        }
    sheets = ensure_sheets(pdf)
    if not sheets.get("ok"):
        return {
            "ok": False,
            "present": True,
            "reason": sheets.get("reason"),
            "diagnostic": True,
            "approved": False,
            "certified": False,
            "production_allowed": False,
        }
    snap_id = ""
    snap = EVIDENCE / "snapshot_diagnostico.json"
    if snap.is_file():
        snap_id = str(json.loads(snap.read_text(encoding="utf-8")).get("snapshot_id") or "")
    pages = [{"n": index, "image": path.as_uri()} for index, path in enumerate(sheets["paths"], 1)]
    return {
        "ok": True,
        "present": True,
        "mode": "B001_DIAGNOSTICO",
        "diagnostic": True,
        "approved": False,
        "certified": False,
        "current": False,
        "touches_current": False,
        "production_allowed": False,
        "label": "PROVA_DIAGNOSTICA",
        "footer": _FOOTER,
        "reason": _FOOTER,
        "pages": pages,
        "pages_n": len(pages),
        "snapshot_id": snap_id,
        "pdf_sha256": sheets["sha256"],
        "pdf": str(pdf),
    }


def _density() -> dict[str, Any]:
    import re

    fragments: list[str] = []
    for family in pilot().get("families") or []:
        for bank in family.get("banks") or []:
            fragments.extend(str(part) for part in bank)
    forms = []
    for fragment in fragments:
        forms.extend(re.findall(r"[0-9A-Za-zÀ-ÖØ-öø-ÿ']+", fragment))
    distinct = len({form.casefold() for form in forms})
    return {
        "pagine": 100,
        "frammenti_distinti": len({_canon(part) for part in fragments}),
        "forme_distinte_nel_pilota": distinct,
        "forme_per_pagina": round(distinct / 100, 2),
        "bersaglio_forme_per_pagina": 300,
        "raggiunge_il_bersaglio": False,
    }


def _pool() -> dict[str, Any]:
    from studio.services.identity_pool import staging_pool_reason
    from studio.services.project_store import load_project

    proj = load_project()
    staged = [
        row for row in proj.get("phrases") or []
        if isinstance(row, dict) and row.get("staging_lot") == "alias_b001_01"
    ]
    ids = {row.get("id") for row in staged}
    tokens = [
        row for row in proj.get("tokens") or []
        if isinstance(row, dict) and row.get("phrase_id") in ids
    ]
    blocked = sum(
        1 for row in staged if staging_pool_reason({"status": "APPROVATO", "locked": True}, row)
    )
    return {
        "staged": len(staged),
        "tokens_nel_pool": len(tokens),
        "bloccati_anche_con_scheda_approvata": blocked,
        "production_allowed": False,
    }


def write_outputs() -> dict[str, Any]:
    mismatches = compare_originals()
    if mismatches:
        return {"ok": False, "reason": "testi_non_coincidono", "mismatches": mismatches}
    rows = judgments()
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    (EVIDENCE / "giudizi.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    pdf = pdf_path()
    if not pdf.is_file():
        return {"ok": False, "reason": "pdf_diagnostico_assente", "giudizi": len(rows)}
    checked = verify_pdf(pdf)
    if not checked.get("ok"):
        return {"ok": False, "reason": "verifica_pdf", "blocco": checked.get("blocco"), "giudizi": len(rows)}
    sheets = ensure_sheets(pdf)
    if not sheets.get("ok"):
        return {"ok": False, "reason": "fogli", "blocco": sheets.get("reason"), "giudizi": len(rows)}
    snapshot = {
        "schema": "tracegen_b001_diagnostic_snapshot_v1",
        "snapshot_id": uuid.uuid4().hex,
        "production_allowed": False,
        "certified": False,
        "book_closed": False,
        "pdf_sha256": checked["pdf_sha256"],
        "renderer_deterministico": checked["renderer_deterministico"],
        "copiato": False,
        "original_ids": [row.get("id") for row in pilot().get("originals") or []],
        "judgments": rows,
        "formal_counts": formal_counts(rows),
        "admitted": 0,
        "decisioni_umane": "mancanti",
        "density": _density(),
        "pool": _pool(),
        "undo_sul_progetto_vivo": False,
    }
    (EVIDENCE / "snapshot_diagnostico.json").write_text(
        json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return {"ok": True, "snapshot_id": snapshot["snapshot_id"], "verify": checked, "counts": snapshot["formal_counts"]}


if __name__ == "__main__":
    print(json.dumps(write_outputs(), ensure_ascii=False, indent=2))
