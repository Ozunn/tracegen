"""D02-A: corpus pilota italiano pulito (30-50 unita')."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
D01 = ROOT.parent / "r00_d01_biblioteca"
RAW = D01 / "Biblioteca" / "ITALIAN_LIBRARY" / "raw"
OUT = ROOT / "corpus"
RES = ROOT / "results"


def sha(t: str) -> str:
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def clean(s: str) -> str:
    s = s.replace("¬", "").replace("\r", "")
    s = re.sub(r"-\n(?=[a-zàèéìòù])", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


# --- Tagore: verified subset from Osservatorio Letterario (Taglialatela) ---
TAGORE_VERIFIED = [
    (57, "Ci avviciniamo al grande, solo quando siam grandi in umilta."),
    (58, "Spiace al passero il pavone per lo strascico della coda."),
    (59, "Non temer mai gl'istanti — canta la voce dell'eterno."),
    (60, "L'uragano cerca la strada piu breve non seguendo alcuna strada e d'un subito esaurisce l'impeto del nulla."),
    (48, "Le stelle non si vergognano di parere lucciole."),
    (49, "Ti ringrazio di non essere alcuna delle ruote del potere, ma d'essere invece una sola cosa con le creature viventi che da quelle vengono schiacciate."),
    (50, "La mente acuta ma non vasta s'arresta ad ogni punto e non avanza."),
    (52, "L'uomo non si manifesta nella sua storia, ma si dibatte attraverso la sua storia."),
    (54, "Come i gabbiani con l'onde, noi c'incontriamo, ci avviciniamo: i gabbiani volan via, e le onde s'accavallano, e noi ci allontaniamo."),
    (61, "Prendi il mio vino nello stesso mio calice, o amico. Perde la corona di spuma, se versato nel calice altrui."),
    (62, "La Perfezione s'adorna bellamente per amor dell'Imperfezione."),
]


def tagore_units() -> list[dict]:
    rows = []
    for num, text in TAGORE_VERIFIED:
        text = clean(text)
        rows.append(
            {
                "record_id": f"D02-TAG-{num:03d}",
                "text_it": text,
                "language": "it",
                "source_id": "ia_tagore_uccelli_migranti_1918",
                "source_locator": str(num),
                "provenance": "OSSERVATORIO_LETTERARIO_TAGLIALATELA",
                "author": "Rabindranath Tagore",
                "translator": "Eduardo Taglialatela",
                "work_title": "Uccelli migranti",
                "edition": "Carabba 1918 / trascrizione numerata verificata (estratto OL)",
                "rights_status": "ADMISSIBLE",
                "editorial_status": "APPROVED",
                "content_type": "aforisma",
                "documentary_status": "VERIFIED_TRANSCRIPTION",
                "schema_version": "tracegen_it_import_v1",
                "text_hash": sha(text),
                "notes": "Sottoinsieme documentalmente verificato; non OCR grezzo D01-F",
            }
        )
    return rows


# Contemplative Zappa segment groups with Bilara IDs preserved
ZAPPA_SELECTIONS = [
    ("mn19", ["mn19:6.1", "mn19:6.2"]),
    ("mn19", ["mn19:3.3", "mn19:3.4"]),
    ("mn20", None),  # filled dynamically: contemplative openings
    ("mn10", None),
    ("mn131", None),
]


def zappa_units() -> list[dict]:
    rows = []
    files = {
        "mn19": RAW / "bilara_zappa" / "mn19_translation-it-giovannizappa.json",
        "mn20": RAW / "bilara_zappa" / "mn20_translation-it-giovannizappa.json",
        "mn10": RAW / "bilara_zappa" / "mn10_translation-it-giovannizappa.json",
        "mn131": RAW / "bilara_zappa" / "mn131_translation-it-giovannizappa.json",
    }
    objs = {k: json.loads(p.read_text(encoding="utf-8")) for k, p in files.items() if p.exists()}

    # fixed mn19 contemplative
    fixed = [
        (["mn19:6.1"], "pensiero_inclinazione"),
        (["mn19:6.1", "mn19:6.2"], "inclinazione_mente"),
        (["mn19:3.3", "mn19:3.4"], "riflessione_male"),
        (["mn19:2.1", "mn19:2.2"], "prima_risveglio"),
    ]
    for ids, kind in fixed:
        parts = []
        for sid in ids:
            if sid in objs.get("mn19", {}):
                parts.append(objs["mn19"][sid].strip())
        if not parts:
            continue
        text = clean(" ".join(parts))
        rows.append(_zappa_rec(len(rows) + 1, text, ids, "mn19", kind))

    # auto-pick contemplative lines from mn20/mn10/mn131: short reflective sentences
    ban = re.compile(r"monaci|Buddha dimorava|Anathap|monastero|Savatthi|cosi ho sentito", re.I)
    for work in ("mn20", "mn10", "mn131"):
        obj = objs.get(work, {})
        for sid, val in sorted(obj.items()):
            t = clean(val)
            if ban.search(t):
                continue
            if not (12 <= len(t.split()) <= 45):
                continue
            if any(x in t.lower() for x in ("pensier", "mente", "silenz", "quiet", "consapevol", "osserv", "abbandon", "rinuncia", "saggezz", "attenzione")):
                rows.append(_zappa_rec(len(rows) + 1, t, [sid], work, "contemplative_line"))
            if len([r for r in rows if r["collection"] == work]) >= 6:
                break
    return rows


def _zappa_rec(n: int, text: str, ids: list[str], work: str, kind: str) -> dict:
    return {
        "record_id": f"D02-ZAP-{n:03d}",
        "text_it": text,
        "language": "it",
        "source_id": "sc_bilara_it_giovannizappa",
        "source_locator": ",".join(ids),
        "bilara_segment_ids": ids,
        "collection": work,
        "provenance": "SUTTACENTRAL_BILARA",
        "translator": "Giovanni Zappa",
        "work_title": f"Majjhima Nikaya {work}",
        "rights_status": "ADMISSIBLE",
        "editorial_status": "APPROVED_WITH_EXCLUSIONS",
        "content_type": kind,
        "documentary_status": "SEGMENT_IDS_PRESERVED",
        "schema_version": "tracegen_it_import_v1",
        "text_hash": sha(text),
        "notes": "Selezione contemplativa; ID Bilara conservati",
    }


def laozi_units() -> list[dict]:
    """Estrae capitoli reali (titolo IT + versi numerati) dall'OCR Castellani."""
    path = RAW / "castellani_ia_djvu.txt"
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    chapters = []
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        # titolo capitolo in maiuscolo dopo numero
        title_cand = line.rstrip(". ").strip()
        if (
            re.fullmatch(r"[A-ZÀÈÉÌÒÙ'’\- ]{8,}", title_cand)
            and "PARTE" not in title_cand
            and "TAO" not in title_cand
            and "INTRODUZIONE" not in title_cand
        ):
            title = title_cand
            verses = []
            j = i + 1
            while j < len(lines):
                l2 = lines[j].strip()
                if re.match(r"^\d+\.\s*[a-zà]", l2, re.I) or re.match(r"^\d+\-\s*[a-z]", l2, re.I):
                    break
                if re.match(r"^Lett\.", l2) or l2.startswith("Cfr.") or l2.startswith("Parte "):
                    break
                m = re.match(r"^(\d+)\s+(.+)$", l2)
                if m:
                    verses.append(clean(m.group(2)))
                elif l2 and not re.fullmatch(r"\d+", l2) and not re.fullmatch(r"[IVXLC]+", l2):
                    if verses and not re.fullmatch(r"[A-ZÀÈÉÌÒÙ'’\- ]{8,}\.?", l2):
                        if not l2.startswith("«") and "^" not in l2:
                            verses[-1] = clean(verses[-1] + " " + l2)
                j += 1
            if 2 <= len(verses) <= 20:
                body = " ".join(verses)
                chapters.append((title, body, i))
            i = j
            continue
        i += 1

    wanted = ("COMPIERSI", "VELARE", "FACILE", "STARSENE", "MODERARE", "PRECETTI", "POSPORRE", "AMORE")
    rows = []
    for title, body, loc in chapters:
        if any(k in title for k in wanted):
            # usa solo i versi (senza titolo maiuscolo grezzo) per leggibilita'
            text = clean(body)
            if len(text.split()) < 12:
                continue
            if text.count("»") > 2:
                continue
            rows.append(
                {
                    "record_id": f"D02-TAO-{len(rows)+1:03d}",
                    "text_it": text,
                    "language": "it",
                    "source_id": "ia_castellani_regola_celeste",
                    "source_locator": f"ocr_line:{loc}:{title}",
                    "provenance": "INTERNET_ARCHIVE_OCR_CHAPTER",
                    "author": "Laozi",
                    "translator": "Alberto Castellani",
                    "work_title": "La regola celeste",
                    "rights_status": "ADMISSIBLE",
                    "editorial_status": "APPROVED_WITH_EXCLUSIONS",
                    "content_type": "tao_chapter_sample",
                    "documentary_status": "CHAPTER_EXTRACT_SAMPLE",
                    "schema_version": "tracegen_it_import_v1",
                    "text_hash": sha(text),
                    "chapter_title": title,
                    "notes": "Campione capitolo (non introduzione). OCR selettivo; D01-F 44 record INVALIDATED.",
                }
            )
        if len(rows) >= 8:
            break
    return rows


