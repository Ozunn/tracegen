"""Famiglie linguistiche, locale vs globale, controesempi lessicali."""
from __future__ import annotations

import json
from pathlib import Path

from domain import enumerate_paths
from grammar_indep import (
    classify_path,
    enumerate_valid,
    index_lexicon,
    local_pairwise_pos,
    number_chain_ok,
)

ROOT = Path(__file__).resolve().parent


def banks_from_pages(pages):
    return [[w["surface"] for w in p["words"]] for p in pages]


def run_family(name: str, data: dict, circular: bool = True) -> dict:
    pages = data["pages"]
    banks = banks_from_pages(pages)
    lengths = data.get("K_circular" if circular else "K_linear", data.get("K", [3]))
    paths = list(enumerate_paths(banks, lengths, circular))
    mode = "nvn" if data["valid_patterns"][0] == ["N", "V", "N"] else "detnvadv"
    stats = enumerate_valid(
        pages,
        banks,
        paths,
        data["valid_patterns"],
        data["agreement"],
        data.get("semantic_ok"),
        mode,
    )
    # FULL profile: tutte le combinazioni cartesiane devono passare G1
    full_ok = stats["g1_pass"] == stats["paths_total"]
    return {
        "family": name,
        "circular": circular,
        "lengths": lengths,
        "stats": stats,
        "full_profile_g1": full_ok,
        "full_profile_g2": stats["g2_pass"] == stats["paths_total"],
        "examples_pass": [
            w for w in (
                " ".join(words)
                for _, words, _, _ in paths
                if classify_path(
                    words,
                    index_lexicon(pages),
                    data["valid_patterns"],
                    data["agreement"],
                    data.get("semantic_ok"),
                    mode,
                )["G1"].startswith("PASS")
            )
        ][:5],
    }


def local_vs_global(data: dict) -> dict:
    pages = data["pages"]
    banks = banks_from_pages(pages)
    lex = index_lexicon(pages)
    paths = list(enumerate_paths(banks, data["K"], True))
    local_ok = global_ok = both_fail = local_only = 0
    witnesses = []
    for ids, words, start, d in paths:
        tokens = [lex[w] for w in words]
        pos = [t["pos"] for t in tokens]
        loc = local_pairwise_pos(pos, data["pairwise_allowed"])
        glob = tuple(pos) in {tuple(p) for p in data["global_patterns"]}
        if data.get("require_number_chain"):
            glob = glob and number_chain_ok(tokens)
        if loc:
            local_ok += 1
        if glob:
            global_ok += 1
        if loc and not glob:
            local_only += 1
            if len(witnesses) < 10:
                witnesses.append({"words": list(words), "pos": pos, "ids": list(ids)})
        if not loc and not glob:
            both_fail += 1
    return {
        "paths": len(paths),
        "local_ok": local_ok,
        "global_ok": global_ok,
        "local_ok_global_fail": local_only,
        "both_fail": both_fail,
        "witnesses": witnesses,
        "thesis": (
            "Compatibilita locale a coppie non implica validita della frase intera."
        ),
    }


def negatives(corpus: dict) -> list:
    # Lex unione per classificare i negativi noti
    lex = {}
    for key in ("F_pair_symmetric", "F_rich_asymmetric", "F_local_vs_global"):
        lex.update(index_lexicon(corpus[key]["pages"]))
    # Aggiungi token negativi sintetici
    lex.setdefault("alimenta", {"surface": "alimenta", "pos": "V", "num": "sg"})
    lex.setdefault("oggi", {"surface": "oggi", "pos": "ADV"})
    lex.setdefault("significa", {"surface": "significa", "pos": "V", "num": "sg"})
    results = []
    for neg in corpus["negatives"]:
        words = neg["words"]
        g0 = "PASS" if len(words) >= 2 else "FAIL"
        if g0 == "FAIL":
            results.append({**neg, "observed": {"G0": g0, "G1": "NOT_TESTED"}})
            continue
        # Usa pattern ricco o nvn a seconda della lunghezza
        if len(words) == 3:
            patterns = [["N", "V", "N"]]
            agreement = "subject_verb_number"
            sem = corpus["F_pair_symmetric"]["semantic_ok"]
            mode = "nvn"
        elif len(words) == 4:
            patterns = [["DET", "N", "V", "ADV"]]
            agreement = "det_noun_gender_number_and_noun_verb_number"
            sem = corpus["F_rich_asymmetric"]["semantic_ok"]
            mode = "detnvadv"
        else:
            patterns = [["ADV"]]
            agreement = "subject_verb_number"
            sem = None
            mode = None
        # Se token mancanti, G1 fail
        if any(w not in lex for w in words):
            observed = {"G0": g0, "G1": "FAIL:unknown_token", "G2": "NOT_TESTED"}
        else:
            observed = classify_path(words, lex, patterns, agreement, sem, mode)
        results.append({**neg, "observed": observed})
    return results


