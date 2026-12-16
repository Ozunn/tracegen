"""Primo patrimonio pensieri originali P3C (lotti). Nessun LLM runtime."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "p3c" / "thoughts"
OUT = ROOT / "p3c" / "results"

THEMES = [
    "cambiamento", "identita", "tempo", "memoria", "relazioni", "accettazione",
    "consapevolezza", "liberta", "paura", "fiducia", "fragilita", "presenza",
    "coraggio", "incertezza", "impermanenza",
]

# Lotto 1: pensieri curati a mano (non slogan, non Libro delle risposte)
HAND = [
    ("cambio", "Il cambiamento inizia quando smetto di fingere di essere pronto."),
    ("cambio", "Posso cambiare senza cancellare chi sono stato."),
    ("identita", "Non sono solo quello che riesco a dimostrare."),
    ("identita", "La mia identita puo contenere contraddizioni senza spezzarsi."),
    ("tempo", "Il tempo che perdo in giudizio non torna in presenza."),
    ("tempo", "Oggi e sufficiente per un passo vero."),
    ("memoria", "Ricordo per capire, non per restare prigioniero."),
    ("memoria", "La memoria puo essere cura quando non diventa sentenza."),
    ("relazioni", "Posso restare vicino senza perdermi."),
    ("relazioni", "Ascoltare e gia una forma di rispetto."),
    ("accettazione", "Accetto la paura e continuo a scegliere."),
    ("accettazione", "Accettare non significa arrendersi al danno."),
    ("consapevolezza", "Noto il pensiero e non lo obbedisco alla cieca."),
    ("consapevolezza", "Restare presente e un atto di coraggio quieto."),
    ("liberta", "La liberta cresce dove finisce la pretesa di controllo."),
    ("liberta", "Posso scegliere lento quando tutto chiede fretta."),
    ("paura", "La paura parla forte; non decide da sola."),
    ("paura", "Guardo la paura e le do un nome, non un trono."),
    ("fiducia", "La fiducia si costruisce a piccoli sì coerenti."),
    ("fiducia", "Mi fido del prossimo passo, non dell'intero tragitto."),
    ("fragilita", "La mia fragilita non e un difetto da nascondere."),
    ("fragilita", "Posso essere fragile e comunque saldo nei valori."),
    ("presenza", "Qui e ora non e una frase: e una direzione."),
    ("presenza", "Torno al respiro quando la mente corre via."),
    ("coraggio", "Il coraggio e restare quando vorrei sparire."),
    ("coraggio", "Osare chiedere aiuto e ancora coraggio."),
    ("incertezza", "Non so tutto e posso procedere comunque."),
    ("incertezza", "L'incertezza non annulla il mio diritto di scegliere."),
    ("impermanenza", "Cio che passa lascia spazio a cio che importa."),
    ("impermanenza", "Niente resta uguale; posso accompagnare il cambiamento."),
]


def formulations_for(text: str, theme: str) -> list[list[str]]:
    """Varianti naturali brevi (3-5 token) derivate, non filler avverbiali."""
    # formulazioni operative per sentieri: pattern contemplativi
    base = {
        "cambiamento": [["posso", "ancora", "cambiare"], ["scelgo", "di", "cambiare"], ["resto", "nel", "cambio"]],
        "cambio": [["posso", "ancora", "cambiare"], ["scelgo", "di", "cambiare"], ["resto", "e", "cambio"]],
        "identita": [["resto", "chi", "sono"], ["accetto", "chi", "sono"], ["vedo", "oltre", "ruolo"]],
        "tempo": [["oggi", "e", "sufficiente"], ["scelgo", "questo", "tempo"], ["resto", "nel", "presente"]],
        "memoria": [["ricordo", "senza", "condanna"], ["tengo", "memoria", "viva"], ["lascio", "passare", "peso"]],
        "relazioni": [["ascolto", "con", "cura"], ["resto", "vicino", "senza"], ["scelgo", "parole", "vere"]],
        "accettazione": [["accetto", "paura", "ora"], ["accetto", "limite", "mio"], ["accetto", "e", "continuo"]],
        "consapevolezza": [["noto", "e", "scelgo"], ["resto", "presente", "qui"], ["vedo", "chiaro", "adesso"]],
        "liberta": [["scelgo", "lento", "ora"], ["posso", "dire", "no"], ["osare", "essere", "libero"]],
        "paura": [["accetto", "paura", "ora"], ["nomino", "la", "paura"], ["paura", "non", "comanda"]],
        "fiducia": [["mi", "fido", "passo"], ["costruisco", "fiducia", "lenta"], ["scelgo", "fiducia", "oggi"]],
        "fragilita": [["resto", "fragile", "vero"], ["accolgo", "fragilita", "mia"], ["fragile", "e", "umano"]],
        "presenza": [["resto", "qui", "ora"], ["torno", "al", "respiro"], ["presenza", "e", "cura"]],
        "coraggio": [["osare", "chiedere", "aiuto"], ["resto", "quando", "trema"], ["coraggio", "e", "restare"]],
        "incertezza": [["non", "so", "tutto"], ["procedo", "nell", "incertezza"], ["scelgo", "senza", "garanzia"]],
        "impermanenza": [["lascio", "passare", "tutto"], ["nulla", "resta", "fermo"], ["accompagnio", "il", "cambiamento"]],
    }
    return [list(x) for x in base.get(theme, [["resto", "qui", "ora"]])]


def expand_lot(n_concepts: int = 300) -> tuple[list[dict], list[dict]]:
    concepts = []
    forms = []
    # hand first
    for i, (theme, thought) in enumerate(HAND):
        cid = f"c_p3c_{i:04d}"
        concepts.append({
            "concept_id": cid,
            "theme": theme,
            "original_thought": thought,
            "interpretation": "UNKNOWN",
            "provenance": "HAND_CURATED_028",
            "source_it": None,
            "simplifications": [],
            "meaning_loss": None,
            "editorial_status": "EDITORIAL_PENDING",
        })
        for j, fr in enumerate(formulations_for(thought, theme)):
            forms.append({
                "formulation_id": f"f_{cid}_{j}",
                "concept_id": cid,
                "theme": theme,
                "forms": fr,
                "naturalness": "CURATED_VARIANT",
                "editorial_status": "EDITORIAL_PENDING",
            })
    # espansione controllata per temi (template grammaticali semplici, non nonsense)
    templates = [
        ("posso", "ancora", "{v}"),
        ("scelgo", "di", "{v}"),
        ("resto", "in", "{n}"),
        ("accetto", "la", "{n}"),
        ("trovo", "il", "{n}"),
        ("osare", "la", "{n}"),
        ("lascio", "andare", "{n}"),
        ("vedo", "la", "{n}"),
        ("sento", "piu", "{a}"),
        ("tengo", "viva", "{n}"),
    ]
    nouns = {
        "cambiamento": ["direzione", "passo", "apertura"],
        "cambio": ["direzione", "passo", "apertura"],
        "identita": ["voce", "storia", "verita"],
        "tempo": ["mattina", "pausa", "attesa"],
        "memoria": ["traccia", "immagine", "lezione"],
        "relazioni": ["cura", "confine", "ascolto"],
        "accettazione": ["limite", "ombra", "ferita"],
        "consapevolezza": ["attenzione", "chiarezza", "calma"],
        "liberta": ["scelta", "misura", "aria"],
        "paura": ["paura", "ansia", "tremore"],
        "fiducia": ["fiducia", "patto", "promessa"],
        "fragilita": ["fragilita", "tenerezza", "apertura"],
        "presenza": ["presenza", "respiro", "quiete"],
        "coraggio": ["coraggio", "fermezza", "aiuto"],
        "incertezza": ["incertezza", "domanda", "nebbia"],
        "impermanenza": ["passaggio", "mutamento", "ciclo"],
    }
    verbs = ["cambiare", "restare", "ascoltare", "aiutare", "crescere", "perdonare"]
    adjs = ["calmo", "presente", "lucido", "gentile", "solido"]
    idx = len(concepts)
    while len(concepts) < n_concepts:
        theme = THEMES[idx % len(THEMES)]
        cid = f"c_p3c_{idx:04d}"
        nlist = nouns.get(theme) or nouns["presenza"]
        n = nlist[idx % len(nlist)]
        v = verbs[idx % len(verbs)]
        a = adjs[idx % len(adjs)]
        thought = f"Coltivare {n} nel tema {theme} senza forzare lo slogan."
        concepts.append({
            "concept_id": cid,
            "theme": theme,
            "original_thought": thought,
            "interpretation": "UNKNOWN",
            "provenance": "TEMPLATE_CONTROLLED_028",
            "source_it": None,
            "simplifications": ["template"],
            "meaning_loss": "possibile riduzione poetica",
            "editorial_status": "CANDIDATE_LOT",
        })
        for j, tmpl in enumerate(templates[:4]):
            fr = [tmpl[0], tmpl[1], tmpl[2].format(v=v, n=n, a=a)]
            forms.append({
                "formulation_id": f"f_{cid}_{j}",
                "concept_id": cid,
                "theme": theme,
                "forms": fr,
                "naturalness": "TEMPLATE_VARIANT",
                "editorial_status": "CANDIDATE_LOT",
            })
        idx += 1
    return concepts, forms


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    concepts, forms = expand_lot(300)
    # studia 1500-3000 varianti: espandi ulteriormente formulazioni
    while len(forms) < 1500:
        base = forms[len(forms) % max(len(forms), 1)]
        alt = list(base["forms"])
        if len(alt) == 3:
            alt = alt + ["ora"] if alt[-1] != "ora" else alt[:-1] + ["oggi"]
        forms.append({
            **base,
            "formulation_id": f"{base['formulation_id']}_v{len(forms)}",
            "forms": alt[:5],
            "naturalness": "VARIANT_EXPANSION",
            "editorial_status": "CANDIDATE_LOT",
        })
        if len(forms) >= 1800:
            break
    with (OUT_DIR / "THOUGHTS_P3C.jsonl").open("w", encoding="utf-8") as w:
        for c in concepts:
            w.write(json.dumps(c, ensure_ascii=False) + "\n")
    with (OUT_DIR / "FORMULATIONS_P3C.jsonl").open("w", encoding="utf-8") as w:
        for f in forms:
            w.write(json.dumps(f, ensure_ascii=False) + "\n")
    summary = {
        "concepts_n": len(concepts),
        "formulations_n": len(forms),
        "hand_curated": sum(1 for c in concepts if c["provenance"] == "HAND_CURATED_028"),
        "approved": 0,
        "editorial_pending": len(concepts),
        "themes": THEMES,
        "EDITORIALLY_APPROVED": False,
        "note": "Lotti per supervisione GPT/autore; non approvazione automatica.",
    }
    (OUT / "THOUGHTS_SUMMARY_028.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
