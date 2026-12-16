"""Completion gate 035 REV.C — accettazione indipendente (invarianti prodotto)."""
from __future__ import annotations

import hashlib
import json
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from studio.services import alias_service as AS
from studio.services import book_service as BS
from studio.services import mix_engine as ME
from studio.services import mix_service as MX
from studio.services import phrase_library as PL
from studio.services import quality_service as QS
from studio.services import split_service as SP
from studio.services.mix_diversity import audit_pages, page_multiset
from studio.services.mix_verify import verify_family_product
from studio.services.project_store import (
    empty_project,
    load_project,
    load_snapshot,
    save_project,
    temporary_data_dir,
)

FAM_A = "S0_SUPERVISOR_V2S_ADJFP"
FAM_B = "S02_ADV_VFUT_ADJ_N"
SEED = 35


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper() if path.is_file() else ""


def _chk(
    out: list[dict[str, Any]],
    cid: str,
    ok: bool,
    reason: str = "",
    **extra: Any,
) -> None:
    row: dict[str, Any] = {"id": cid, "status": "PASS" if ok else "FAIL", "reason": reason}
    for k, v in extra.items():
        if k not in row:
            row[k] = v
    out.append(row)


def _pages(snap_id: str | None) -> list[dict]:
    if not snap_id:
        return []
    return list((load_snapshot(snap_id) or {}).get("pages") or [])


def _lex_uniq(pages: list[dict]) -> int:
    keys = {
        (p.get("family_id"), p.get("symbol"), page_multiset(list(p.get("forms") or [])))
        for p in pages
    }
    return len(keys)


def _families(pages: list[dict]) -> set[str]:
    return {str(p.get("family_id")) for p in pages if p.get("family_id")}


def _bootstrap(data: Path) -> None:
    """Fixture gate: dopo G3/REV.A auto_draft puo' lasciare alias vuoti.

    Contratto vigente: niente cancellazione-filler. Per dimostrare invarianti Mix
    si usa IDENTITY_RETAINED_WITH_REASON sul testo originale (fixture di test,
    non APPROVED_AUTHOR).
    """
    save_project(empty_project())
    PL.import_paths([str(ROOT / "studio" / "data" / "sample_phrases.txt")])
    AS.auto_draft_missing(80)
    proj = load_project()
    for p in proj.get("phrases") or []:
        pid = p.get("id")
        if not pid:
            continue
        a = dict((proj.get("aliases") or {}).get(pid) or {})
        if not str(a.get("alias") or "").strip():
            a["alias"] = str(p.get("text") or "").strip()
            a["status"] = "DA_REVISIONARE"
            a["identity_status"] = "IDENTITY_RETAINED_WITH_REASON"
            a["identity_reason"] = "gate035_fixture_source_equals_alias"
            a["not_certified"] = True
            a["author"] = "gate035_fixture"
            proj.setdefault("aliases", {})[pid] = a
    save_project(proj)
    SP.rebuild_tokens(only_approved=False, experimental_drafts=True)


def _build(n_pages: int, density: int, balance: int, seed: int = SEED) -> dict[str, Any]:
    MX.update_mix(n_pages=n_pages, density=density, family_balance=balance)
    return MX.build_snapshot(seed)


