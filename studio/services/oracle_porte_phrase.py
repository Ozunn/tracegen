"""Letture che il gruppo semplice non copriva: determinanti e complemento oggetto."""
from __future__ import annotations

from typing import Any

_INDEF = {"certo", "alcuno", "molto", "poco", "tanto", "vario", "diverso", "nessuno"}


def _feat(feats: str, name: str) -> str:
    for part in str(feats).split("|"):
        if part.startswith(name + "="):
            return part.split("=", 1)[1]
    return ""


def adverbial(tok: dict[str, Any], finite_ready: bool, expect_inf: bool) -> bool:
    from studio.services.oracle_porte_context import _finite, _infinitive

    if not any(row["upos"] == "ADV" for row in tok["readings"]):
        return False
    if expect_inf and _infinitive(tok) is not None:
        return False
    if not finite_ready and _finite(tok) is not None:
        return False
    return True


def indef_row(words: list[dict[str, Any]], index: int) -> dict[str, str] | None:
    from studio.services.oracle_porte_context import _noun

    if index + 1 >= len(words):
        return None
    nxt = words[index + 1]
    for row in words[index]["readings"]:
        kind = row["upos"]
        indefinite = kind == "ADJ" and str(row.get("lemma") or "") in _INDEF
        determiner = kind == "DET" and _feat(row["feats"], "PronType") in {"Ind", "Int"}
        if not indefinite and not determiner:
            continue
        gender = _feat(row["feats"], "Gender")
        number = _feat(row["feats"], "Number")
        if _noun(nxt, gender, number) is not None:
            return row
    return None


def pre_nominal(words: list[dict[str, Any]], index: int, gender: str, number: str) -> bool:
    from studio.services.oracle_porte_context import _adj, _noun

    if index >= len(words):
        return False
    if _adj(words[index], gender, number) is None and not agrees_participle(words[index], gender, number):
        return False
    if index + 1 >= len(words):
        return False
    if _noun(words[index], gender, number) is not None and _noun(words[index + 1], gender, number) is None:
        return False
    return True


def agrees_participle(tok: dict[str, Any], gender: str, number: str, allow_finite: bool = False) -> bool:
    from studio.services.oracle_porte_context import _finite

    if not allow_finite and _finite(tok) is not None:
        return False
    for row in tok["readings"]:
        if row["upos"] != "VERB" or _feat(row["feats"], "VerbForm") != "Part":
            continue
        got_g = _feat(row["feats"], "Gender")
        got_n = _feat(row["feats"], "Number")
        if gender and got_g and got_g != gender:
            continue
        if number and got_n and got_n != number:
            continue
        return True
    return False


def post_nominal(words: list[dict[str, Any]], index: int, gender: str, number: str, blocked: list[str]) -> int:
    """Dopo il nome: aggettivo, participio, «meno invadente», oppure «formulata male»."""
    from studio.services.oracle_porte_context import _adj

    taken = False
    while index < len(words):
        if _adj(words[index], gender, number) is not None or agrees_participle(words[index], gender, number, True):
            if any(row["upos"] == "VERB" for row in words[index]["readings"]):
                blocked.append(words[index]["form"])
            taken = True
            index += 1
            continue
        nxt = index + 1
        has_adv = any(row["upos"] == "ADV" for row in words[index]["readings"])
        if has_adv and nxt < len(words) and (
            _adj(words[nxt], gender, number) is not None or agrees_participle(words[nxt], gender, number, True)
        ):
            index += 1
            continue
        if taken and nxt == len(words) and has_adv:
            index += 1
            continue
        break
    return index


def object_end(words: list[dict[str, Any]], index: int, finite: dict[str, str] | None, expect_inf: bool, expect_a: bool) -> int | None:
    from studio.services.oracle_porte_context import _adj, _adp, _nominal, _noun

    if finite is None or expect_inf or expect_a or index >= len(words):
        return None
    if _nominal(words[index:]) is not None:
        return len(words)
    lemma = str(finite.get("lemma") or "")
    if lemma in {"essere", "sembrare"} and index + 1 == len(words) and _adj(words[index], "", "") is not None:
        return len(words)
    if index + 1 == len(words) and _adp(words[index]):
        return len(words)
    if _noun(words[index], "", "") is None:
        return None
    cursor = index + 1
    while cursor < len(words) and _adj(words[cursor], "", "") is not None:
        cursor += 1
    if cursor == len(words):
        return len(words)
    if cursor + 1 == len(words) and _adp(words[cursor]):
        return len(words)
    return None


def relative_end(words: list[dict[str, Any]], index: int) -> int:
    """Un «che» seguito dal verbo chiude il nome, anche con «ne», «hai rispettato» o un infinito."""
    from studio.services.oracle_porte_context import _finite, _infinitive, _noun, _upos

    if index >= len(words) or words[index]["form"] != "che":
        return index
    start = index + 1
    if (
        start + 1 < len(words)
        and _upos(words[start], "PRON")
        and words[start]["form"] not in {"che", "ciò"}
        and _finite(words[start + 1]) is not None
    ):
        start += 1
    if start < len(words) and words[start]["form"] == "non" and start + 1 < len(words) and _finite(words[start + 1]) is not None:
        start += 1
    if start >= len(words) or _finite(words[start]) is None:
        return index
    finite = _finite(words[start]) or {}
    lemma = str(finite.get("lemma") or "")
    if lemma in {"potere", "dovere", "volere"} and start + 2 == len(words) and _infinitive(words[start + 1]) is not None:
        return len(words)
    if (
        lemma in {"potere", "dovere", "volere"}
        and start + 3 == len(words)
        and words[start + 1]["form"] == "ancora"
        and _infinitive(words[start + 2]) is not None
    ):
        return len(words)
    if start + 2 == len(words) and _infinitive(words[start + 1]) is not None:
        return len(words)
    if start + 2 == len(words) and lemma in {"avere", "essere"} and agrees_participle(words[start + 1], "", "", True):
        return len(words)
    if start + 2 == len(words) and _noun(words[start + 1], "", "") is not None:
        return len(words)
    if start + 1 == len(words):
        return len(words)
    return index


