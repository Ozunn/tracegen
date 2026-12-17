"""Diagnosi dei centri nuovi prima di qualsiasi correzione. Non stampa il libro."""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from studio.services.oracle_porte_verify import _morph, _tokens
from studio.services.porte_constituent import closed_predicate
from studio.services.porte_contract import lexical_lemma, load_contracts, match_contract

KIND = {
    "A": "D", "C": "NP_V_A_INF", "D": "N", "E": "N", "F": "NP_V_A_INF",
    "G": "N", "H": "D", "K": "N", "M": "P", "P": "D", "Q": "NP_V_A_INF",
}
SENSE = {
    "A": "rispettare_distanza", "C": "invitare_a_riconoscere", "D": "custodire_ricordo",
    "E": "custodire_ricordo", "F": "apprendere_dall_esperienza", "G": "favorire_legame",
    "H": "ponderare_scelta", "K": "dare_forma_idea", "M": "oltre_il_giudizio",
    "P": "custodire_confini", "Q": "ritrovare_ascolto",
}


def senses():
    found = {}
    for contract in load_contracts().get("contracts") or []:
        for sense in contract.get("senses") or []:
            found.setdefault(sense.get("id"), []).append(sense)
    return found


def banks(door):
    families = json.loads((ROOT / "Esperimenti/tg_scale_17/job/families.json").read_text(encoding="utf-8"))
    row = next(item for item in families["families"] if item.get("letter") == door)
    return row["banks"]


def main():
    catalog = senses()
    incoming = Path(__file__).resolve().parent / "_incoming" / "CASSELLARI"
    causes = Counter()
    for door, structure in KIND.items():
        sense = catalog[SENSE[door]][0]
        lemmas = set(sense.get("predicate") or [])
        old = banks(door)[1]
        pack = json.loads((incoming / f"{door}.json").read_text(encoding="utf-8"))
        texts = [item.get("text") for item in pack["banks"]["predicate"]]
        expected = pack.get("baseline_center_expected") or []
        missing = [item for item in expected if item not in old]
        extra = [item for item in old if item not in expected]
        print(f"  baseline_expected={len(expected)} missing={missing} extra={extra}")
        print(f"\n== {door} {structure} sense={SENSE[door]} old_center={len(old)} lemmas={len(lemmas)}")
        print(" OLD:", " | ".join(old[:4]))
        left, right = banks(door)[0], banks(door)[2]
        for text in texts:
            tokens = _tokens(text)
            lemma = lexical_lemma(tokens, _morph)
            closed = closed_predicate(tokens, _morph)
            hit = match_contract(structure, left[0], text, right[0])
            in_list = lemma in lemmas
            if hit.get("sense_id") == SENSE[door]:
                cause = "gia_nel_senso"
            elif not in_list:
                cause = "lemma_assente"
            elif not closed and structure != "D":
                cause = "predicato_non_chiuso"
            else:
                cause = hit.get("status") or "altro"
                if hit.get("sense_id") and hit.get("sense_id") != SENSE[door]:
                    cause = "altro_senso:" + hit.get("sense_id")
            causes[cause] += 1
            print(f"  {cause:22} lemma={lemma or '-':16} closed={closed} last={tokens[-1] if tokens else '-':8} {text}")
    print("\nCAUSES", dict(causes))


if __name__ == "__main__":
    main()
