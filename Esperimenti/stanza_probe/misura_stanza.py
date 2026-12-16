"""Parse isolato con Stanza. Non importa studio e non entra nel runtime."""
from __future__ import annotations

import ctypes
import json
import os
from pathlib import Path

os.environ["OMP_NUM_THREADS"] = "2"
os.environ["MKL_NUM_THREADS"] = "2"

HERE = Path(__file__).resolve().parent
CACHE = HERE / ".venv" / "stanza_resources"
SUBJ = {"nsubj", "nsubj:pass", "csubj"}
COMP = ("obj", "iobj", "xcomp", "ccomp")
PRED = {"aux", "aux:pass", "cop", "neg", "advmod", "expl"}
MODAL = {"potere", "dovere", "volere"}


def ram_pct() -> int:
    class Mem(ctypes.Structure):
        _fields_ = [
            ("dwLength", ctypes.c_ulong),
            ("dwMemoryLoad", ctypes.c_ulong),
            ("ullTotalPhys", ctypes.c_ulonglong),
            ("ullAvailPhys", ctypes.c_ulonglong),
            ("ullTotalPageFile", ctypes.c_ulonglong),
            ("ullAvailPageFile", ctypes.c_ulonglong),
            ("ullTotalVirtual", ctypes.c_ulonglong),
            ("ullAvailVirtual", ctypes.c_ulonglong),
            ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
        ]

    stat = Mem()
    stat.dwLength = ctypes.sizeof(Mem)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))
    return int(stat.dwMemoryLoad)


def _base(label: str) -> str:
    return str(label or "").split(":", 1)[0]


def _hold(words: list, head: int) -> dict[int, list]:
    kids: dict[int, list] = {}
    for word in words:
        kids.setdefault(int(word.head), []).append(word)
    return kids


def _tree(seed: int, kids: dict[int, list]) -> set[int]:
    seen = {seed}
    pile = [seed]
    while pile:
        cur = pile.pop()
        for child in kids.get(cur, []):
            ident = int(child.id)
            if ident not in seen:
                seen.add(ident)
                pile.append(ident)
    return seen


def _abstain(signal: str, sentences: int) -> dict:
    return {
        "status": "astensione",
        "signal": signal,
        "parts": [],
        "labels": [],
        "tokens": [],
        "sentences": sentences,
    }


def _slice(text: str, groups: list[tuple[str, set, list]]) -> dict | None:
    spans = []
    for label, _ids, words in groups:
        starts = [word.start_char for word in words]
        ends = [word.end_char for word in words]
        if any(value is None for value in starts + ends):
            return None
        spans.append((min(starts), max(ends), label))
    spans.sort()
    for left, right in zip(spans, spans[1:]):
        if left[1] > right[0]:
            return None
    cuts = [0, spans[1][0], spans[2][0], len(text)]
    raw = [text[cuts[i]:cuts[i + 1]] for i in range(3)]
    parts = [piece.strip() for piece in raw]
    if not all(parts):
        return None
    return {
        "parts": parts,
        "labels": [span[2] for span in spans],
        "cuts": cuts,
    }


