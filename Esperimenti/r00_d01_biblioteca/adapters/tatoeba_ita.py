"""Selezione deterministica: italiano + tag esatto 'proverb' + licenza export CC BY 2.0 FR.

Il tag comunitario NON certifica autenticita storica.
"""
from __future__ import annotations

import bz2
import io
import tarfile
from pathlib import Path

from core.normalize import normalize_text, word_count

ROOT = Path(__file__).resolve().parents[1]
REMOTE = ROOT / ".cache" / "remote"
SOURCE_ID = "tatoeba_ita_cc_by_2_0_fr"


def proverb_ids(tags_tar_bz2: Path) -> set[str]:
    raw = bz2.decompress(tags_tar_bz2.read_bytes())
    tf = tarfile.open(fileobj=io.BytesIO(raw))
    f = tf.extractfile("tags.csv")
    ids = set()
    for bline in f:
        parts = bline.decode("utf-8", errors="replace").rstrip("\n").split("\t")
        if len(parts) >= 2 and parts[1] == "proverb":
            ids.add(parts[0])
    return ids


def select_italian(sentences_bz2: Path, ids: set[str], limit: int = 300) -> list[dict]:
    out = []
    with bz2.open(sentences_bz2, "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 3:
                continue
            sid, lang, text = parts[0], parts[1], parts[2]
            if lang != "ita" or sid not in ids:
                continue
            norm = normalize_text(text)
            out.append(
                {
                    "record_id": f"D01-TAT-{sid}",
                    "source_id": SOURCE_ID,
                    "source_url": f"https://tatoeba.org/ita/sentences/show/{sid}",
                    "source_revision": "weekly_export",
                    "source_locator": f"sentence_id:{sid}",
                    "sentence_id": sid,
                    "author": None,
                    "work_title": "Tatoeba",
                    "original_text": text,
                    "normalized_text": norm,
                    "linguistic_text": norm,
                    "language": "ita",
                    "content_type": "proverbio_etichettato",
                    "patrimonio": "A",
                    "historical_authenticity": "NOT_CERTIFIED",
                    "community_tag": "proverb",
                    "license_id": "CC-BY-2.0-FR",
                    "license_url": "https://creativecommons.org/licenses/by/2.0/fr/",
                    "attribution": "Tatoeba contributors, https://tatoeba.org (CC BY 2.0 FR)",
                    "rights_status_note": "autorizzazione dal registro, non dal record",
                    "extraction_method": "tatoeba_id_join_tag_exact",
                    "extraction_version": "d01b_tatoeba_v1",
                    "quality_status": "VERIFIED",
                    "quality_reasons": ["present_in_export", "tag_proverb_exact", "not_historical_certificate"],
                    "provenance_ok": True,
                    "word_count": word_count(norm),
                    "linguistic_tokens": word_count(norm),
                    "documental_tokens": word_count(norm),
                    "editorial_compatibility": "NOT_TESTED",
                    "syntactic_structure": "NOT_TESTED",
                    "semantic_representation": "NOT_TESTED",
                }
            )
            if len(out) >= limit:
                break
    return out


def main() -> None:
    import json

    ids = proverb_ids(REMOTE / "tags.tar.bz2")
    rows = select_italian(REMOTE / "ita_sentences.tsv.bz2", ids, limit=300)
    dest = ROOT / "corpus" / "tatoeba_proverb.jsonl"
    dest.parent.mkdir(exist_ok=True)
    with dest.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(json.dumps({"selected": len(rows), "proverb_ids_global": len(ids)}, indent=2))


if __name__ == "__main__":
    main()