def cio_phrase(words: list[dict[str, Any]]) -> dict[str, Any] | None:
    """«Ciò che» più un verbo è un nome. Non è un via libera."""
    from studio.services.oracle_porte_context import _upos

    if not words or words[0]["form"] != "ciò" or not _upos(words[0], "PRON"):
        return None
    if relative_end(words, 1) != len(words):
        return None
    return {
        "head": "ciò",
        "gender": "",
        "number": "",
        "person": "3",
        "fillers": 0,
        "blocked_verbs": [],
    }


_SPOKEN = {
    ("valuta", "NOUN"): "vàluta",
    ("valuta", "VERB"): "valùta",
    ("ancora", "NOUN"): "àncora",
    ("ancora", "VERB"): "àncora",
    ("ancora", "ADV"): "ancóra",
}


def nominal_head(words: list[dict[str, Any]], index: int, gender: str, number: str) -> dict[str, str] | None:
    """Il nome, oppure «le altre» quando non segue un altro nome."""
    from studio.services.oracle_porte_context import _match, _noun

    found = _noun(words[index], gender, number)
    if found is not None:
        return found
    if index + 1 != len(words):
        return None
    for row in words[index]["readings"]:
        if str(row.get("lemma") or "") != "altro" or row["upos"] not in {"PRON", "ADJ"}:
            continue
        if _match(row, gender, number):
            return row
    return None


def infinitive_noun(words: list[dict[str, Any]]) -> dict[str, Any] | None:
    """«Ascoltare una critica» è un nome: l'azione, non un verbo della frase."""
    from studio.services.oracle_porte_context import _infinitive

    if not words or _infinitive(words[0]) is None:
        return None
    if len(words) > 1 and object_end(words, 1, _infinitive(words[0]), False, False) != len(words):
        return None
    return {
        "head": str((_infinitive(words[0]) or {}).get("lemma") or words[0]["form"]),
        "gender": "",
        "number": "",
        "person": "3",
        "fillers": 0,
        "blocked_verbs": [],
    }


def bare_noun(words: list[dict[str, Any]]) -> dict[str, Any] | None:
    """«Dettagli dimenticati»: un nome senza articolo, con l'aggettivo attaccato."""
    from studio.services.oracle_porte_context import _noun

    if len(words) < 2:
        return None
    head = _noun(words[0], "", "")
    if head is None:
        return None
    gender = _feat(head.get("feats") or "", "Gender")
    number = _feat(head.get("feats") or "", "Number")
    blocked: list[str] = []
    if post_nominal(words, 1, gender, number, blocked) != len(words):
        return None
    return {
        "head": str(head.get("lemma") or words[0]["form"]),
        "gender": gender,
        "number": number,
        "person": "3",
        "fillers": 0,
        "blocked_verbs": blocked,
    }


def fronted_noun(words: list[dict[str, Any]]) -> dict[str, Any] | None:
    """«Aperta la possibilità»: l'aggettivo sta prima, il nome è quello che segue."""
    from studio.services.oracle_porte_context import _adj, _art, _nominal

    if len(words) < 2 or _art(words[1]) is None:
        return None
    art = _art(words[1]) or {}
    gender = _feat(art.get("feats") or "", "Gender")
    number = _feat(art.get("feats") or "", "Number")
    if _adj(words[0], gender, number) is None and not agrees_participle(words[0], gender, number, True):
        return None
    return _nominal(words[1:])


def quantifier_art(words: list[dict[str, Any]], index: int) -> int:
    """«Tutte le alternative»: il «tutte» sta prima dell'articolo."""
    from studio.services.oracle_porte_context import _art

    if index + 1 >= len(words) or _art(words[index + 1]) is None:
        return index
    for row in words[index]["readings"]:
        if row["upos"] == "DET" and _feat(row.get("feats") or "", "PronType") == "Ind":
            return index + 1
    return index


def whoever_end(words: list[dict[str, Any]], index: int) -> bool:
    """«Di chi arriva» chiude il nome: chi, e il verbo, e nient'altro."""
    from studio.services.oracle_porte_context import _finite

    return index + 2 == len(words) and words[index]["form"] == "chi" and _finite(words[index + 1]) is not None


def inf_object(words: list[dict[str, Any]], index: int) -> bool:
    """«Di decidere» o «di usare le altre»: l'infinito chiude il nome."""
    from studio.services.oracle_porte_context import _infinitive, _nominal

    if index == 0 or words[index - 1]["form"] not in {"di", "a", "per"}:
        return False
    if _infinitive(words[index]) is None:
        return False
    return index + 1 == len(words) or _nominal(words[index + 1:]) is not None


def prep_nominal(words: list[dict[str, Any]]) -> dict[str, Any] | None:
    """«Senza svanire» e «prima di avere»: la preposizione sta prima di un nome già letto."""
    from studio.services.oracle_porte_context import _adp, _nominal

    if len(words) > 2 and words[0]["form"] == "prima" and words[1]["form"] == "di":
        return _nominal(words[2:])
    if len(words) > 1 and _adp(words[0]):
        return _nominal(words[1:])
    return None


def spoken(form: str, kind: str) -> str:
    """Accento solo per dire la parola. Non riscrive la frase."""
    return _SPOKEN.get((form.casefold(), kind), "")
