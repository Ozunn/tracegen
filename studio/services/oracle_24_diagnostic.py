"""Cento pagine che dicono lo stato vero. Nessuna frase inventata al posto dei buchi."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A5
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from studio.services.oracle_24_census import LETTERS, census
from studio.services.oracle_24_deficit import _contracts, write_deficit
from studio.services.oracle_24_render import GARAMOND, NOTO

_OUT = Path(__file__).resolve().parents[2] / "Esperimenti" / "oracolo_24" / "Oracolo_diagnostico_A5.pdf"
_INK = HexColor("#292725")
_MUTED = HexColor("#665e53")
_GOLD = HexColor("#826c47")
_LINE = HexColor("#c7bca9")


def _margins(page: int, width: float) -> tuple[float, float]:
    if page % 2:
        return 35, width - 25
    return 25, width - 35


def _title_lines(letter: str, title: str, width: int = 36) -> list[str]:
    words = f"{letter} · {title}".split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = word if not current else f"{current} {word}"
        if len(trial) > width and current:
            lines.append(current)
            current = word
        else:
            current = trial
    if current:
        lines.append(current)
    return lines


def diagnostic_pdf() -> dict[str, Any]:
    from studio.services.oracle_24_census import _SEEDS, _rows
    from studio.services.oracle_24_choice import selection_choice
    from studio.services.oracle_24_frames import anchor_rule, formal_domain, relation_swaps
    from studio.services.oracle_24_library import seed_cards
    from studio.services.oracle_24_reference import reference_measure
    from studio.services.oracle_24_select import judge_wave
    from studio.services.oracle_24_shuffle import exchange_proof
    from studio.services.oracle_24_mixbuild import _mix_text, official_mix
    from studio.services.oracle_24_wave import judge_door_b

    measured = census()
    deficit = write_deficit()
    wave = judge_wave()
    door_b = judge_door_b()
    proof = exchange_proof()
    official = official_mix()
    rule = anchor_rule()
    domain = formal_domain()
    swaps = relation_swaps()
    cards = seed_cards(_rows(_SEEDS))
    choice = selection_choice()
    sheet = reference_measure()
    key = json.dumps(
        {
            "doors": [(door["letter"], door["pieces"], door["states"]) for door in measured["doors"]],
            "wave": [wave["candidates"], wave["formal_pass"], wave["excluded_duplicate"]],
            "door_b": [door_b["candidates"], door_b["copies"], door_b["promise_fail"], door_b["formal_pass"]],
            "exchange": [proof["preserved"], proof["introduced"], proof["unreachable"]],
            "official_two": official["two_movement_percent"],
            "sat": [official["sat_two_moved"], official["sat_three_moved"]],
            "union_proved": official["union_proved"],
            "opened": [
                official["opened_new"], official["two_origins"],
                official["three_origins"], official["four_origins"],
                official["refused_crosses"],
            ],
            "ceiling": official["mixing_ceiling_proved"],
            "empty": official["sat_real_empty"],
            "rule": [rule["version"], rule["rule_pass"]],
            "domain": [domain["sizes"], domain["distinct"], domain["anchors_inside"]],
            "swaps": swaps["relation_swap_pairs"],
            "repair": swaps["repair_note"],
            "request": "no-same-verb",
            "cards": cards["verbs_without_card"],
            "choice": [choice["legacy_closed"], choice["agree"], choice["paths"]],
            "reference_forms": [sheet["distinct_forms"], sheet["forms_min"], sheet["forms_max"]],
            "door_pages": "titles-wrapped-on-spaces",
        },
        ensure_ascii=False,
        sort_keys=True,
    )
    stamp = _OUT.with_suffix(".stamp")
    if _OUT.is_file() and stamp.is_file() and stamp.read_text(encoding="utf-8") == key:
        return {
            "ok": True,
            "path": str(_OUT),
            "pages": 100,
            "approved": False,
            "certified": False,
            "diagnostic": True,
            "invented_fragments": 0,
            "deficit_rows": deficit["rows"],
            "ready_doors": measured["ready_doors"],
        }
    contracts = _contracts()
    doors = {door["letter"]: door for door in measured["doors"]}
    if "Body" not in pdfmetrics.getRegisteredFontNames():
        for name, filename in (
            ("Body", "EBGaramond12-Regular.ttf"),
            ("Bold", "EBGaramond12-Bold.ttf"),
            ("Italic", "EBGaramond12-Italic.ttf"),
        ):
            pdfmetrics.registerFont(TTFont(name, str(GARAMOND / filename)))
        pdfmetrics.registerFont(TTFont("NumBold", str(NOTO / "NotoSans-Bold.ttf")))
    width, height = A5
    _OUT.parent.mkdir(parents=True, exist_ok=True)
    pen = canvas.Canvas(str(_OUT), pagesize=A5, pageCompression=1)
    pen.setTitle("Oracolo delle tracce — diagnostico, non pubblicazione")

    def text(x: float, y: float, line: str, size: float = 12, font: str = "Body", color: HexColor = _INK) -> None:
        pen.setFillColor(color)
        pen.setFont(font, size)
        pen.drawString(x, y, line)

    def footer(page: int, note: str) -> None:
        left, right = _margins(page, width)
        pen.setStrokeColor(_LINE)
        pen.setLineWidth(0.45)
        pen.line(left, 33, right, 33)
        pen.setFillColor(_MUTED)
        pen.setFont("Body", 8)
        pen.drawCentredString((left + right) / 2, 19, note)
        pen.setFont("NumBold", 8.5)
        pen.drawRightString(right, 19, str(page))

    def heading(page: int, kicker: str, title: str) -> tuple[float, float]:
        left, right = _margins(page, width)
        text(left, 548, kicker, 10, "Bold", _GOLD)
        text(left, 511, title, 22, "Body")
        pen.setStrokeColor(_LINE)
        pen.line(left, 496, right, 496)
        return left, right

    for page, (kicker, title, lines) in enumerate((
        ("DIAGNOSTICO", "Non è il libro", [
            "Nessuna porta è pronta.",
            "L'incrocio libero non è provato.",
            "Qui non ci sono frasi messe per riempire.",
        ]),
        ("STATO", "Quello che è stato misurato", [
            f"Semi: {measured['seeds']}. Impronte a posto: {measured['seed_hash_ok']}.",
            f"Serbatoio: {measured['reservoir_addresses']} posti, {measured['reservoir_distinct']} diversi.",
            f"Ripetizioni esatte: {measured['reservoir_duplicate_occurrences']}.",
            f"Porta A chiusa: {'×'.join(str(n) for n in domain['sizes'])}, frasi distinte {domain['distinct']}.",
            "I tre semi restano fuori: in ciascuno un pezzo è in dubbio.",
            f"Coppie che cambiano solo il verbo: {swaps['relation_swap_pairs']}.",
            f"{swaps['equivalent_verbs']} verbi equivalenti. Uno solo: "
            f"{swaps['product_if_one_relation']} frasi uguali.",
            "Nessuno è migliore: non si sceglie.",
            "Richiesta: non altri verbi che stanno nella stessa frase.",
            "Senza scheda: ridimensiona, non legittima.",
            "Senza scheda: può ridisegnare, riesamina.",
            "Metodo vecchio: non chiude. Gli altri due concordano.",
            "Porte pronte: 0.",
        ]),
        ("LETTERE", "Y e Z sono vuote", [
            "Il serbatoio vecchio usa I e O.",
            "Le porte ufficiali al loro posto sono Y e Z.",
            "Hanno i semi e nessun pezzo.",
        ]),
        ("RICHIESTA", "Mancano idee, non sinonimi", [
            f"Il massimo è 2/3. L'altro conteggio fa {_mix_text(official['sat_real_mixing'])}.",
            f"Ondata della porta A: {wave['candidates']} candidati, nel libro: 0.",
            f"Ondata B: {door_b['candidates']} candidati, {door_b['copies']} copie, {door_b['promise_fail']} promessa.",
            f"Forma riconosciuta: {door_b['formal_pass']}. Senso verificato: 0. Nel libro: 0.",
            f"Scambio: {proof['initial']} restano {proof['final']}. Ancora raggiungibili: {proof['preserved']}.",
            f"Nuovi: {proof['introduced']}. Persi: {proof['unreachable']}. Il totale non basta.",
            "Due porte miste: spostamento massimo 50%, non 100.",
            "Tre porte: 6 su 6. I due conteggi concordano.",
            f"Incroci rifiutati: {official['refused_crosses']}. Ammessi: {official['new_admitted']}.",
            "Tre contratti per porta. L'unione non è provata.",
            f"Se si aprissero: nuovi {official['opened_new']}. Due: {official['two_origins']}. "
            f"Tre: {official['three_origins']}. Quattro: {official['four_origins']}.",
            f"Porte intere: nuovi {official['swap_new']}. Non si stampano.",
            "Il foglio di riferimento non è questo libro.",
            f"Frasi distinte: {sheet['distinct_union']}. Ripetute: {sheet['duplicate_paths']}.",
            f"Forme in tutto: {sheet['distinct_forms']}. A pagina: da {sheet['forms_min']} a {sheet['forms_max']}.",
            f"Media a pagina: {round(sheet['forms_mean'])}. L'obiettivo 300 resta.",
        ]),
    ), start=1):
        left, _right = heading(page, kicker, title)
        y = 460
        for line in lines:
            text(left, y, line, 14)
            y -= 28
        footer(page, "Diagnostico · non pubblicazione")
        pen.showPage()

    for index, letter in enumerate(LETTERS):
        page = 5 + index
        door = doors[letter]
        title = (contracts.get(letter) or {}).get("title") or letter
        left, right = _margins(page, width)
        text(left, 548, "PORTA NON STAMPABILE", 10, "Bold", _GOLD)
        y = 518
        for line in _title_lines(letter, title):
            text(left, y, line, 16)
            y -= 22
        pen.setStrokeColor(_LINE)
        pen.setLineWidth(0.6)
        pen.line(left, y + 8, right, y + 8)
        y -= 16
        missing = cards["verbs_without_card_by_door"].get(letter)
        if letter == "A":
            sense = "Tre semi seguono la regola. L'incrocio libero no."
        else:
            sense = "Senso: sconosciuto. Non è un via libera."
        lines = [
            f"Semi: {door['seeds']}. Pezzi nel serbatoio: {door['pieces']}.",
            f"Forma, non senso: {door['states']['FORMAL_PASS']} pezzi. "
            f"{door['states']['FORMAL_FAIL']} no, {door['states']['FORMAL_UNKNOWN']} dubbi.",
            sense,
            "Nessun numero da scegliere: non c'è un elenco.",
        ]
        if missing:
            lines.append(f"Verbo senza scheda: {missing}.")
        for line in lines:
            text(left, y, line, 12)
            y -= 26
        footer(page, "Nessun collegamento a un frammento")
        pen.showPage()

    for index, letter in enumerate(LETTERS):
        door = doors[letter]
        roles = (contracts.get(letter) or {}).get("roles") or ["", "", ""]
        for role_index, role in enumerate(roles):
            page = 29 + index * 3 + role_index
            left, right = _margins(page, width)
            text(left, 548, "TRACCIA NON STAMPATA", 10, "Bold", _GOLD)
            y = 518
            for line in _title_lines(letter, role, 42):
                text(left, y, line, 14)
                y -= 20
            pen.setStrokeColor(_LINE)
            pen.line(left, y + 6, right, y + 6)
            text(left, y - 28, "Nessun frammento viene stampato.", 14)
            text(left, y - 52, "Il senso non è verificato, quindi la pagina resta vuota di oracolo.", 11, "Body", _MUTED)
            if door["pieces"] == 0:
                text(left, y - 78, "In questa porta il serbatoio vecchio non ha pezzi.", 12)
            footer(page, "Diagnostico · non pubblicazione")
            pen.showPage()

    pen.save()
    stamp.write_text(key, encoding="utf-8")
    return {
        "ok": True,
        "path": str(_OUT),
        "pages": 100,
        "approved": False,
        "certified": False,
        "diagnostic": True,
        "invented_fragments": 0,
        "deficit_rows": deficit["rows"],
        "ready_doors": measured["ready_doors"],
    }
