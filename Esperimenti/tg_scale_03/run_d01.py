"""D01: misura la pagina e stampa il dominio gia' verificato, se ci sta."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from studio.services.oracle_24_render import GARAMOND, NOTO, RENDER
from studio.services.page_fit import choice_fit, text_fit
from studio.services.pack_intake import load_pack
from studio.services.scale_diagnostic import publish, render
from studio.services.scale_domain import LETTERS, empty_families, place_door
from studio.services.scale_job_check import RULES_VERSION
from studio.services.scale_measures import density
from studio.services.scale_search import grow_verified

OUT = ROOT / "Esperimenti" / "tg_scale_03"
PACK1 = ROOT / "Evergreen" / "archive_must_review" / "ingresso_smistato" / "TRACEGEN_PACK_001_1000.zip"
PACK2 = ROOT / "Must review" / "da smistare" / "TRACEGEN_PACK_002_1100.zip"
DIAG = ROOT / "Esperimenti" / "alias_b001_01" / "prova_positiva" / "replay" / "render_diagnostic.py"
TOKENS = ("fxalfa", "fxbeta", "fxgamma", "fxdelta", "fxeps", "fxzeta")
MIX = (1, 1, 3, 3, 3, 3, 3, 4, 4, 4, 5, 6)


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _bank(count: int) -> list[str]:
    rows = []
    for index in range(count):
        words = MIX[index % len(MIX)]
        rows.append(" ".join(TOKENS[i % len(TOKENS)] for i in range(words)) + f" {index + 1}")
    return rows


def _families(count: int) -> list[dict]:
    bank = _bank(count)
    return [{"letter": letter, "banks": [list(bank), list(bank), list(bank)]} for letter in LETTERS]


def _official(folder: Path, families: list[dict]) -> dict:
    folder.mkdir(parents=True, exist_ok=True)
    src = folder / "families.json"
    src.write_text(json.dumps(families, ensure_ascii=False), encoding="utf-8")
    out = folder / "fixture.pdf"
    done = subprocess.run(
        [sys.executable, "-X", "utf8", str(RENDER), "--families", str(src), "--out", str(out),
         "--garamond", str(GARAMOND), "--noto", str(NOTO), "--seed", "16012026"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    return {"ok": done.returncode == 0 and out.is_file(), "pdf": str(out), "detail": (done.stderr or done.stdout or "")[-400:]}


def _audit(pdf: Path, manifest_path: Path) -> dict:
    import fitz
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    doc = fitz.open(pdf)
    problems = []
    if doc.page_count != 100:
        problems.append(f"pagine_{doc.page_count}")
    width, height = doc[0].rect.width, doc[0].rect.height
    if abs(width - 419.53) > 0.2 or abs(height - 595.28) > 0.2:
        problems.append("formato")
    links = 0
    for row in manifest:
        if row.get("kind") != "text":
            continue
        page_no = int(row["page"])
        left = 35 if page_no % 2 else 25
        right = width - (25 if page_no % 2 else 35)
        occupied: list[tuple[float, float, float]] = []
        for rec in row.get("records") or []:
            x = float(rec["x"])
            end = x + float(rec["label_width"]) + float(rec["text_width"])
            y = float(rec["y"])
            if x < left - 0.6 or end > right + 0.6:
                problems.append(f"margine_p{page_no}")
            if y < 52:
                problems.append(f"piede_p{page_no}")
            occupied.append((y, x, end))
        occupied.sort()
        for index in range(1, len(occupied)):
            if abs(occupied[index][0] - occupied[index - 1][0]) < 0.2 and occupied[index][1] < occupied[index - 1][2] - 0.2:
                problems.append(f"collisione_p{page_no}")
                break
        links += len(doc[page_no - 1].get_links())
    doc.close()
    if links == 0:
        problems.append("link_assenti")
    return {"ok": not problems, "problems": problems[:12], "links": links, "pages": 100}


def _thoughts() -> list[dict]:
    loaded = load_pack(PACK1)
    rows = []
    for row in loaded["rows"]:
        parts = [str(part) for part in row["parts"]]
        if " ".join(parts) == str(row["text"]):
            rows.append({"id": row["id"], "origin": str(row["origin_family_id"]), "text": str(row["text"]), "fragments": parts, "intent": row["intent"]})
    return rows


def _pack2() -> dict:
    raw_zip = PACK2.read_bytes()
    archive = zipfile.ZipFile(PACK2)
    name = next(info.filename for info in archive.infolist() if info.filename.endswith(".json") and "verifica" not in info.filename)
    raw = archive.read(name)
    data = json.loads(raw.decode("utf-8"))
    rows = data.get("candidates") or []
    return {
        "zip_sha256": hashlib.sha256(raw_zip).hexdigest(),
        "json_sha256": hashlib.sha256(raw).hexdigest(),
        "json_name": name,
        "schema": data.get("schema"),
        "rows": len(rows),
        "imported": False,
        "reader_hardcoded_pack_001": True,
    }


def _take(pool: list[dict], widths: tuple[int, ...]) -> tuple[list[list[str]] | None, list[dict]]:
    for width in widths:
        domain = grow_verified(pool, width, repairs=24, max_paths=125000)
        banks = domain.get("banks") or [[], [], []]
        usable = bool(domain.get("verified")) and all(len(bank) >= 3 for bank in banks)
        if usable and all(text_fit(bank)["ok"] for bank in banks):
            used = {part for bank in banks for part in bank}
            left = [row for row in pool if not any(part in used for part in row["fragments"])]
            return banks, left
    return None, pool


def _fill(rows: list[dict], widths: tuple[int, ...]) -> list[list[list[str]]]:
    pool = list(rows)
    found = []
    for _ in range(24):
        banks, pool = _take(pool, widths)
        if not banks:
            break
        found.append(banks)
    return found


def main() -> int:
    started = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    report: dict = {"pack_002": _pack2(), "fixture": {}, "choice": {}}
    for count in (20, 50, 80, 100):
        bank = _bank(count)
        report["fixture"][str(count)] = text_fit(bank)
        report["choice"][str(count)] = choice_fit(count)
        if report["fixture"][str(count)]["ok"] and report["choice"][str(count)]["ok"]:
            made = _official(OUT / "fixture" / str(count), _families(count))
            report["fixture"][str(count)]["renderer"] = made["ok"]
            report["fixture"][str(count)]["detail"] = made["detail"].split("fixture.pdf")[-1].strip()
            if made["ok"]:
                checked = _audit(Path(made["pdf"]), OUT / "fixture" / str(count) / "page_manifest.json")
                report["fixture"][str(count)]["audit"] = checked
        else:
            report["fixture"][str(count)]["renderer"] = False
    wide = "x" * 400
    report["too_wide"] = text_fit([wide])
    thoughts = _thoughts()
    domain = grow_verified(thoughts, 50, repairs=8, max_paths=125000)
    banks = domain.get("banks") or [[], [], []]
    report["domain_50"] = {
        "verified": bool(domain.get("verified")),
        "paths": domain.get("paths"),
        "sizes": [len(bank) for bank in banks],
        "fit": [text_fit(bank) for bank in banks],
    }
    if domain.get("verified") and all(item["ok"] for item in report["domain_50"]["fit"]):
        official = _official(OUT / "prova_geometrica_50", [{"letter": letter, "banks": banks} for letter in LETTERS])
        report["domain_50"]["official_renderer"] = official["ok"]
        report["domain_50"]["official_detail"] = official["detail"].split("fixture.pdf")[-1].strip()
    layouts = {
        "porte_grandi": _fill(thoughts, (50, 20, 10, 3)),
        "porte_sparse": _fill(thoughts, (20, 10, 3)),
    }
    scored = []
    for name, doors in layouts.items():
        families = empty_families()
        for index, door_banks in enumerate(doors):
            place_door(families, families[index]["letter"], door_banks)
        counts = density(families)
        scored.append((counts["words_printed"], name, doors, counts))
    scored.sort(reverse=True)
    _words, chosen_name, doors, counts = scored[0]
    families = empty_families()
    for index, door_banks in enumerate(doors):
        place_door(families, families[index]["letter"], door_banks)
    report["layouts"] = {name: {"doors": len(found), "words": words} for words, name, found, _counts in scored}
    report["book"] = {
        "layout": chosen_name,
        "doors": len(doors),
        "words_printed": counts["words_printed"],
        "words_per_text_page": counts["words_per_text_page"],
        "forms_mean": counts["forms_mean"],
        "distinct_fragments": counts["distinct_fragments"],
        "fragments_per_position": counts["fragments_per_position"],
        "previous_words": 905,
        "keeps_previous_best": counts["words_printed"] >= 905,
        "page_ceiling_measured": 100,
    }
    (OUT / "evidence").mkdir(exist_ok=True)
    (OUT / "evidence" / "geometria.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    if report["book"]["keeps_previous_best"]:
        cover = f"DIAGNOSTICO · {len(doors)} porte di lavoro · non ammesso"
        gesture = "Pagine misurate col renderer ufficiale. Nessuna frase e' ammessa."
        made = render(
            OUT / "job", families, cover, gesture,
            pdf_name="Oracolo_TG_SCALE_03_DIAGNOSTICO.pdf",
            title="L’Oracolo delle tracce — TG-SCALE-03 · DIAGNOSTICO",
        )
        if not made.get("ok"):
            print(json.dumps(made, ensure_ascii=False))
            return 1
        pdf_sha = _sha(Path(made["pdf"]))
        snapshot = {
            "schema": "tracegen_tg_scale_03_snapshot_v1",
            "snapshot_id": hashlib.sha256(pdf_sha.encode()).hexdigest()[:32],
            "mode": "TG_SCALE_03_DIAGNOSTICO",
            "footer": "Prova diagnostica TG-SCALE-03, non versione ufficiale.",
            "diagnostic": True,
            "production_allowed": False,
            "certified": False,
            "current": False,
            "author": "ASSENTE",
            "gpt": "ASSENTE",
            "admitted": 0,
            "rules_version": RULES_VERSION,
            "input_sha256": _sha(PACK1),
            "pdf_sha256": pdf_sha,
            "domains": [{"letter": families[index]["letter"], "sizes": [len(bank) for bank in door]} for index, door in enumerate(doors)],
        }
        (OUT / "job" / "snapshot.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=2), encoding="utf-8")
        publish(OUT / "job", snapshot, pdf_name="Oracolo_TG_SCALE_03_DIAGNOSTICO.pdf")
        report["book"]["pdf_sha256"] = pdf_sha
        report["book"]["snapshot_id"] = snapshot["snapshot_id"]
    report["seconds"] = round(time.time() - started, 1)
    (OUT / "evidence" / "geometria.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"fixture": {k: {"ok": v.get("ok"), "lines": v.get("lines"), "renderer": v.get("renderer"), "audit": (v.get("audit") or {}).get("ok")} for k, v in report["fixture"].items()}, "domain": report["domain_50"]["sizes"], "book": report["book"], "seconds": report["seconds"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
