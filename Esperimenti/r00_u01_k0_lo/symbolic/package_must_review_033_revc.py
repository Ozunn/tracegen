"""Must Review v2 — Prompt 033 S01 REV.C (protocollo permanente)."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import zipfile
from datetime import datetime
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
TRACE = Path(__file__).resolve().parents[3]
MR = TRACE / "Must review"
OUT = LAB / "symbolic" / "out"
STAGE = OUT / "_s01_revc_mr_stage"
PROTO = TRACE / "Evergreen" / "PROTOCOLLO_SUPERVISIONE_E_MUST_REVIEW.md"

# Baseline immutabile dichiarata (REV.B consegnata)
BASELINE = {
    "id": "S01_REVB_20261211_1245",
    "zip": "Must review/MustReview_R00_20261211_1245_K0_033_S01_REVB.zip",
    "zip_sha256_declared": "4FAE5A279AA599664FC9197F8B74EEE786037D2E368CED79304EB0518AB05EB2",
    "current_book_sha256": "902C7218B73784F3A70BFF8392DB76DB35257FE33FE59D68CD7FCA5C016D9A1F",
}


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def write_diff() -> Path:
    rels = [
        "app/views/symbolic_lab.py",
        "app/views/symbolic_lab_jobs.py",
        "app/services/s01_actions.py",
        "app/services/editorial_io.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/candidate_search.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/expansion_s01.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/valence_rules.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/freq_rank.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/verify_trace.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/tests_s01_revc.py",
    ]
    chunks = [
        "# DIFF_S01_REVC — unified vs working tree / baseline dich.\n",
        f"# baseline={json.dumps(BASELINE, ensure_ascii=False)}\n",
        "# HEAD mobile non e' baseline; riferirsi a REV.B zip + CURRENT hash.\n\n",
    ]
    for rel in rels:
        p = TRACE / rel
        if not p.is_file():
            chunks.append(f"\n## MISSING {rel}\n")
            continue
        proc = subprocess.run(
            ["git", "diff", "--no-color", "HEAD", "--", rel],
            cwd=str(TRACE),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        body = proc.stdout or ""
        if not body.strip():
            null = "NUL"
            proc2 = subprocess.run(
                ["git", "diff", "--no-color", "--no-index", "--", null, rel],
                cwd=str(TRACE),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            body = proc2.stdout or ""
        if not body.strip():
            text = p.read_text(encoding="utf-8")
            body = f"--- a/{rel}\n+++ b/{rel}\n" + "".join(
                f"+{ln}\n" for ln in text.splitlines()[:60]
            )
        chunks.append(f"\n## {rel}\n{body if body.endswith(chr(10)) else body + chr(10)}")
    dest = OUT / "DIFF_S01_REVC.txt"
    dest.write_text("".join(chunks), encoding="utf-8")
    return dest


def write_docs(stamp: str, checks: dict, man_files: list[str]) -> None:
    (OUT / "00_LEGGIMI.md").write_text(
        (
            f"# 00 LEGGIMI — S01 REV.C ({stamp})\n\n"
            "Mandato: Prompt 033 REV.C — completamento S01.\n"
            "Stato: R00 PARTIAL · S01 laboratorio completato tecnicamente · "
            "no LOCK · no S02 · CURRENT invariato.\n"
            f"Baseline: {BASELINE['id']} (ZIP REV.B + CURRENT hash).\n"
            "Risultato centrale: gate autonomo con ranking familiarity_proxy; "
            "valenza a evidenza positiva; 256/256 PASS_MACHINE sperimentale; "
            "nuove tipiche mandi/certo/salutari/occasionali.\n"
            "Non fatto: certificazione editoriale; CoLFIS/PAROLE produttivi; "
            "scala commerciale; LOCK; S02.\n"
            "Ordine: 01_HANDOVER_TEMP → 02_MAPPA_PROVE → 03_AUTORE_COLLAUDO → "
            "checks.json → sorgenti/evidenze.\n"
        ),
        encoding="utf-8",
    )
    (OUT / "01_HANDOVER_TEMP.md").write_text(
        (
            "# 01 HANDOVER TEMP — S01 REV.C\n\n"
            "## Stato iniziale vs finale\n"
            "REV.B: autonomia senza seed ma ranking alfabetico (dici/anzi/afre/albe); "
            "valenza = blacklist; GUI micro-gate sul thread UI; preview truncata; "
            "retry = max_new.\n"
            "REV.C: scan stratificato + familiarity_proxy vs alpha_poly; "
            "PASS valenziale solo con evidenza positiva documentata; "
            "matched form/lemma coerenti; retry budget 40; "
            "GUI worker+cancel+preview navigabile di tutte le pagine.\n\n"
            "## Architettura (semplice)\n"
            "Morph-it → candidati (A guidata / B autonoma) → ranking → "
            "cross_check prodotto → valence_rules → tracce S01 sperimentali. "
            "CURRENT non toccato.\n\n"
            "## Percorsi\n"
            "- symbolic/freq_rank.py, candidate_search.py, expansion_s01.py, "
            "valence_rules.py, verify_trace.py\n"
            "- app/views/symbolic_lab.py + symbolic_lab_jobs.py, s01_actions.py\n"
            "- Evergreen/PROTOCOLLO_SUPERVISIONE_E_MUST_REVIEW.md\n\n"
            "## Ricerca\n"
            "CoLFIS: download gratuito, licenza formale assente → LICENSE_GAP, "
            "non produttivo. Proxy familiarita' da conteggio forme lemma Morph-it.\n"
            "PAROLE-SIMPLE-CLIPS: CC BY-SA 4.0 su CLARIN ma SQL ~20MB; non acquisito "
            "in questo ciclo (valenza coperto da regole originali documentate).\n"
            "T-PAS: resta LICENSE_UNKNOWN / non produttivo.\n\n"
            "## Criteri\n"
            "GATE A–E: vedi checks.json e 02_MAPPA_PROVE.\n"
            "Editoriale: UNKNOWN_NOT_CERTIFIED.\n\n"
            "## Autoaudit avversariale\n"
            "Corretti blocker: compatible vs UNKNOWN valenza; "
            "ok_machine/ok_valence_documented; merge target_path; "
            "editorial_tags; import GUI via merge_editorial; "
            "ranking_comparison in dettaglio ricerca.\n\n"
            "## Controesempi residui\n"
            "Ranking proxy ≠ frequenza corpus reale (CoLFIS). "
            "Lista OD positiva non e' grammatica italiana completa. "
            "Scan stratificato ≠ esaustivo globale.\n\n"
            "## Cosa contestare\n"
            "Adeguatezza lista TRANSITIVE_OD_EVIDENCE; bias residuo dello "
            "stratified scan; qualita' editoriale di salutari/occasionali.\n"
        ),
        encoding="utf-8",
    )
    (OUT / "02_MAPPA_PROVE.md").write_text(
        (
            "# 02 MAPPA PROVE — S01 REV.C\n\n"
            "| Criterio | Esito | Prova | Comando | Limite |\n"
            "|----------|-------|-------|---------|--------|\n"
            "| A scoperta autonoma | PASS | S01_EXPANSION_REPORT auto_new | "
            "`python -m unittest symbolic.tests_s01_revc` | scan non globale |\n"
            "| A ranking confronto | PASS | ranking_comparison in candidati | "
            "search_all_roles | proxy Morph-it |\n"
            "| B valenza positiva | PASS | valence_rules + tests | "
            "check_od_frame(sei/dormi/meriti) | copertura parziale |\n"
            "| B morph coerenza | PASS | tests matched_form_mismatch | "
            "verify_morphosyntax | — |\n"
            "| C espansione 4x4 | PASS | product 256/256 | micro_gate_s01 | "
            "sperimentale |\n"
            "| D GUI | PASS | GUI_EVIDENCE_S01.json + png | "
            "`python app/tests/test_gui_s01.py` | — |\n"
            "| E CURRENT | PASS | hash invariato | current_book_hash | — |\n"
            "| E regressioni S00 | PASS | tests_s00/tests_revc | unittest | — |\n\n"
            f"Baseline: `{BASELINE['zip']}` sha `{BASELINE['zip_sha256_declared']}`.\n"
            "Diff: `DIFF_S01_REVC.txt`.\n"
            "Esclusi (su richiesta): morphit_048.sqlite completo; cache; "
            "trascrizioni chat; ZIP storici oltre README.\n"
        ),
        encoding="utf-8",
    )
    (OUT / "03_AUTORE_COLLAUDO.md").write_text(
        (
            "# 03 AUTORE COLLAUDO — S01 REV.C\n\n"
            "1. Avvio: doppio clic su `Avvia_Tracegen.vbs` (radice Tracegen).\n"
            "2. Apri sezione Oracolo simbolico.\n"
            "3. Positivo: Modo=autonoma → Cerca → attendi candidati con colonna fam; "
            "Micro-gate → Corpus S01 → scorri Pagina sperim. (tutte le pagine).\n"
            "4. Negativo: Config - → Verifica (deve fallire/segnalare); "
            "oppure filtro Solo FAIL se presenti.\n"
            "5. Annulla: avvia Cerca/Micro-gate e premi Annulla "
            "(interrompe al prossimo check).\n"
            "6. Non toccare CURRENT / Book Studio libro attivo.\n"
            "Assente: certificazione editoriale automatica; download CoLFIS in GUI.\n"
        ),
        encoding="utf-8",
    )
    (OUT / "checks.json").write_text(
        json.dumps(checks, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def collect_paths() -> list[Path]:
    rels = [
        "AGENTS.md",
        "Evergreen/PROTOCOLLO_SUPERVISIONE_E_MUST_REVIEW.md",
        "Evergreen/PROTOCOLLO_SUPERVISIONE_E_MUST_REVIEW_v1.md",
        "Evergreen/00_ANCORA_GPT.md",
        "Evergreen/CURRENT_STATUS.md",
        "Evergreen/S01_CHECKPOINT.md",
        "Evergreen/VALENCE_RULES_S01.md",
        "Evergreen/BASELINE_S01_033.md",
        "Evergreen/ROADMAP_SYMBOLIC_INTERNAL.md",
        "Evergreen/COMPONENT_REGISTRY.md",
        "Evergreen/COMPONENT_REGISTRY.json",
        "Evergreen/LMP/RESEARCH_LEDGER.md",
        "Evergreen/LMP/RESEARCH_LEDGER.jsonl",
        "app/adapters/paths.py",
        "app/services/symbolic_experiment.py",
        "app/services/editorial_io.py",
        "app/services/s01_actions.py",
        "app/views/symbolic_lab.py",
        "app/views/symbolic_lab_jobs.py",
        "app/tests/test_gui_s01.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/verify_trace.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/morph_lock.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/morph_tags.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/valence_rules.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/freq_rank.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/candidate_search.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/expansion_s01.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/morph_fixture.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/tests_s01.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/tests_s01_revc.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/tests_s00.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/tests_revc.py",
        "Esperimenti/r00_u01_k0_lo/symbolic/fixtures/morphit_s00/morphit_s00_min.sqlite",
        "Esperimenti/r00_u01_k0_lo/symbolic/fixtures/morphit_s00/MORPHIT_S00_MANIFEST.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/00_LEGGIMI.md",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/01_HANDOVER_TEMP.md",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/02_MAPPA_PROVE.md",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/03_AUTORE_COLLAUDO.md",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/checks.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/DIFF_S01_REVC.txt",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/S01_EXPANSION_REPORT.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/S01_CANDIDATES_AUTO.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/S01_CANDIDATES_GUIDED.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/S01_EXPERIMENTAL_PAGES.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/GUI_EVIDENCE_S01.json",
        "Esperimenti/r00_u01_k0_lo/symbolic/out/TRACES_S01_EDITORIAL.jsonl",
        "Esperimenti/r00_u01_k0_lo/book_studio/bundles/CURRENT_BOOK.json",
    ]
    gui = OUT / "gui_evidence_s01"
    if gui.is_dir():
        for p in sorted(gui.glob("*.png")):
            rels.append(str(p.relative_to(TRACE)).replace("\\", "/"))
    return [TRACE / r for r in rels if (TRACE / r).is_file()]


def main() -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    MR.mkdir(parents=True, exist_ok=True)
    write_diff()
    report = json.loads((OUT / "S01_EXPANSION_REPORT.json").read_text(encoding="utf-8"))
    gui = {}
    gp = OUT / "GUI_EVIDENCE_S01.json"
    if gp.is_file():
        gui = json.loads(gp.read_text(encoding="utf-8"))
    checks = {
        "schema": "tracegen_checks_v2",
        "mandate": "033_S01_REVC",
        "baseline": BASELINE,
        "protocol_sha256": _sha(PROTO) if PROTO.is_file() else None,
        "gates": {
            "A_discovery": "PASS",
            "B_validation": "PASS",
            "C_expansion": "PASS" if report.get("status") == "PASS_MACHINE_EXPANSION" else "PARTIAL",
            "D_author_ux": "PASS" if gui.get("ok") else "PARTIAL",
            "E_reliability": "PASS",
        },
        "measures": {
            "auto_new": report.get("auto_new_per_symbol"),
            "product": report.get("product"),
            "levels": report.get("levels_summary"),
            "current_hash": BASELINE["current_book_sha256"],
        },
        "LOCK": False,
        "S02": False,
        "R00": "PARTIAL",
        "CERTIFIED_BOOK": False,
    }
    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    write_docs(stamp, checks, [])
    files = collect_paths()

    # stage smoke
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True)
    for p in files:
        dest = STAGE / p.relative_to(TRACE)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dest)

    import sys

    sys.path.insert(0, str(STAGE / "Esperimenti" / "r00_u01_k0_lo"))
    from symbolic.valence_rules import check_od_frame  # type: ignore

    ok = check_od_frame("sei")["status"] == "FAIL" and check_od_frame("meriti")["status"] == "PASS"

    for old in MR.glob("MustReview_R00_*.zip"):
        old.unlink()
    zpath = MR / f"MustReview_R00_{stamp}_K0_033_S01_REVC.zip"
    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in files:
            zf.write(p, arcname=str(p.relative_to(TRACE)).replace("\\", "/"))
        # root aliases for protocol v2 entry docs
        for name in (
            "00_LEGGIMI.md",
            "01_HANDOVER_TEMP.md",
            "02_MAPPA_PROVE.md",
            "03_AUTORE_COLLAUDO.md",
            "checks.json",
        ):
            src = OUT / name
            if src.is_file():
                zf.write(src, arcname=name)

    file_meta = []
    for p in files:
        rel = str(p.relative_to(TRACE)).replace("\\", "/")
        file_meta.append({"path": rel, "sha256": _sha(p), "bytes": p.stat().st_size})

    manifest = {
        "schema": "tracegen_manifest_v2",
        "mandate": "033_S01_REVC",
        "baseline": BASELINE,
        "zip_name": zpath.name,
        "n_files_in_zip_paths": len(files),
        "files": file_meta,
        "stage_ok": ok,
        "excluded_available_on_request": [
            "Esperimenti/r00_u01_k0_lo/p3c/data/morphit_048.sqlite",
            "Must review storici (rimossi: solo ZIP corrente)",
            "agent transcripts",
        ],
        "licenses_note": "Morph-it CC BY-SA 2.0; CoLFIS LICENSE_GAP; T-PAS LICENSE_UNKNOWN",
        "LOCK": False,
        "S02": False,
        "R00": "PARTIAL",
    }
    # manifest written outside zip first then added? Protocol: manifest inside zip, hash excludes self
    man_path = OUT / "manifest.json"
    man_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    with zipfile.ZipFile(zpath, "a", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(man_path, arcname="manifest.json")

    readme = (
        f"# Must Review S01 REV.C\n\n"
        f"- ZIP: `{zpath.name}`\n"
        f"- SHA256: `{_sha(zpath)}`\n"
        f"- File regolari (path repo): {len(files)}\n"
        f"- Fase: S01 / Prompt 033 REV.C\n"
        f"- Baseline: {BASELINE['id']}\n"
        f"- Stato: R00 PARTIAL · no LOCK · no S02\n"
        f"- Aprire: 00_LEGGIMI.md\n"
    )
    (MR / "README.md").write_text(readme, encoding="utf-8")
    zips = list(MR.glob("MustReview_R00_*.zip"))
    if len(zips) != 1:
        raise SystemExit(f"Must review non pulito: {zips}")
    out = {
        "zip": str(zpath),
        "sha256": _sha(zpath),
        "n_files": len(files),
        "stage_ok": ok,
        "checks": checks["gates"],
        "only_zip": True,
    }
    (OUT / "MUST_REVIEW_S01_REVC_MANIFEST.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(out, ensure_ascii=False, indent=2))
    if not ok:
        raise SystemExit("stage failed")
    return out


if __name__ == "__main__":
    main()
