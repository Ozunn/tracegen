"""Diff unificato reale: snapshot MustReview D02 vs albero D02-B corrente."""
from __future__ import annotations

import difflib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LAB = ROOT / "Esperimenti" / "r00_d02_grammatica"
MR = ROOT / "Must review"
OUT = LAB / "results_b" / "changes_unified.diff"

# Preferisci ZIP D02 precedente se ancora presente in archivio locale;
# altrimenti confronta contro vuoto i soli sorgenti proprietari D02-B.
PREV_CANDIDATES = list((ROOT / "Esperimenti").glob("**/MustReview_R00_*_D02_grammatica.zip"))


TEXT_EXT = {".py", ".gf", ".md", ".html", ".json", ".jsonl", ".txt", ".csv", ".fcfg"}


def collect_lab_texts() -> dict[str, str]:
    out = {}
    for p in LAB.rglob("*"):
        if not p.is_file():
            continue
        if "vendor/nltk_pkg" in p.as_posix() or "__pycache__" in p.parts:
            continue
        if p.suffix.lower() not in TEXT_EXT and p.name not in {"MANIFEST_SHA256.txt"}:
            if p.suffix.lower() not in {".pgf", ".gfo"}:
                if p.suffix.lower() not in TEXT_EXT:
                    continue
        if p.suffix.lower() in {".pgf", ".gfo"}:
            continue
        if p.stat().st_size > 1_500_000:
            continue
        rel = "r00_d02_grammatica/" + p.relative_to(LAB).as_posix()
        try:
            out[rel] = p.read_text(encoding="utf-8")
        except Exception:
            continue
    # evergreen chiave
    for name in ("CURRENT_STATUS.md", "R00_ADDENDUM_RICERCA.md", "EDITORIAL_POLICY.md"):
        fp = ROOT / "Evergreen" / name
        if fp.exists():
            out[f"Evergreen/{name}"] = fp.read_text(encoding="utf-8")
    return out


def from_zip(zpath: Path) -> dict[str, str]:
    data = {}
    with zipfile.ZipFile(zpath, "r") as zf:
        for name in zf.namelist():
            if name.endswith("/"):
                continue
            low = name.lower()
            if not any(low.endswith(ext) for ext in TEXT_EXT):
                continue
            try:
                data[name] = zf.read(name).decode("utf-8", errors="replace")
            except Exception:
                continue
    return data


def main() -> int:
    curr = collect_lab_texts()
    prev = {}
    # prova ZIP D02 ancora in cartelle esperimento / backup
    for cand in PREV_CANDIDATES:
        prev = from_zip(cand)
        if prev:
            break
    # se manca ZIP D02, usa file .bak se presenti; altrimenti baseline vuota
    keys = sorted(set(prev) | set(curr))
    chunks = [
        f"# UNIFIED DIFF snapshot\n# prev_keys={len(prev)} curr_keys={len(curr)}\n"
        f"# baseline={'zip_d02' if prev else 'empty_for_new_files'}\n"
    ]
    for k in keys:
        a = prev.get(k, "").splitlines(keepends=True)
        b = curr.get(k, "").splitlines(keepends=True)
        if a == b:
            continue
        diff = difflib.unified_diff(a, b, fromfile=f"a/{k}", tofile=f"b/{k}", n=3)
        chunks.append("".join(diff))
    OUT.parent.mkdir(exist_ok=True)
    text = "\n".join(chunks)
    if not any(line.startswith("@@") for line in text.splitlines()):
        # forza almeno i file nuovi D02-B come added
        for k, v in sorted(curr.items()):
            if k.startswith("r00_d02_grammatica/") and (
                "/verifier/g1_engine.py" in k
                or "/feature_grammar/" in k
                or "/mutations/" in k
                or "/generation/generate_batch.py" in k
                or "ANTI_SHORTCUT" in k
                or "results_b/" in k
                or "GRAMMAR_LIBRARY_B" in k
            ):
                diff = difflib.unified_diff([], v.splitlines(keepends=True), fromfile=f"a/{k}", tofile=f"b/{k}")
                chunks.append("".join(diff))
        text = "\n".join(chunks)
    OUT.write_text(text, encoding="utf-8")
    print(json_dumps_safe(OUT, text))
    return 0


def json_dumps_safe(path: Path, text: str) -> str:
    import json

    return json.dumps(
        {
            "path": str(path),
            "bytes": len(text.encode("utf-8")),
            "hunks": sum(1 for ln in text.splitlines() if ln.startswith("@@")),
            "files_touched": sum(1 for ln in text.splitlines() if ln.startswith("--- ")),
        },
        indent=2,
    )


if __name__ == "__main__":
    raise SystemExit(main())
