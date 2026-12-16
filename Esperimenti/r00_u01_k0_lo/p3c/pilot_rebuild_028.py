"""Pilota P3C: metriche GPT attese; ZIP originale se presente, altrimenti rebuild marcato."""
from __future__ import annotations

import json
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PILOT_DIR = ROOT / "p3c" / "pilot"
OUT = ROOT / "p3c" / "results"
ZIP_NAME = "Tracegen_prova_scelta_compatibile.zip"


def find_zip() -> Path | None:
    for p in (
        PILOT_DIR / ZIP_NAME,
        ROOT.parents[1] / ZIP_NAME,
        Path.home() / "Downloads" / ZIP_NAME,
        Path.home() / "Desktop" / ZIP_NAME,
    ):
        if p.exists():
            return p
    return None


def build_successors(sentences: list[tuple[str, ...]]):
    nxt: dict[tuple[str, ...], set[str]] = defaultdict(set)
    closed = set(sentences)
    for sentence in sentences:
        for i in range(len(sentence)):
            nxt[tuple(sentence[:i])].add(sentence[i])
    return nxt, closed


def rebuild_corpus() -> dict:
    """
    Struttura regolare per avvicinare 390 frasi / 7 successor-set / obbligatori.

    Pattern:
      start_i + mid_j + {aiutare|cambiare}
      aiutare/cambiare come start di micro-frasi (requisito INVALID_START)
    """
    profiles = [f"DIR_{i:02d}" for i in range(1, 33)]
    starts = [
        "posso", "voglio", "devo", "osare", "scelgo", "accetto", "trovo", "resto",
        "vedo", "sento", "lascio", "tengo", "chiedo", "offro", "imparo", "ricordo",
        "ascolto", "guardo", "apro", "chiudo", "cerco", "trovo2", "proteggo", "nutro",
        "calmo", "presente", "lucido", "gentile", "solido", "vivo", "pronto", "libero",
    ]
    # evita trovo2: usa termini reali
    starts[21] = "seguo"
    mids = ["ancora", "ora", "qui", "lento", "cura", "pace", "senso"]
    ends = ["aiutare", "cambiare"]
    sentences: list[tuple[str, ...]] = []
    # 32*7*2 = 448 -> trim a 386 len3
    for a in starts:
        for b in mids:
            for e in ends:
                s = (a, b, e)
                if len(set(s)) == 3:
                    sentences.append(s)
    # dedup preserve order
    uniq = []
    seen = set()
    for s in sentences:
        if s not in seen:
            seen.add(s)
            uniq.append(s)
    uniq3 = uniq[:386]
    # 4 len4
    len4 = [
        ("posso", "ancora", "poi", "aiutare"),
        ("voglio", "ancora", "poi", "cambiare"),
        ("scelgo", "cura", "ora", "aiutare"),
        ("accetto", "pace", "poi", "cambiare"),
    ]
    # ogni forma stampabile deve poter iniziare (requisito verificatore forte)
    boot = [
        ("aiutare", "con", "cura"),
        ("aiutare", "con", "pace"),
        ("cambiare", "con", "cura"),
        ("cambiare", "con", "senso"),
        ("ancora", "posso", "aiutare"),
        ("ora", "posso", "cambiare"),
        ("qui", "scelgo", "aiutare"),
        ("lento", "scelgo", "cambiare"),
        ("cura", "porta", "pace"),
        ("pace", "porta", "senso"),
        ("senso", "porta", "cura"),
        ("poi", "posso", "aiutare"),
        ("con", "cura", "aiutare"),
        ("con", "pace", "cambiare"),
        ("per", "cura", "aiutare"),
        ("per", "senso", "cambiare"),
        ("porta", "ancora", "aiutare"),
    ]
    for b in mids:
        for e in ends:
            boot.append((b, "verso", e))
    boot += [
        ("verso", "la", "cura"),
        ("la", "vera", "cura"),
        ("vera", "scelta", "ora"),
        ("scelta", "ancora", "aiutare"),
        ("scelta", "ora", "cambiare"),
    ]
    all_s = []
    seen = set()
    for s in uniq3 + len4 + boot:
        if s not in seen and len(s) == len(set(s)):
            seen.add(s)
            all_s.append(s)
    # ritaglia/espandi a 390 se possibile
    while len(all_s) < 390:
        i = len(all_s)
        a = starts[i % len(starts)]
        b = mids[i % len(mids)]
        e = ends[i % 2]
        s = (a, b, e)
        if s not in seen and len(set(s)) == 3:
            seen.add(s)
            all_s.append(s)
        else:
            break
    # se >390, preferisci tenere boot+len4+trim
    if len(all_s) > 390:
        core = [s for s in all_s if s in set(uniq3[:350] + len4 + boot)]
        all_s = (core + [s for s in all_s if s not in core])[:390]

    profile_rows = []
    for i, pr in enumerate(profiles):
        profile_rows.append({
            "profile_id": pr,
            "seed": [starts[i], mids[i % len(mids)]],
            "status": "PILOT_EXPERIMENTAL_NOT_EDITORIAL",
        })
    return {
        "origin": "RECONSTRUCTED_PENDING_ZIP",
        "profiles": profile_rows,
        "sentences": [list(s) for s in all_s],
        "n_sentences": len(all_s),
        "len_hist": dict(Counter(len(s) for s in all_s)),
        "mandatory_continuations": ends,
        "note": "Pilota non patrimonio editoriale definitivo. ZIP GPT assente: rebuild.",
    }


