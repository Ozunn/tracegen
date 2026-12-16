"""Stampa con il renderer del supervisore. Non approva il testo."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

_TRACE = Path(__file__).resolve().parents[2]
_OUTSIDE = _TRACE.parent / "Storico_fuori_repo"
PACKAGE = _OUTSIDE / "mandato_definitivo_24_porte"
FONTS = _OUTSIDE / "font_ofl"
RENDER = PACKAGE / "tools" / "render_book.py"
GARAMOND = FONTS / "garamond"
NOTO = FONTS / "noto"

PINS = {
    "EBGaramond12-Regular.ttf": "8f607e942034fde0b0fcca2061266523c100c46362ee646bde68d04408c14045",
    "EBGaramond12-Bold.ttf": "84e30a4f8a26cc1812c8072b01481a1e32cab8a57b5f67bf413f59d60dc86b24",
    "EBGaramond12-Italic.ttf": "b806fed98e9ce81725a464c5aef2ec61cd8dfe994cf903252aeb73680216b7bd",
    "NotoSans-Regular.ttf": "89c3c497f618fdaa0b2d1e98fef93582f28c71debd2c4a8cdf41f190ced2909d",
    "NotoSans-Bold.ttf": "e83493c945848ecd4a9ad0f6d19164541a0d3e23a9c952304a00a46e00272ac5",
}
MASTER_PDF_SHA = "596117e10c028bbe8320a9ae5ab48fb5731f2df6b3d22eacf5a816a03979fbd9"
LETTERS = "ABCDEFGHJKLMNPQRSTUVWXYZ"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def font_report() -> dict[str, Any]:
    """Confronta i file OFL scaricati con le impronte del supervisore."""
    files = []
    for name, pin in PINS.items():
        folder = GARAMOND if name.startswith("EB") else NOTO
        path = folder / name
        if not path.is_file():
            files.append({"name": name, "present": False, "pin_match": False})
            continue
        digest = _sha(path)
        files.append({
            "name": name,
            "present": True,
            "bytes": path.stat().st_size,
            "sha256": digest,
            "pin_match": digest == pin,
        })
    return {
        "status": "FONTS_DECLARED_NOT_THE_PINNED_BINARIES",
        "pin_match": all(item.get("pin_match") for item in files),
        "files": files,
        "sources": {
            "garamond": "https://github.com/octaviopardo/EBGaramond12 OFL 1.1",
            "noto": "https://github.com/notofonts/noto-fonts hinted/ttf/NotoSans OFL",
        },
        "note": "I nomi dei file seguono il renderer. Le impronte non sono quelle del master Linux.",
    }


def render_families(families: Path, out: Path) -> dict[str, Any]:
    """Esegue il renderer fornito, senza cambiarne la geometria."""
    fonts = font_report()
    if not RENDER.is_file() or not fonts["files"] or not all(item.get("present") for item in fonts["files"]):
        return {"ok": False, "reason": "renderer_o_font_assenti", "fonts": fonts, "approved": False}
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable, "-X", "utf8", str(RENDER),
        "--families", str(families),
        "--out", str(out),
        "--garamond", str(GARAMOND),
        "--noto", str(NOTO),
    ]
    done = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    pages = 0
    if done.returncode == 0 and out.is_file():
        import fitz
        with fitz.open(out) as doc:
            pages = len(doc)
    return {
        "ok": done.returncode == 0 and pages == 100,
        "returncode": done.returncode,
        "pages": pages,
        "pdf": str(out),
        "stderr": (done.stderr or "")[-500:],
        "fonts": fonts,
        "pixel_identical_to_master": False,
        "font_pin_match": fonts["pin_match"],
        "status": "DIAGNOSTIC_NOT_EDITORIAL_APPROVAL",
        "approved": False,
        "certified": False,
        "current": False,
    }
