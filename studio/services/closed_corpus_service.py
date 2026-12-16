"""Misura P001: catalogo, schede, porte, sandbox. Non promuove e non certifica."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from studio.services import closed_corpus_doors as DOORS
from studio.services import closed_corpus_oracle as OR
from studio.services import closed_corpus_parse as PARSE
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "Esperimenti" / "p001_corpus_chiuso"
REPORT = OUT / "REPORT.json"


def _role_of(card: dict[str, Any]) -> str:
    value = card.get("upos_value")
    if isinstance(value, list):
        upos = {str(x) for x in value}
    elif value:
        upos = {str(value)}
    else:
        upos = set()
    for role in ("VERB", "NOUN", "ADJ", "ADV"):
        if role in upos:
            return role
    return "FUNC"


def _steps(tokens: list[str], profiles: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    steps = []
    for tok in tokens:
        card = profiles.get(tok) or {}
        value = card.get("upos_value")
        upos = [str(x) for x in value] if isinstance(value, list) else ([str(value)] if value else [])
        steps.append(
            {
                "form": tok,
                "role": _role_of(card),
                "lmp_upos": upos,
                "tags": list(card.get("tags") or []),
                "lemmas": list(card.get("lemmas") or []),
            }
        )
    return steps


def _compose(tokens: list[str], profiles: dict[str, dict[str, Any]]) -> dict[str, Any]:
    from studio.services.lmp_unifier import compose_path

    out = compose_path(_steps(tokens, profiles))
    return {
        "ok": bool(out.get("ok")),
        "reason": out.get("reason") or "",
        "text": " ".join(tokens),
    }


def _blacklist(forms: set[str]) -> list[str]:
    path = BOX.LIVE_DATA / "project.json"
    if not path.is_file():
        return []
    proj = json.loads(path.read_text(encoding="utf-8"))
    from studio.services.exclusion_registry import active_form_keys

    keys = active_form_keys(proj)
    return sorted(form for form in forms if form.casefold() in keys)


def _p002(oracle: dict[str, Any], agg: dict[str, Any], black: list[str]) -> list[str]:
    best = oracle["best_closed"]["sentences"]
    lines = [
        f"Il gruppo piu' grande senza frasi estranee copre {best} frasi, non 1000.",
        "P002 non deve aggiungere sinonimi. Servono strutture intere, non parole sparse.",
        "Se due blocchi condividono un simbolo, la loro unione non e' piu' chiusa.",
        "Il rettangolo resta un candidato da laboratorio, non un simbolo del libro.",
    ]
    if agg.get("not_in_morph_n"):
        lines.append(
            "Forme assenti da Morph-it: " + ", ".join(agg["not_in_morph"][:12])
        )
    if agg.get("consigli_with_imperative_form"):
        lines.append(
            f"Il filtro imperativo, lasciato acceso, nasconderebbe forme dentro "
            f"{agg['consigli_with_imperative_form']} consigli. Nel collaudo non e' stato spento "
            "sulla libreria: i consigli restano nel corpus di prova."
        )
    if black:
        lines.append("Gia' in blacklist, non rimosse: " + ", ".join(black[:12]))
    lines.append(
        f"Forma massima su un simbolo: {oracle['density']['max_forme_su_un_simbolo']}. "
        "Per 300 forme a pagina questo pack non basta."
    )
    return lines


def _plain(summary: dict[str, Any]) -> str:
    roles = summary["roles"]
    blocks = summary["blocks"]
    witness = summary.get("witness") or []
    return "\n".join(
        [
            f"Frasi candidate: {summary['n']}. Riflessioni {roles['riflessioni']}, consigli {roles['consigli']}.",
            f"Blocchi: {blocks['blocks_n']}. Chiusi da soli: {blocks['closed_n']}. Aperti da soli: {blocks['open_n']}.",
            "Il numero del blocco non e' stampato sul libro, quindi il lettore vede i blocchi fusi.",
            "Frase estranea di esempio: " + (" ".join(witness) if witness else "nessuna"),
            f"Senza estranee si coprono al massimo {summary['best_closed_sentences']} frasi, non mille.",
            f"Senza rettangolo restano {summary.get('without_rectangle')} frasi. "
            f"Le {summary.get('with_rectangle')} da cinque parole restano in archivio ma fuori da quel perimetro.",
            "Quei due gruppi non sono i consigli: i consigli sono sparsi nelle frasi da 3, 4 e 5 parole.",
            "Le porte Mix usate davvero sono la categoria della parola e la valenza del verbo.",
            "Le altre porte della scheda non vengono usate come filtro invisibile.",
            summary.get("door_line") or "",
            summary.get("path_line") or "",
            "Target 100 pagine per circa 300 forme: non dimostrato. Nessuna certificazione.",
        ]
    )


def run(dest: Path | None = None, *, profile: bool = True) -> dict[str, Any]:
    rows = PARSE.load_csv()
    txt = PARSE.load_txt_lines()
    validation = PARSE.validate_rows(rows, txt)
    if not validation["ok"]:
        return {"ok": False, "validation": validation}
    oracle = OR.full_oracle(rows)
    forms = sorted({tok for row in rows for tok in row["tokens"]})
    profiles: dict[str, dict[str, Any]] = {}
    agg: dict[str, Any] = {"occurrences_n": 0, "forms_n": len(forms), "profiled": False}
    door: dict[str, Any] = {"ok": False, "reason": "schede_non_calcolate"}
    paths: dict[str, Any] = {}
    if profile:
        profiles = DOORS.profile_unique(forms)
        occs = DOORS.occurrence_rows(rows, profiles)
        agg = DOORS.aggregate(occs, rows)
        agg["profiled"] = True
        verb = next((tok for tok in forms if _role_of(profiles.get(tok) or {}) == "VERB"), forms[0])
        door = DOORS.door_demo(verb, "VERB")
        fused = oracle["signatures"]
        witness = None
        for stat in fused:
            if stat.get("witness"):
                witness = stat["witness"]
                break
        paths = {
            "frase_del_corpus": _compose(rows[0]["tokens"], profiles),
            "frase_estranea": _compose(witness, profiles) if witness else None,
        }
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "staging").mkdir(parents=True, exist_ok=True)
        occ_path = OUT / "staging" / "occorrenze.jsonl"
        occ_path.write_text(
            "\n".join(json.dumps(o, ensure_ascii=False) for o in occs) + "\n",
            encoding="utf-8",
        )
    else:
        witness = None
        for stat in oracle["signatures"]:
            if stat.get("witness"):
                witness = stat["witness"]
                break
    black = _blacklist(set(forms)) if profile else []
    box = {"ok": False, "reason": "avvio_separato_rimosso", "dest": str(dest or "")}
    PARSE.write_jsonl(rows, OUT / "staging" / "P001.jsonl")
    summary = {
        "ok": True,
        "n": len(rows),
        "validation": validation,
        "roles": oracle["roles"],
        "lengths": oracle["lengths"],
        "without_rectangle": sum(1 for r in rows if not r["rectangle_experimental"]),
        "with_rectangle": sum(1 for r in rows if r["rectangle_experimental"]),
        "five_word_roles": {
            "RIFLESSIONE": sum(1 for r in rows if r["length"] == 5 and r["role"] == "RIFLESSIONE"),
            "CONSIGLIO_DIRETTO": sum(1 for r in rows if r["length"] == 5 and r["role"] == "CONSIGLIO_DIRETTO"),
        },
        "blocks": {
            "blocks_n": oracle["blocks"]["blocks_n"],
            "closed_n": oracle["blocks"]["closed_n"],
            "open_n": oracle["blocks"]["open_n"],
        },
        "best_closed_sentences": oracle["best_closed"]["sentences"],
        "best_closed_exhaustive": oracle["best_closed"]["exhaustive"],
        "witness": witness,
        "collisions": oracle["collisions"],
        "density": oracle["density"],
        "profiles": agg,
        "door": door,
        "paths": paths,
        "blacklist_hits": black,
        "sandbox": {k: box.get(k) for k in ("ok", "reason", "path", "split_tokens")},
        "original_report_json": "ASSENTE_NEL_PACCHETTO",
        "certified": False,
        "current_touched": False,
        "live_library_written": False,
    }
    summary["p002"] = _p002(oracle, agg, black)
    summary["door_line"] = (
        f"Porta {door.get('door_id')}: prima {'entra' if door.get('admitted_before') else 'non entra'}, "
        f"dopo la modifica {'entra' if door.get('admitted_after_alter') else 'non entra'}."
        if door.get("door_id")
        else ""
    )
    real = (paths.get("frase_del_corpus") or {})
    alien = (paths.get("frase_estranea") or {})
    summary["path_line"] = (
        f"Percorso linguistico della prima frase: {'regge' if real.get('ok') else 'non regge'}. "
        f"Percorso della frase estranea: {'regge lo stesso' if alien.get('ok') else 'non regge'}."
    )
    summary["plain"] = _plain(summary)
    body = {
        "summary": summary,
        "oracle": oracle,
        "p002": summary["p002"],
    }
    OUT.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(body, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def status() -> dict[str, Any]:
    if not REPORT.is_file():
        return {"ok": False, "reason": "misura_assente", "plain": "La misura P001 non e' ancora stata eseguita."}
    body = json.loads(REPORT.read_text(encoding="utf-8"))
    summary = body.get("summary") or {}
    summary["ok"] = True
    return summary
