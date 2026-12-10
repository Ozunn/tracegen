"""Sostituisce changes.diff nello ZIP Must review con lo unified diff reale."""
from __future__ import annotations

import hashlib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LAB = ROOT / "Esperimenti" / "r00_d02_grammatica"
MR = ROOT / "Must review"
DIFF = LAB / "results_b" / "changes_unified.diff"


def main() -> int:
    zips = list(MR.glob("MustReview_R00_*_D02B_*.zip"))
    if not zips:
        # ricrea pacchetto base
        from tools.package_must_review_b import main as pack

        pack()
        zips = list(MR.glob("MustReview_R00_*_D02B_*.zip"))
    zpath = zips[0]
    tmp = MR / "_tmp_repack.zip"
    if tmp.exists():
        tmp.unlink()
    with zipfile.ZipFile(zpath, "r") as zin, zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            if info.filename in {"changes.diff", "MANIFEST_SHA256.txt"}:
                continue
            zout.writestr(info, zin.read(info.filename))
        zout.writestr("changes.diff", DIFF.read_text(encoding="utf-8"))
    man = []
    with zipfile.ZipFile(tmp, "r") as z2:
        for info in z2.infolist():
            if info.is_dir():
                continue
            man.append(f"{hashlib.sha256(z2.read(info.filename)).hexdigest()}  {info.filename}")
    with zipfile.ZipFile(tmp, "a") as z3:
        z3.writestr("MANIFEST_SHA256.txt", "\n".join(sorted(man)) + "\n")
    zpath.unlink()
    tmp.rename(zpath)
    h = hashlib.sha256(zpath.read_bytes()).hexdigest()
    readme = (
        f"# Must review\n\n"
        f"- `{zpath.name}`\n"
        f"- SHA256: `{h}`\n"
        f"- Size: {zpath.stat().st_size} bytes\n"
        f"- Scope: R00-D02-B generalizzazione grammaticale / G1 rigoroso\n"
        f"- Solo ZIP corrente + README\n"
        f"- D02-B NON auto-approvata. STOP supervisione GPT.\n"
        f"- changes.diff: unified snapshot ({DIFF.stat().st_size} bytes)\n"
    )
    (MR / "README.md").write_text(readme, encoding="utf-8")
    with zipfile.ZipFile(zpath, "r") as z:
        head = z.read("changes.diff")[:160].decode("utf-8", "replace")
    print(readme)
    print("HEAD:", head)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
