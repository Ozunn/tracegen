"""Primo lotto editoriale reale: 100 pensieri distinti, senza template."""
from __future__ import annotations

import csv
import hashlib
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_TH = ROOT / "p3c" / "thoughts"
OUT = ROOT / "p3c" / "results"

# 100 pensieri originali (italiano naturale). Nessun template "Coltivare X".
THOUGHTS: list[tuple[str, str]] = [
    ("t001", "Il silenzio custodisce ricordi che non chiedono voce."),
    ("t002", "Il silenzio custodisce segreti senza giudicarli."),
    ("t003", "Il silenzio custodisce domande ancora senza risposta."),
    ("t004", "Posso cambiare direzione senza tradire chi sono."),
    ("t005", "Posso cambiare ritmo quando il corpo chiede ascolto."),
    ("t006", "Posso restare qui senza dover spiegare tutto."),
    ("t007", "Resto qui con cura per non farmi violenza."),
    ("t008", "Resto qui con pazienza mentre il dubbio passa."),
    ("t009", "Accetto i limiti senza rinunciare al desiderio."),
    ("t010", "Accetto il tempo che serve a ogni maturazione."),
    ("t011", "La libertà nasce quando smetto di fingere."),
    ("t012", "La libertà cresce se rispetto anche quella altrui."),
    ("t013", "Ogni fine contiene un inizio ancora invisibile."),
    ("t014", "Ogni fine lascia tracce che insegnano dolcezza."),
    ("t015", "Non sono solo le mie ferite: sono anche la cura."),
    ("t016", "Non sono solo i miei successi: sono anche i dubbi."),
    ("t017", "Scelgo la pace quando la rabbia chiede spettacolo."),
    ("t018", "Scelgo la verità anche se toglie comfort."),
    ("t019", "Il tempo non ripara: accompagna chi ripara."),
    ("t020", "Il tempo non giudica: mostra ciò che resta."),
    ("t021", "Imparo a perdere senza perdermi."),
    ("t022", "Imparo a ricevere senza debiti nascosti."),
    ("t023", "Nella relazione scopro chi sono sotto pressione."),
    ("t024", "Nella relazione esercito ascolto prima di risposta."),
    ("t025", "L'identità non è un costume: è una pratica."),
    ("t026", "L'identità si rivela nei piccoli no quotidiani."),
    ("t027", "Cambio idea e resto integro."),
    ("t028", "Cambio pelle e porto memoria."),
    ("t029", "Lascio andare ciò che mi stringeva troppo."),
    ("t030", "Lascio spazio a chi arriva senza promettere eternità."),
    ("t031", "La consapevolezza arriva a passi corti."),
    ("t032", "La consapevolezza costa fatica e restituisce chiarezza."),
    ("t033", "Ho paura e continuo a camminare."),
    ("t034", "Ho paura e chiedo aiuto senza vergogna."),
    ("t035", "Il corpo ricorda ciò che la mente evita."),
    ("t036", "Il corpo chiede pause che la mente negozia."),
    ("t037", "Non posso controllare tutto: posso scegliere come stare."),
    ("t038", "Non posso salvare nessuno: posso restare vicino."),
    ("t039", "La tenerezza non è debolezza: è disciplina."),
    ("t040", "La tenerezza tiene insieme pezzi che sembravano persi."),
    ("t041", "Perdono me stesso per errori già pagati."),
    ("t042", "Perdono gli altri senza cancellare i confini."),
    ("t043", "Nel dubbio ascolto prima di decidere."),
    ("t044", "Nel dubbio scrivo per non confondere rumore e segnale."),
    ("t045", "La solitudine può essere riposo o isolamento."),
    ("t046", "La solitudine scelta nutre; quella subita consuma."),
    ("t047", "Credo nel cambiamento lento e onesto."),
    ("t048", "Credo nelle ripartenze dopo le cadute."),
    ("t049", "Oggi basta un gesto piccolo e vero."),
    ("t050", "Oggi basta non mentire a me stesso."),
    ("t051", "La memoria seleziona: io scelgo cosa coltivare."),
    ("t052", "La memoria ferisce e protegge nello stesso tempo."),
    ("t053", "Amo senza possedere."),
    ("t054", "Amo e lascio libertà di andarsene."),
    ("t055", "Il presente è stretto: ci sto comunque."),
    ("t056", "Il presente chiede presenza, non perfezione."),
    ("t057", "Smetto di correre dietro a prove di valore."),
    ("t058", "Smetto di misurarmi solo con lo sguardo altrui."),
    ("t059", "Trovo coraggio nelle cose ordinarie."),
    ("t060", "Trovo riposo senza meritarmelo prima."),
    ("t061", "Le parole possono ferire: le uso con peso."),
    ("t062", "Le parole possono curare: le offro senza fretta."),
    ("t063", "Guardo indietro per capire, non per restare."),
    ("t064", "Guardo avanti senza cancellare ciò che sono stato."),
    ("t065", "L'impermanenza toglie certezze e restituisce intensità."),
    ("t066", "L'impermanenza rende prezioso ciò che dura poco."),
    ("t067", "Mi riconcilio con le parti che ho nascosto."),
    ("t068", "Mi riconcilio con il bisogno di essere visto."),
    ("t069", "Chiedo rispetto e lo offro per primo."),
    ("t070", "Chiedo tempo e lo concedo agli altri."),
    ("t071", "Niente è definitivo: anche il dolore si trasforma."),
    ("t072", "Niente è sprecato se diventa insegnamento."),
    ("t073", "Cammino verso me stesso attraverso gli altri."),
    ("t074", "Cammino verso la quiete senza fuggire il mondo."),
    ("t075", "La scelta vera costa e libera."),
    ("t076", "La scelta vera non chiede applauso."),
    ("t077", "Ascolto il no che protegge la mia vita."),
    ("t078", "Ascolto il sì che apre senza illudere."),
    ("t079", "Porto gratitudine senza negare la fatica."),
    ("t080", "Porto responsabilità senza carico di colpa eterna."),
    ("t081", "Il dubbio onesto è più sicuro della certezza finta."),
    ("t082", "Il dubbio onesto mi tiene sveglio e umano."),
    ("t083", "Resto fedele ai valori anche quando conviene tradirli."),
    ("t084", "Resto fragile e continuo a costruire."),
    ("t085", "Nella notte imparo a non temere il buio interiore."),
    ("t086", "Nella notte raccolgo pensieri che di giorno sfuggono."),
    ("t087", "Lascio che le lacrime facciano il loro lavoro."),
    ("t088", "Lascio che il silenzio parli al posto mio."),
    ("t089", "Costruisco fiducia a mattoni piccoli."),
    ("t090", "Costruisco casa dove posso essere imperfetto."),
    ("t091", "Non nego il passato: ne tratto i residui."),
    ("t092", "Non nego il desiderio: lo indirizzo con cura."),
    ("t093", "Tra due verità difficili scelgo quella che respira."),
    ("t094", "Tra due paure scelgo il movimento minimo."),
    ("t095", "La pace interiore non è assenza di conflitto."),
    ("t096", "La pace interiore è modo di stare nel conflitto."),
    ("t097", "Divento adulto quando smetto di chiedere salvezza."),
    ("t098", "Divento adulto quando offro presenza stabile."),
    ("t099", "Ancora posso ricominciare senza buttare via tutto."),
    ("t100", "Ancora posso amare dopo aver perso."),
]