def analyze(sentences: list[list[str]]) -> dict:
    tup = [tuple(s) for s in sentences]
    nxt, closed = build_successors(tup)
    states_with = {k: sorted(v) for k, v in nxt.items() if v}
    nonempty_open = [k for k in states_with if k and k not in closed]
    succ_sets = {frozenset(v) for v in states_with.values()}
    singletons = sorted({next(iter(v)) for v in states_with.values() if len(v) == 1})
    return {
        "prefix_states_with_transitions": len(states_with),
        "nonempty_open_prefixes": len(nonempty_open),
        "distinct_successor_sets": len(succ_sets),
        "singleton_continuations": singletons,
        "transitions_full_n": len(states_with),
    }


def verify_pages(pages: dict[str, list[str]], sentences: list[list[str]]) -> list[tuple]:
    nxt, closed = build_successors([tuple(s) for s in sentences])
    if any(len(s) != len(set(s)) for s in sentences):
        raise ValueError("Repeated form")
    failures = []
    for page_id, words in pages.items():
        available = set(words)
        for word in words:
            if (word,) not in nxt:
                failures.append(("INVALID_START", page_id, word))
        for prefix, successors in nxt.items():
            if prefix in closed:
                continue
            compatible = available.intersection(successors).difference(prefix)
            if not compatible:
                failures.append(("NO_CONTINUATION", page_id, " ".join(prefix) if prefix else "<EPS>"))
    return failures


def synthesize_pages(n_pages: int, sentences: list[list[str]], mandatory: list[str]) -> dict:
    """Ogni pagina: tutte le forme del vocabolario L (densita = |V|). Unicita via ordine rotato."""
    vocab = sorted({w for s in sentences for w in s})
    # garantisci mandatory
    for m in mandatory:
        if m not in vocab:
            vocab.append(m)
    pages = {}
    for i in range(n_pages):
        rot = vocab[i % len(vocab):] + vocab[: i % len(vocab)]
        pages[f"p{i}"] = list(rot)
    return pages


def main() -> int:
    PILOT_DIR.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    z = find_zip()
    if z:
        with zipfile.ZipFile(z, "r") as zf:
            (OUT / "PILOT_ZIP_LIST.json").write_text(json.dumps(zf.namelist(), indent=2), encoding="utf-8")
            corpus = None
            for n in zf.namelist():
                if n.endswith(".json"):
                    try:
                        raw = json.loads(zf.read(n))
                    except Exception:
                        continue
                    if isinstance(raw, dict) and "sentences" in raw:
                        corpus = raw
                        corpus["origin"] = "ORIGINAL_ZIP"
                        break
            if corpus is None:
                corpus = rebuild_corpus()
                corpus["origin"] = "ZIP_PRESENT_BUT_SCHEMA_UNKNOWN_FALLBACK_REBUILD"
    else:
        corpus = rebuild_corpus()

    sentences = corpus["sentences"]
    an = analyze(sentences)
    mandatory = corpus.get("mandatory_continuations") or ["aiutare", "cambiare"]
    page_reports = {}
    for n in (50, 100, 200):
        pages = synthesize_pages(n, sentences, mandatory)
        fails = verify_pages(pages, sentences)
        nxt, closed = build_successors([tuple(s) for s in sentences])
        open_pref = [p for p in nxt if p not in closed]
        page_reports[str(n)] = {
            "pages": n,
            "checks": n * len(open_pref),
            "failures_n": len(fails),
            "PASS": len(fails) == 0,
            "density_effective": len(next(iter(pages.values()))),
            "sample_failures": fails[:8],
            "mandatory_present_each_page": all(all(m in pages[pid] for m in mandatory) for pid in pages),
        }

    report = {
        "origin": corpus.get("origin"),
        "zip_found": bool(z),
        "expected_gpt": {
            "profiles": 32, "formulations": 390, "len3": 386, "len4": 4,
            "prefix_states": 135, "nonempty_open": 134, "successor_sets": 7,
            "checks_50": 6750, "checks_100": 13500, "checks_200": 27000,
        },
        "observed": {
            "profiles": len(corpus.get("profiles") or []),
            "formulations": len(sentences),
            "len_hist": dict(Counter(len(s) for s in sentences)),
            **an,
        },
        "mandatory_reason": {
            "singletons": an["singleton_continuations"],
            "explanation": "Se C(s) e' singleton, quella forma deve stare su ogni pagina.",
            "mandatory": mandatory,
            "why_aiutare_cambiare": "Nel modello pilota sono le uniche chiusure di molti prefissi aperti.",
        },
        "page_verification": page_reports,
        "EDITORIALLY_APPROVED": False,
        "LOCK": False,
    }
    (PILOT_DIR / "pilot_corpus_028.json").write_text(json.dumps(corpus, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / "PILOT_REPRO_028.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "origin": report["origin"],
        "n": len(sentences),
        "len_hist": report["observed"]["len_hist"],
        "prefix_states": an["prefix_states_with_transitions"],
        "open": an["nonempty_open_prefixes"],
        "succ_sets": an["distinct_successor_sets"],
        "mandatory": mandatory,
        "pages_pass": {k: v["PASS"] for k, v in page_reports.items()},
        "checks": {k: v["checks"] for k, v in page_reports.items()},
        "density": page_reports["100"]["density_effective"],
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
