"""Must review ZIP differenziale D01-F."""
from __future__ import annotations

import hashlib
import json
import zipfile
from datetime import datetime
from difflib import unified_diff
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LAB = Path(__file__).resolve().parent
MUST = ROOT / "Must review"
STAMP = datetime.now().strftime("%Y%m%d_%H%M")
ZIP_NAME = f"MustReview_R00_{STAMP}_D01F_italian_only.zip"


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def collect() -> list[tuple[Path, str]]:
    items: list[tuple[Path, str]] = []

    def add(path: Path, arc: str) -> None:
        if path.is_file() and path.stat().st_size < 15_000_000:
            items.append((path, arc.replace("\\", "/")))

    for rel in [
        "Evergreen/CURRENT_STATUS.md",
        "Evergreen/EDITORIAL_POLICY.md",
        "Evergreen/R00_ADDENDUM_RICERCA.md",
        "Evergreen/CONTRATTO_PRODOTTO.md",
        "Piani/04_Produzione/12_Checklist.md",
    ]:
        add(ROOT / rel, rel)

    skip_parts = (
        "venv/",
        "__pycache__/",
        ".cache/candidates/",
        "timeline.json",
    )
    skip_suffix = {".argosmodel", ".bin", ".pt", ".gguf", ".whl", ".pyc", ".epub", ".pdf"}
    for p in LAB.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(LAB).as_posix()
        if any(s in rel for s in skip_parts):
            continue
        if p.suffix.lower() in skip_suffix:
            continue
        # evita audit enormi se ricompaiono
        if rel.endswith("INGESTION_AUDIT.jsonl"):
            continue
        add(p, f"Esperimenti/r00_d01_biblioteca/{rel}")
    return items


BASELINE = {
    "Evergreen/CURRENT_STATUS.md": LAB / "baseline_pre_d01b" / "CURRENT_STATUS.md",
    "Evergreen/R00_ADDENDUM_RICERCA.md": LAB / "baseline_pre_d01b" / "R00_ADDENDUM_RICERCA.md",
    "Piani/04_Produzione/12_Checklist.md": LAB / "baseline_pre_d01b" / "12_Checklist.md",
}


def build_unified_diff(files: list[tuple[Path, str]], out_path: Path) -> None:
    chunks = ["# DIFF UNIFICATO R00-D01-F\n"]
    for path, arc in files:
        if path.suffix.lower() not in {".py", ".md", ".json", ".jsonl", ".txt", ".csv", ".html"}:
            continue
        if path.stat().st_size > 400_000:
            chunks.append(
                f"diff --git a/{arc} b/{arc}\n@@ snapshot @@\n+sha256={sha256_file(path)} bytes={path.stat().st_size}\n"
            )
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except Exception:
            continue
        new_lines = text.splitlines(keepends=True) or ["\n"]
        base = BASELINE.get(arc.replace("\\", "/"))
        if base and base.exists():
            old_lines = base.read_text(encoding="utf-8").splitlines(keepends=True) or ["\n"]
            diff = unified_diff(old_lines, new_lines, fromfile=f"a/{arc}", tofile=f"b/{arc}", lineterm="\n")
        else:
            diff = unified_diff([], new_lines, fromfile="/dev/null", tofile=f"b/{arc}", lineterm="\n")
        block = "".join(diff)
        if block:
            chunks.append(block if block.endswith("\n") else block + "\n")
    out_path.write_text("".join(chunks), encoding="utf-8")


def main() -> None:
    MUST.mkdir(exist_ok=True)
    for old in MUST.glob("MustReview_R00_*.zip"):
        old.unlink()
    files = collect()
    diff_path = LAB / "results" / "changes.diff"
    build_unified_diff(files, diff_path)
    files = [(p, a) for p, a in files if not a.endswith("changes.diff")]
    files.append((diff_path, "Esperimenti/r00_d01_biblioteca/results/changes.diff"))
    files.append((diff_path, "changes.diff"))

    zip_path = MUST / ZIP_NAME
    manifest = []
    seen = set()
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path, arc in files:
            if arc in seen:
                continue
            seen.add(arc)
            zf.write(path, arcname=arc)
            manifest.append({"path": arc, "sha256": sha256_file(path), "bytes": path.stat().st_size})
        zf.writestr(
            "README_MUST_REVIEW.md",
            "# Must review R00-D01-F\n\n"
            "Italian-only definitivo + bonifica + fonti IT autentiche.\n"
            "Apri REVIEW_ITALIAN_LIBRARY.html, SOURCE_REGISTRY.json, BONIFICA_D01F.json.\n"
            "morph_it.py in Tracegen_core/vendor/. Morph-it dict: vedi MORPHIT_INSTALL.md.\n"
            "R00 PARTIAL. D02 NON avviato. D01-F NON auto-approvato.\n",
        )
        zf.writestr("MANIFEST_SHA256.json", json.dumps(manifest, indent=2) + "\n")
    digest = sha256_file(zip_path)
    (MUST / "README.md").write_text(
        "# Must review\n\n"
        f"- `{ZIP_NAME}`\n"
        f"- SHA256: `{digest}`\n"
        f"- Size: {zip_path.stat().st_size} bytes\n"
        "- Scope: R00-D01-F Italian-only consolidamento\n"
        "- Solo ZIP corrente + README\n",
        encoding="utf-8",
    )
    print(json.dumps({"zip": str(zip_path), "sha256": digest, "n": len(seen)}, indent=2))


if __name__ == "__main__":
    main()