def tokenize(text: str) -> list[str]:
    # conserva accenti; spezza su spazi e punteggiatura leggera
    text = text.replace("'", "'")
    parts = re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ']+", text, flags=re.UNICODE)
    return [p.casefold() for p in parts]


def norm_text(text: str) -> str:
    t = " ".join(tokenize(text))
    return t


def semantic_key(forms: list[str]) -> str:
    # concetto grezzo: lemma bag senza articoli/preposizioni frequenti
    stop = {
        "il", "lo", "la", "i", "gli", "le", "un", "una", "di", "a", "da", "in",
        "con", "su", "per", "tra", "fra", "e", "o", "che", "non", "mi", "ti",
        "si", "ci", "vi", "ne", "è", "sono", "ho", "hai", "ha", "ai", "al",
        "del", "della", "dei", "delle", "nel", "nella", "alla", "alle", "anche",
        "quando", "se", "come", "più", "senza", "ancora", "ogni", "ciò", "che",
    }
    core = [w for w in forms if w not in stop]
    return " ".join(sorted(set(core)))


def main() -> int:
    OUT_TH.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    thoughts = []
    formulations = []
    for tid, text in THOUGHTS:
        forms = tokenize(text)
        thoughts.append({
            "thought_id": tid,
            "text": text,
            "forms": forms,
            "norm": norm_text(text),
            "semantic_key": semantic_key(forms),
            "status": "EDITORIAL_CANDIDATE",
            "author_approved": False,
            "origin": "handwritten_029",
        })
        formulations.append({
            "thought_id": tid,
            "surface": " ".join(forms),
            "forms": forms,
            "semantic_key": semantic_key(forms),
            "status": "EDITORIAL_CANDIDATE",
            "linked_meaning": True,
        })

    # dedup report
    by_norm = Counter(t["norm"] for t in thoughts)
    by_seq = Counter(f["surface"] for f in formulations)
    by_sem = Counter(t["semantic_key"] for t in thoughts)
    unique_thoughts = [t for t in thoughts if by_norm[t["norm"]] == 1]
    unique_forms = [f for f in formulations if by_seq[f["surface"]] == 1]
    unique_sem = {t["semantic_key"] for t in thoughts}

    # famiglie prefisso (prime 2/3 forme)
    families = {}
    for f in formulations:
        fr = f["forms"]
        if len(fr) < 3:
            continue
        for k in (2, 3):
            pref = tuple(fr[:k])
            families.setdefault(pref, set()).add(fr[k] if len(fr) > k else "<END>")

    # CSV consultabile
    csv_path = OUT_TH / "FORMULATIONS_EDITORIAL_029.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["thought_id", "surface", "semantic_key", "status", "author_approved"])
        w.writeheader()
        for f in formulations:
            w.writerow({
                "thought_id": f["thought_id"],
                "surface": f["surface"],
                "semantic_key": f["semantic_key"],
                "status": f["status"],
                "author_approved": "false",
            })

    (OUT_TH / "THOUGHTS_EDITORIAL_029.jsonl").write_text(
        "\n".join(json.dumps(t, ensure_ascii=False) for t in thoughts) + "\n", encoding="utf-8"
    )
    (OUT_TH / "FORMULATIONS_EDITORIAL_029.jsonl").write_text(
        "\n".join(json.dumps(f, ensure_ascii=False) for f in formulations) + "\n", encoding="utf-8"
    )

    forms_all = sorted({w for f in formulations for w in f["forms"]})
    report = {
        "thought_records": len(thoughts),
        "thought_texts_distinct": len(set(t["norm"] for t in thoughts)),
        "semantic_keys_distinct": len(unique_sem),
        "formulation_records": len(formulations),
        "formulation_sequences_distinct": len(set(f["surface"] for f in formulations)),
        "duplicate_norm": [k for k, v in by_norm.items() if v > 1],
        "duplicate_seq": [k for k, v in by_seq.items() if v > 1],
        "duplicate_semantic": [k for k, v in by_sem.items() if v > 1],
        "forms_operative_n": len(forms_all),
        "forms": forms_all,
        "prefix_families_sample": {
            " ".join(k): sorted(v) for k, v in list(families.items())[:30]
        },
        "families_with_ge2_continuations": sum(1 for v in families.values() if len(v) >= 2),
        "no_coltivare_template": all("coltivare " not in t["norm"] or "nel tema" not in t["norm"] for t in thoughts),
        "accents_preserved_in_source": any(
            any(ch in text for ch in "àèéìòù") for _, text in THOUGHTS
        ),
        "EDITORIALLY_APPROVED": False,
        "NOTE": "100 testi distinti != automaticamente 100 significati distinti; semantic_key e' euristica.",
    }
    (OUT / "THOUGHTS_EDITORIAL_SUMMARY_029.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "texts": report["thought_texts_distinct"],
        "semantics": report["semantic_keys_distinct"],
        "formulations": report["formulation_sequences_distinct"],
        "forms": report["forms_operative_n"],
        "families_branching": report["families_with_ge2_continuations"],
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
