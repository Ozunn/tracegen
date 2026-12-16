"""PDF dei candidati. I pezzi scorrono sulla riga, non stanno uno sotto l'altro.

Non sostituisce il PDF di REV.C. Non certifica il senso.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from studio.services import oracle_porte as P
from studio.services import oracle_porte_print as Paper
from studio.services import oracle_porte_revd as R
from studio.services import oracle_porte_verify as V

OUT = P.ROOT / "stampa"


def _words(text: str) -> list[str]:
    return V._tokens(text)


def _lemma(token: str) -> str:
    for row in V._flex(token):
        if row.get("lemma"):
            return str(row["lemma"])
    for row in V._morph(token):
        if row.get("lemma"):
            return str(row["lemma"])
    return ""


def write_book(dest: Path | None = None) -> dict[str, Any]:
    folder = dest or OUT
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "Oracolo_Porte_REVF_A5.pdf"
    writer, painter = Paper._begin(path)
    if not painter.isActive():
        return {"ok": False, "reason": "painter_inactive"}
    Paper._bind(painter)
    manifest: list[dict[str, Any]] = []
    pages = [
        ("Prova corretta, non il libro", [
            "La porta A è stata rifatta dai pezzi originali, non dal PDF.",
            "Un pezzo entra solo se il suo ruolo regge con tutti gli altri.",
            "Le porte B, C, D ed E non sono state allargate.",
            "Il tema non è stampato. Il senso non è certificato.",
        ]),
        ("Come sono messi i pezzi", [
            "I pezzi della stessa lista stanno di seguito, sulla stessa riga quando ci stanno.",
            "Il numero sta davanti al pezzo e ricomincia da uno.",
            "Non ho aggiunto avverbi o aggettivi per arrivare a trecento parole.",
        ]),
    ]
    for index, (title, lines) in enumerate(pages, start=1):
        if index > 1:
            writer.newPage()
        Paper._paper(painter, writer)
        Paper._draw(painter, Paper.TEXT, 18, Paper.INNER, 28 * Paper.MM, title, "#242424")
        y = 42 * Paper.MM
        for line in lines:
            for piece in Paper._wrap(Paper.TEXT, 11, line, Paper.W - Paper.INNER - Paper.OUTER):
                Paper._draw(painter, Paper.TEXT, 11, Paper.INNER, y, piece, "#242424")
                y += 16
        manifest.append({"page": index, "kind": "service"})
    while len(manifest) < 4:
        writer.newPage()
        Paper._paper(painter, writer)
        Paper._draw(painter, Paper.TEXT, 12, Paper.INNER, 40 * Paper.MM, "Prova. Il senso non è certificato.", "#666666")
        manifest.append({"page": len(manifest) + 1, "kind": "service"})
    for offset, letter in enumerate(P.LETTERS):
        writer.newPage()
        page = 5 + offset
        Paper._paper(painter, writer)
        Paper._margin(painter, page, letter, "SQUARE")
        Paper._draw(painter, Paper.TEXT, 22, Paper.INNER, 24 * Paper.MM, letter, "#242424")
        written = letter in "ABCDE"
        zones = R.choice_page(letter)["zones"] if written else []
        for zone_index, role in enumerate(P.ROLES):
            origin = Paper.INNER + zone_index * ((Paper.W - Paper.INNER - Paper.OUTER) / 3)
            Paper._symbol(painter, role, origin, 40 * Paper.MM, 12)
            Paper._draw(painter, Paper.NUMBER, 9, origin + 18, 40 * Paper.MM, P.BEAT[role], "#333333")
            y = 56 * Paper.MM
            if not written:
                Paper._draw(painter, Paper.TEXT, 11, origin, y, "non scritta", "#666666")
                continue
            zone = zones[zone_index]
            Paper._draw(painter, Paper.NUMBER, 8, origin, 48 * Paper.MM, f"pagina {zone['page']}", "#666666")
            room = int((Paper.H - 14 * Paper.MM - y) / 8)
            columns = max(1, (len(zone["ids"]) + max(room, 1) - 1) // max(room, 1))
            column_width = ((Paper.W - Paper.INNER - Paper.OUTER) / 3) / columns
            for place, number in enumerate(zone["ids"]):
                column = place // max(room, 1)
                row_index = place % max(room, 1)
                Paper._draw(
                    painter, Paper.NUMBER, 8,
                    origin + column * column_width, y + row_index * 8,
                    str(number), "#242424",
                )
        manifest.append({"page": page, "kind": "choice", "letter": letter, "authored": written})
    placed: list[dict[str, Any]] = []
    width = Paper.W - Paper.INNER - Paper.OUTER
    bottom = Paper.H - 12 * Paper.MM
    for letter in "ABCDE":
        for role in P.ROLES:
            writer.newPage()
            page = len(manifest) + 1
            rows = R._kept_group(letter, role)
            Paper._paper(painter, writer)
            Paper._margin(painter, page, letter, role)
            title = f"{letter}  {P.BEAT[role]}"
            Paper._draw(painter, Paper.TEXT, 16, Paper.INNER, 22 * Paper.MM, title, "#242424")
            y = 32 * Paper.MM
            words: list[str] = []
            printed_n = len(title.split())
            point = 9 if len(rows) > 40 else 11
            lead = 9.5 if len(rows) > 40 else 15
            line = ""
            waiting: list[dict[str, Any]] = []
            shown: list[dict[str, Any]] = []
            for row in rows:
                piece = f"{int(row['number'])}  {row['text']}"
                trial = piece if not line else line + "   " + piece
                if line and Paper._width(Paper.TEXT, point, trial) > width:
                    if y + lead > bottom:
                        break
                    Paper._draw(painter, Paper.TEXT, point, Paper.INNER, y, line, "#141414")
                    printed_n += len(line.split())
                    y += lead
                    shown.extend(waiting)
                    line = piece
                    waiting = [row]
                else:
                    line = trial
                    waiting.append(row)
            if line and y + lead <= bottom:
                Paper._draw(painter, Paper.TEXT, point, Paper.INNER, y, line, "#141414")
                printed_n += len(line.split())
                shown.extend(waiting)
            for row in shown:
                words.extend(_words(row["text"]))
            placed.extend(shown)
            lemmas = [lemma for tok in words if (lemma := _lemma(tok))]
            manifest.append({
                "page": page,
                "kind": "text",
                "letter": letter,
                "role": role,
                "printed": printed_n,
                "words": len(words),
                "forms": len(set(words)),
                "lemmas": len(set(lemmas)),
                "rows": len(shown),
                "offered": len(rows),
            })
    while len(manifest) < 100:
        writer.newPage()
        page = len(manifest) + 1
        Paper._paper(painter, writer)
        Paper._draw(painter, Paper.TEXT, 12, Paper.INNER, 40 * Paper.MM, "Non c'è altro materiale controllato.", "#666666")
        manifest.append({"page": page, "kind": "empty", "words": 0, "forms": 0, "lemmas": 0})
    painter.end()
    text_pages = [row for row in manifest if row.get("kind") == "text"]
    fullest = max(text_pages, key=lambda row: int(row.get("words") or 0), default={"printed": 0, "words": 0, "forms": 0, "lemmas": 0, "page": 0})
    counts = Counter(tok for row in placed for tok in _words(row["text"]))
    report = {
        "ok": path.is_file() and len(manifest) == 100,
        "path": str(path),
        "pages": len(manifest),
        "fullest_page": fullest.get("page"),
        "fullest_printed": fullest.get("printed"),
        "fullest_words": fullest.get("words"),
        "fullest_forms": fullest.get("forms"),
        "fullest_lemmas": fullest.get("lemmas"),
        "global_forms": len(counts),
        "repeated_forms": sum(1 for count in counts.values() if count > 1),
        "target_300_words": int(fullest.get("words") or 0) >= 300,
        "target_300_forms": int(fullest.get("forms") or 0) >= 300,
        "placed": len(placed),
        "certified": False,
        "adopted": False,
        "plain": (
            f"Pagina più piena: {fullest.get('words')} parole dei pezzi, "
            f"{fullest.get('printed')} elementi contati a parte, "
            f"{fullest.get('forms')} forme. Non è il libro."
        ),
    }
    (folder / "revf_page_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
    (folder / "revf_density.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report