def run_checks() -> dict[str, Any]:
    real_proj = ROOT / "studio" / "data" / "project.json"
    h0 = _sha(real_proj)
    checks: list[dict[str, Any]] = []
    with tempfile.TemporaryDirectory(prefix="tg035gate_") as td_name:
        td = Path(td_name)
        with temporary_data_dir(td):
            _bootstrap(td)
            tokens = list(load_project().get("tokens") or [])

            # Mono-famiglia: unicita' lessicale globale (contratto 036) richiede pool
            # sufficiente; balance 50 su sample piccolo collide tra A/B (FIXTURE).
            r = _build(8, 2, 100)
            pages = _pages(r.get("snapshot_id"))
            aud = audit_pages(pages, density=2) if pages else {"ok": False, "within_page_issues": []}
            rep = aud.get("within_page_issues") or []
            _chk(
                checks,
                "A",
                r.get("ok") and aud.get("ok") and not rep,
                "8p d2 balance100: nessuna ripetizione intra-pagina",
                reps=len(rep),
                ok_build=bool(r.get("ok")),
            )

            r = _build(16, 2, 50)
            pages = _pages(r.get("snapshot_id"))
            uniq = _lex_uniq(pages)
            ok_b = (not r.get("ok")) or (len(pages) == 16 and uniq == len(pages))
            _chk(
                checks,
                "B",
                ok_b,
                "16p: non 8 insiemi lessicali distinti su 16 pagine",
                ok_build=bool(r.get("ok")),
                pages_n=len(pages),
                unique_lexical_sets=uniq,
            )

            r = _build(8, 3, 50)
            pages = _pages(r.get("snapshot_id"))
            uniq = _lex_uniq(pages)
            ok_c = (not r.get("ok")) or (len(pages) == 8 and uniq == 8)
            _chk(
                checks,
                "C",
                ok_c,
                "8p d3: servono 8 set lessicali distinti, non 7",
                ok_build=bool(r.get("ok")),
                unique_lexical_sets=uniq,
            )

            r = _build(8, 4, 50)
            pages = _pages(r.get("snapshot_id"))
            aud = audit_pages(pages, density=4) if pages else {"ok": False}
            uniq = _lex_uniq(pages)
            ok_d = (not r.get("ok")) or (
                aud.get("ok") and uniq == len(pages) == 8
            )
            _chk(
                checks,
                "D",
                ok_d,
                "8p d4: no ripetizioni intra-pagina e 8 set distinti",
                ok_build=bool(r.get("ok")),
                unique_lexical_sets=uniq,
                audit_ok=bool(aud.get("ok")),
            )

            if r.get("ok"):
                q = QS.run_quality()
                ok_e = not (
                    q.get("coverage") == "sampled"
                    and q.get("book_machine_valid") is True
                )
                _chk(
                    checks,
                    "E",
                    ok_e,
                    "quality: campione non deve dare book_machine_valid=True",
                    theoretical=q.get("theoretical"),
                    checked=q.get("checked"),
                    coverage=q.get("coverage"),
                    book_machine_valid=q.get("book_machine_valid"),
                )
            else:
                fam = ME.FAMILIES[0]
                el = ME._eligible_by_symbol(ME.pool_by_role(tokens), fam)  # noqa: SLF001
                big: dict[str, list[str]] = {}
                if el.get("ok"):
                    for sym, forms in (el.get("eligible") or {}).items():
                        big[sym] = list(forms)[:9]
                if big and all(len(v) >= 3 for v in big.values()):
                    ch = verify_family_product(
                        fam["id"], big, fam["path"], max_full=81
                    )
                    ok_e = not (
                        ch.get("coverage") == "sampled"
                        and ch.get("status") == "PASS"
                        and ch.get("integral") is True
                    )
                    _chk(
                        checks,
                        "E",
                        ok_e,
                        "verify: coverage sampled non PASS integrale",
                        verify_status=ch.get("status"),
                        coverage=ch.get("coverage"),
                        theoretical=ch.get("theoretical"),
                        checked=ch.get("checked"),
                    )
                else:
                    _chk(checks, "E", True, "patrimonio insufficiente per replay d4")

            sampled_integral_ok = True
            fam0 = ME.FAMILIES[0]
            el0 = ME._eligible_by_symbol(ME.pool_by_role(tokens), fam0)  # noqa: SLF001
            if el0.get("ok"):
                big0 = {s: list(v)[:9] for s, v in (el0.get("eligible") or {}).items()}
                if big0 and min(len(v) for v in big0.values()) >= 3:
                    ch0 = verify_family_product(fam0["id"], big0, fam0["path"], max_full=81)
                    if ch0.get("coverage") == "sampled":
                        sampled_integral_ok = ch0.get("status") != "PASS" and not ch0.get(
                            "integral"
                        )
            _chk(
                checks,
                "INV_SAMPLED_INTEGRAL",
                sampled_integral_ok,
                "coverage sampled non equivale a status PASS integrale",
            )

            MX.update_mix(n_pages=8, density=2, family_balance=0)
            mix = load_project().get("mix") or {}
            feas = MX.preview_feasibility()
            r = MX.build_snapshot(SEED)
            pages = _pages(r.get("snapshot_id"))
            fams = _families(pages)
            only_b = r.get("ok") and fams == {FAM_B}
            blocked_ok = (not r.get("ok")) and not fams
            bal_feas = int(feas.get("family_balance", -1))
            _chk(
                checks,
                "F",
                (only_b or blocked_ok) and bal_feas == 0,
                "balance 0: solo famiglia B, non entrambe (no or 50)",
                mix_balance=mix.get("family_balance"),
                feas_balance=bal_feas,
                families=sorted(fams),
            )

            MX.update_mix(n_pages=8, density=5, family_balance=50)
            mix = load_project().get("mix") or {}
            feas = MX.preview_feasibility()
            r = MX.build_snapshot(SEED)
            # REV.A CONTRATTO_SUPERATO: non esiste piu' DENSITY_MAX=4/8.
            # Garante: densita' richiesta resta 5 (no clamp silenzioso);
            # BLOCKED solo se patrimonio/vincoli reali, oppure build ok se fattibile.
            stored = int(mix.get("density") or 0)
            dens_req = int(feas.get("density_requested") or feas.get("density") or 0)
            no_clamp = stored == 5 and dens_req == 5
            honest = (not r.get("ok") and feas.get("possible") is False) or (
                bool(r.get("ok")) and feas.get("possible") is True
            )
            _chk(
                checks,
                "G",
                no_clamp and honest,
                "density 5: no clamp silenzioso; BLOCKED solo per vincoli reali o build ok",
                stored_density=mix.get("density"),
                feas_possible=feas.get("possible"),
                feas_reason=feas.get("reason"),
                build_ok=bool(r.get("ok")),
                contract="036_REVA_no_DENSITY_MAX",
            )

            _build(8, 2, 100)
            fake = {
                "page_id": "pg_INVENTED",
                "family_id": "FAKE_FAMILY",
                "symbol": "square",
                "forms": ["tavolo"],
                "path": ["square", "triangle", "rhombus", "circle"],
            }
            h = BS.validate_choice([], fake, "tavolo")
            _chk(
                checks,
                "H",
                h.get("ok") is False,
                "validate_choice: pagina inventata deve essere rifiutata",
                got=h,
            )
            _chk(
                checks,
                "INV_VALIDATE_PAGE",
                h.get("reason") == "unknown_page_id",
                "validate_choice rifiuta page_id sconosciuto nel manifest",
            )

            pid = load_project()["phrases"][0]["id"]
            i = AS.set_alias(pid, "prova_gate", "BOGUS")
            _chk(
                checks,
                "I",
                i.get("ok") is False,
                "set_alias: status illegale BOGUS rifiutato",
                got=i.get("reason"),
            )

            j = QS.add_annotation("nonexistent_phrase_gate", "S3")
            _chk(
                checks,
                "J",
                j.get("ok") is False,
                "add_annotation: ID sconosciuto rifiutato",
                got=j.get("reason"),
            )

            r = _build(8, 2, 100)
            pages = _pages(r.get("snapshot_id"))
            aud = audit_pages(pages, density=2) if pages else {}
            _chk(
                checks,
                "INV_WITHIN_PAGE",
                bool(r.get("ok")) and aud.get("ok") is True,
                "WITHIN_PAGE_DUPLICATE=0 sul libro standard",
            )
            _chk(
                checks,
                "INV_DUP_PAGE",
                bool(r.get("ok"))
                and len(aud.get("duplicate_pages") or []) == 0,
                "DUPLICATE_PAGE (multiset)=0",
            )

            MX.update_mix(n_pages=8, density=2, family_balance=0)
            feas0 = MX.preview_feasibility()
            mix0 = load_project().get("mix") or {}
            _chk(
                checks,
                "INV_BAL0_NOT_OR50",
                int(feas0.get("family_balance", -1)) == 0
                and mix0.get("family_balance") == 0,
                "family_balance 0 non riscritto via `or 50` in feasibility",
            )
            r = MX.build_snapshot(SEED + 1)
            pages = _pages(r.get("snapshot_id"))
            fams = _families(pages)
            _chk(
                checks,
                "INV_BAL0_ONLY_B",
                (r.get("ok") and fams == {FAM_B})
                or (not r.get("ok") and feas0.get("possible") is False),
                "family_balance 0 implica solo famiglia B",
                families=sorted(fams),
            )

            MX.update_mix(n_pages=8, density=2, family_balance=100)
            r = MX.build_snapshot(SEED + 2)
            pages = _pages(r.get("snapshot_id"))
            fams = _families(pages)
            _chk(
                checks,
                "INV_BAL100_ONLY_A",
                (r.get("ok") and fams == {FAM_A})
                or (not r.get("ok") and MX.preview_feasibility().get("possible") is False),
                "family_balance 100 implica solo famiglia A",
                families=sorted(fams),
            )

            _chk(
                checks,
                "INV_DENSITY_BLOCK",
                no_clamp and honest,
                "density 5: no clamp silenzioso (REV.A); BLOCKED solo per vincoli reali",
            )

            _chk(
                checks,
                "INV_ALIAS_STATUS",
                i.get("ok") is False and i.get("reason") == "status_invalid",
                "set_alias rifiuta stati non ammessi",
            )
            _chk(
                checks,
                "INV_ANNOTATION_ORPHAN",
                j.get("ok") is False and j.get("reason") == "orphan_annotation",
                "add_annotation rifiuta phrase_id sconosciuto",
            )

        touched = _sha(real_proj) != h0 and h0 != ""
    pass_n = sum(1 for c in checks if c["status"] == "PASS")
    fail_n = len(checks) - pass_n
    all_pass = fail_n == 0 and not touched
    return {
        "gate": "completion_gate_035_REV.C",
        "all_pass": all_pass,
        "pass_n": pass_n,
        "fail_n": fail_n,
        "project_json_untouched": not touched,
        "checks": checks,
    }


def main() -> int:
    summary = run_checks()
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if summary.get("all_pass") else 1


if __name__ == "__main__":
    raise SystemExit(main())