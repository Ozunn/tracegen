"""Must review D02-C autosufficiente + diff da baseline git reale."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LAB = ROOT / "Esperimenti" / "r00_d02_grammatica"
MR = ROOT / "Must review"
STAMP = datetime.now().strftime("%Y%m%d_%H%M")
NAME = f"MustReview_R00_{STAMP}_D02C_cnl"


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1024 * 1024), b""):
            h.update(c)
    return h.hexdigest()


def main() -> int:
    MR.mkdir(exist_ok=True)
    for old in MR.glob("MustReview_R00_*.zip"):
        old.unlink()

    diff = subprocess.run(
        ["git", "diff", "baseline-pre-d02c", "--", "Esperimenti/r00_d02_grammatica", "Evergreen", "Piani/04_Produzione"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
    )
    untracked = subprocess.run(
        ["git", "ls-files", "--others", "--exclude-standard", "--", "Esperimenti/r00_d02_grammatica"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    diff_text = (diff.stdout or "")
    empty = ROOT / "Esperimenti" / "r00_d02_grammatica" / "results_c" / "_empty_for_diff.txt"
    empty.write_text("", encoding="utf-8")
    for rel in (untracked.stdout or "").splitlines():
        rel = rel.strip().replace("\\", "/")
        if not rel or "vendor/nltk_pkg" in rel or "__pycache__" in rel:
            continue
        if rel.endswith("_empty_for_diff.txt"):
            continue
        src = ROOT / rel.replace("/", "\\") if "\\" not in rel else ROOT / rel
        if not src.exists():
            src = ROOT / rel
        if not src.exists() or src.stat().st_size > 2_000_000:
            continue
        d = subprocess.run(
            ["git", "diff", "--no-index", "--", str(empty), str(src)],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
        )
        if d.stdout:
            patched = d.stdout.replace(str(empty).replace("\\", "/"), "/dev/null")
            patched = patched.replace(str(empty), "/dev/null")
            diff_text += "\n" + patched
    try:
        empty.unlink(missing_ok=True)
    except OSError:
        pass
    if not diff_text.strip():
        diff_text = "# empty diff unexpected\n"

    zpath = MR / f"{NAME}.zip"
    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("changes.diff", diff_text)
        zf.writestr(
            "BASELINE.txt",
            "tag=baseline-pre-d02c\ncommit=f3fc862b1d60d5586173381fbe7041e7c53e0ede\n",
        )
        for src, arc in [
            (ROOT / "Evergreen" / "CURRENT_STATUS.md", "Evergreen/CURRENT_STATUS.md"),
            (ROOT / "Evergreen" / "R00_ADDENDUM_RICERCA.md", "Evergreen/R00_ADDENDUM_RICERCA.md"),
            (ROOT / "Evergreen" / "EDITORIAL_POLICY.md", "Evergreen/EDITORIAL_POLICY.md"),
            (ROOT / "Evergreen" / "CONTRATTO_PRODOTTO.md", "Evergreen/CONTRATTO_PRODOTTO.md"),
            (ROOT / "Piani" / "04_Produzione" / "12_Checklist.md", "Piani/12_Checklist.md"),
            (ROOT / "Piani" / "04_Produzione" / "13_Protocollo_Cursor.md", "Piani/13_Protocollo_Cursor.md"),
        ]:
            if src.exists():
                zf.write(src, arc)
        for p in LAB.rglob("*"):
            if not p.is_file():
                continue
            rel = p.relative_to(LAB).as_posix()
            if rel.startswith("vendor/nltk_pkg") or "__pycache__" in p.parts:
                continue
            if p.suffix in {".pyc"} or p.stat().st_size > 8_000_000:
                continue
            zf.write(p, f"r00_d02_grammatica/{rel}")
        zf.writestr(
            "EXTERNAL_RESOURCES.txt",
            "NLTK: pip install --target r00_d02_grammatica/vendor/nltk_pkg nltk==3.9.1\n"
            "Morph-it full: Esperimenti/r00_lingua/.cache/current_version/morph-it_048.txt\n"
            "GF: Esperimenti/r00_lingua/gf/core/gf.exe + RGL alltenses\n",
        )
        zf.writestr("README_MUST_REVIEW.md", f"{NAME}\nD02-C CNL. NON auto-approvato. STOP.\n")

    man = []
    with zipfile.ZipFile(zpath, "r") as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            man.append(f"{hashlib.sha256(zf.read(info.filename)).hexdigest()}  {info.filename}")
    with zipfile.ZipFile(zpath, "a") as zf:
        zf.writestr("MANIFEST_SHA256.txt", "\n".join(sorted(man)) + "\n")

    # smoke: extract REVIEW_FIXTURE
    tmp = Path(tempfile.mkdtemp(prefix="tracegen_d02c_", dir=str(ROOT / "Esperimenti")))
    try:
        with zipfile.ZipFile(zpath, "r") as zf:
            zf.extractall(tmp)
        lab = tmp / "r00_d02_grammatica"
        # copy nltk from repo vendor if present
        src_nltk = LAB / "vendor" / "nltk_pkg"
        if src_nltk.exists():
            shutil.copytree(src_nltk, lab / "vendor" / "nltk_pkg", dirs_exist_ok=True)
        env = {
            **dict(**{k: v for k, v in __import__("os").environ.items()}),
            "TRACEGEN_PROFILE": "REVIEW_FIXTURE",
            "TRACEGEN_MORPHIT_PATH": str(lab / "fixtures" / "morph_it_mini.txt"),
        }
        p = subprocess.run(
            ["python", "verifier/run_regressions_c.py"],
            cwd=str(lab),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            timeout=120,
        )
        smoke = {"rc": p.returncode, "stdout_tail": (p.stdout or "")[-800:], "stderr_tail": (p.stderr or "")[-400:]}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    digest = sha(zpath)
    readme = (
        f"# Must review\n\n"
        f"- `{zpath.name}`\n"
        f"- SHA256: `{digest}`\n"
        f"- Size: {zpath.stat().st_size} bytes\n"
        f"- Scope: R00-D02-C Controlled Natural Language\n"
        f"- Baseline: baseline-pre-d02c / f3fc862b1d60d5586173381fbe7041e7c53e0ede\n"
        f"- REVIEW_FIXTURE smoke rc={smoke.get('rc')}\n"
        f"- Solo ZIP corrente + README\n"
        f"- D02-C NON auto-approvata. STOP supervisione GPT.\n"
    )
    (MR / "README.md").write_text(readme, encoding="utf-8")
    (LAB / "results_c" / "MUST_REVIEW_META.json").write_text(
        json.dumps({"zip": zpath.name, "sha256": digest, "bytes": zpath.stat().st_size, "smoke": smoke, "diff_bytes": len(diff_text.encode())}, indent=2)
        + "\n",
        encoding="utf-8",
    )
    print(readme)
    print("diff_bytes", len(diff_text.encode()), "smoke", smoke.get("rc"))
    return 0 if smoke.get("rc") == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