def _cut(text: str, doc) -> dict:
    if len(doc.sentences) != 1:
        return _abstain("due_frasi", len(doc.sentences))
    sent = doc.sentences[0]
    words = [word for word in sent.words if isinstance(word.id, int)]
    if len(words) != len(sent.words):
        return _abstain("id_non_intero", 1)
    tokens = [{
        "form": word.text,
        "upos": word.upos,
        "lemma": word.lemma,
        "deprel": word.deprel,
    } for word in words]
    roots = [word for word in words if int(word.head) == 0]
    if len(roots) != 1:
        return _abstain("radice_non_verbale", 1) | {"tokens": tokens}
    root = roots[0]
    if root.upos not in {"VERB", "AUX"}:
        packed = _abstain("radice_non_verbale", 1)
        packed["tokens"] = tokens
        return packed
    kids = _hold(words, int(root.id))
    children = kids.get(int(root.id), [])
    subjects = [word for word in children if _base(word.deprel) in SUBJ]
    if not subjects:
        packed = _abstain("manca_soggetto", 1)
        packed["tokens"] = tokens
        return packed
    if len(subjects) > 1:
        packed = _abstain("soggetto_multiplo", 1)
        packed["tokens"] = tokens
        return packed
    if (root.lemma or "").casefold() in MODAL and not any(_base(word.deprel) == "xcomp" for word in children):
        packed = _abstain("modale_senza_infinito", 1)
        packed["tokens"] = tokens
        return packed
    comp = None
    for name in COMP:
        for word in children:
            if _base(word.deprel) == name and int(word.id) not in _tree(int(subjects[0].id), kids):
                comp = word
                break
        if comp is not None:
            break
    if comp is None:
        packed = _abstain("oggetto_assente", 1)
        packed["tokens"] = tokens
        return packed
    subject_ids = _tree(int(subjects[0].id), kids)
    comp_ids = _tree(int(comp.id), kids)
    if int(root.id) in subject_ids or int(root.id) in comp_ids:
        packed = _abstain("radice_nel_nominale", 1)
        packed["tokens"] = tokens
        return packed
    pred_ids = {int(root.id)}
    for word in children:
        ident = int(word.id)
        if _base(word.deprel) in PRED and ident not in subject_ids and ident not in comp_ids:
            pred_ids.add(ident)
    if subject_ids & comp_ids or subject_ids & pred_ids or comp_ids & pred_ids:
        packed = _abstain("copertura", 1)
        packed["tokens"] = tokens
        return packed
    by_id = {int(word.id): word for word in words}
    groups = [
        ("nominal", subject_ids, [by_id[ident] for ident in subject_ids]),
        ("predicate", pred_ids, [by_id[ident] for ident in pred_ids]),
        ("nominal", comp_ids, [by_id[ident] for ident in comp_ids]),
    ]
    sliced = _slice(text, groups)
    if sliced is None:
        packed = _abstain("copertura", 1)
        packed["tokens"] = tokens
        return packed
    pred_at = sliced["labels"].index("predicate")
    start = sliced["cuts"][pred_at]
    end = sliced["cuts"][pred_at + 1]
    if root.start_char is None or not (start <= root.start_char < end):
        packed = _abstain("radice_nel_nominale", 1)
        packed["tokens"] = tokens
        return packed
    return {
        "status": "chiuso",
        "signal": "",
        "parts": sliced["parts"],
        "labels": sliced["labels"],
        "tokens": tokens,
        "sentences": 1,
    }


def main() -> None:
    load = ram_pct()
    if load >= 85:
        print(f"BLOCKED risorse ram={load}")
        raise SystemExit(2)
    import torch
    import stanza

    torch.set_num_threads(2)
    CACHE.mkdir(parents=True, exist_ok=True)
    # PyPI arriva a 1.15.1; la card HF cita i pesi 1.16.0, non questo pacchetto.
    stanza.download(
        "it",
        model_dir=str(CACHE),
        processors="tokenize,mwt,pos,lemma,depparse",
        logging_level="INFO",
    )
    load = ram_pct()
    if load >= 85:
        print(f"BLOCKED risorse ram={load}")
        raise SystemExit(2)
    nlp = stanza.Pipeline(
        "it",
        processors="tokenize,mwt,pos,lemma,depparse",
        dir=str(CACHE),
        use_gpu=False,
        logging_level="ERROR",
    )
    prima = json.loads((HERE / "prima.json").read_text(encoding="utf-8"))
    items = [("seed", row) for row in prima["seeds"]]
    items += [("counter", row) for row in prima["counter"]]
    items += [("weak", row) for row in prima["weak"]]
    done = []
    for kind, row in items:
        text = str(row["text"])
        cut = _cut(text, nlp(text))
        cut["id"] = row["id"]
        cut["kind"] = kind
        done.append(cut)
        load = ram_pct()
        if load >= 85:
            print(f"BLOCKED risorse ram={load}")
            raise SystemExit(2)
    out = {
        "ram_pct_end": ram_pct(),
        "model_dir": str(CACHE),
        "processors": "tokenize,mwt,pos,lemma,depparse",
        "items": done,
    }
    (HERE / "tagli.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    closed = sum(item["status"] == "chiuso" for item in done)
    print(f"tagli={len(done)} chiusi={closed} ram={out['ram_pct_end']}")


if __name__ == "__main__":
    main()