def incompatibility_full_rich() -> dict:
    """Dimostra tensione FULL + linguaggio ricco + bidirezionalita."""
    # Se K={2} e FULL, ogni coppia adiacente in entrambi gli ordini deve essere frase.
    # Con DET+N avanti OK, ma N+DET indietro raramente e frase.
    forward_ok = ("la", "pazienza")  # DET N
    backward_fail = ("pazienza", "la")  # N DET
    return {
        "requirement": "FULL + start ovunque + entrambe le direzioni + k=2 ammesso",
        "forward_pair": forward_ok,
        "backward_pair": backward_fail,
        "conflict": (
            "La stessa adiacenza di pagine produce DET-N in una direzione e N-DET "
            "nell'altra. Se entrambe devono essere frasi complete, o si impoverisce "
            "il lessico a schemi palindromici/simmetrici, o si esclude k=2, o si "
            "rinuncia al profilo FULL su tutte le parole."
        ),
        "options": [
            "A: profilo non-FULL (parole tipizzate per ruolo di pagina)",
            "B: K solo lunghezze strutturali simmetrizzabili (es. N V N)",
            "C: direzione unica (rompe requisito autore)",
            "D: stop non a k=2 ma solo a schemi chiusi riconosciuti su carta",
        ],
    }


def main() -> None:
    corpus = json.loads((ROOT / "corpus_mini.json").read_text(encoding="utf-8"))
    report = {
        "F_pair_symmetric": run_family("F_pair_symmetric", corpus["F_pair_symmetric"]),
        "F_rich_asymmetric": run_family("F_rich_asymmetric", corpus["F_rich_asymmetric"]),
        "local_vs_global": local_vs_global(corpus["F_local_vs_global"]),
        "negatives": negatives(corpus),
        "incompatibility_full_rich": incompatibility_full_rich(),
    }
    pages = corpus["F_deadend_demo"]["pages"]
    banks = banks_from_pages(pages)
    paths_lin = list(enumerate_paths(banks, [4], False))
    paths_cir = list(enumerate_paths(banks, [4], True))
    report["deadend_path_counts"] = {
        "linear_k4_paths": len(paths_lin),
        "circular_k4_paths": len(paths_cir),
        "linear_starts_covered": sorted({s for _, _, s, d in paths_lin}),
        "circular_starts_covered": sorted({s for _, _, s, d in paths_cir}),
        "linear_missing_start_dirs": [
            {"start": s, "dir": d}
            for s in range(4)
            for d in (1, -1)
            if not any(st == s and dd == d for _, _, st, dd in paths_lin)
        ],
    }
    out = ROOT / "results" / "exp_linguistics.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "wrote": str(out),
        "pair_full_g1": report["F_pair_symmetric"]["full_profile_g1"],
        "rich_full_g1": report["F_rich_asymmetric"]["full_profile_g1"],
        "local_only": report["local_vs_global"]["local_ok_global_fail"],
        "linear_missing": len(report["deadend_path_counts"]["linear_missing_start_dirs"]),
    }, indent=2))


if __name__ == "__main__":
    main()