def fixture_literary() -> list[dict]:
    """Fixture originali illustrative (NON citazioni storiche)."""
    texts = [
        "Non tutto cio che perdiamo ci appartiene.",
        "La quiete non richiede che il mondo smetta di muoversi.",
        "Talvolta cio che difendiamo e proprio cio che ci imprigiona.",
        "Anche il silenzio cambia quando impariamo ad ascoltarlo.",
        "Possiamo attraversare una paura senza smettere di averne.",
        "Non ogni distanza nasce da un allontanamento.",
        "Quando cambia il nostro sguardo, cambia anche cio che vediamo.",
        "Se ascoltiamo il silenzio, possiamo riconoscere le nostre domande.",
    ]
    # accenti corretti
    texts = [
        "Non tutto ciò che perdiamo ci appartiene.",
        "La quiete non richiede che il mondo smetta di muoversi.",
        "Talvolta ciò che difendiamo è proprio ciò che ci imprigiona.",
        "Anche il silenzio cambia quando impariamo ad ascoltarlo.",
        "Possiamo attraversare una paura senza smettere di averne.",
        "Non ogni distanza nasce da un allontanamento.",
        "Quando cambia il nostro sguardo, cambia anche ciò che vediamo.",
        "Se ascoltiamo il silenzio, possiamo riconoscere le nostre domande.",
    ]
    rows = []
    for i, t in enumerate(texts, 1):
        rows.append(
            {
                "record_id": f"D02-FIX-{i:03d}",
                "text_it": t,
                "language": "it",
                "source_id": "author_supplied_pilot",
                "provenance": "FIXTURE_ORIGINAL",
                "rights_status": "ADMISSIBLE",
                "editorial_status": "FIXTURE",
                "content_type": "fixture_letteraria",
                "documentary_status": "SYNTHETIC_FIXTURE",
                "schema_version": "tracegen_it_import_v1",
                "text_hash": sha(t),
                "notes": "Fixture originale per D02; non citazione storica",
            }
        )
    return rows


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    RES.mkdir(exist_ok=True)
    literary = []
    literary.extend(tagore_units())
    literary.extend(zappa_units())
    literary.extend(laozi_units())
    fixtures = fixture_literary()

    # quarantine note for Heusos / invalidated Laozi D01
    quarantine = [
        {
            "record_id": "D02-Q-HEUSOS",
            "text_it": "[QUARANTINE] Xin Xin Ming Heusos non usato in D02 produttivo",
            "source_id": "heusos_xinxin_ming",
            "editorial_status": "QUARANTINE",
            "rights_status": "RIGHTS_UNKNOWN",
            "language": "it",
            "provenance": "HEUSOS_HTML",
            "schema_version": "tracegen_it_import_v1",
        }
    ]

    pilot = literary  # experimental candidates for D02
    with (OUT / "PILOT_LITERARY.jsonl").open("w", encoding="utf-8") as f:
        for r in pilot:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with (OUT / "FIXTURES_ORIGINAL.jsonl").open("w", encoding="utf-8") as f:
        for r in fixtures:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with (OUT / "QUARANTINE.jsonl").open("w", encoding="utf-8") as f:
        for r in quarantine:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    # invalidate note for D01 Laozi 44
    inv = {
        "invalidated": "D01F Castellani 44 records",
        "reason": "parser confuso introduzione con capitoli",
        "replacement": "D02-TAO-* chapter samples",
        "n_pilot_literary": len(pilot),
        "n_fixtures": len(fixtures),
        "by_source": {},
    }
    for r in pilot:
        sid = r["source_id"]
        inv["by_source"][sid] = inv["by_source"].get(sid, 0) + 1
    (RES / "PREFLIGHT_CORPUS_D02.json").write_text(json.dumps(inv, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(inv, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
