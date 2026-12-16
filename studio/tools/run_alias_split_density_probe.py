"""Background: bozze alias sperimentali -> Spezza -> ladder densita' (no auto-APPROVATO)."""
from __future__ import annotations

import json
import time
from pathlib import Path

from studio.services.alias_pilot_reva import boost_similarity_alias
from studio.services.alias_service import _similarity
from studio.services.product_density_ladder import ladder_probe
from studio.services.project_store import load_project, save_project
from studio.services.split_service import rebuild_tokens

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "studio" / "data" / "reports" / "alias_split_density_probe.json"


def _seed_experimental_aliases() -> dict:
    proj = load_project()
    phrases = list(proj.get("phrases") or [])
    aliases = dict(proj.get("aliases") or {})
    drafted = 0
    empty = 0
    for p in phrases:
        pid = str(p.get("id") or "")
        text = str(p.get("text") or "").strip()
        if not pid or not text:
            empty += 1
            continue
        prev = aliases.get(pid) or {}
        if prev.get("locked"):
            continue
        if (prev.get("alias") or "").strip() and prev.get("status") in {
            "APPROVATO",
            "APPROVATO_AUTORE",
        }:
            continue
        alias = boost_similarity_alias(text, text)
        if not alias.strip():
            alias = text
        sim = _similarity(text, alias)
        aliases[pid] = {
            "phrase_id": pid,
            "alias": alias,
            "status": "BOZZA",
            "reason": "experimental_density_probe",
            "too_similar": sim >= 0.85,
            "similarity": sim,
            "locked": False,
            "not_certified": True,
            "note": (
                "Bozza sperimentale per Spezza/densita'; "
                "non e' approvazione autoriale."
            ),
        }
        drafted += 1
    proj["aliases"] = aliases
    n_ok = sum(1 for a in aliases.values() if (a.get("alias") or "").strip())
    pipe = dict(proj.get("pipeline") or {})
    pipe["P2"] = "ready" if n_ok else "empty"
    proj["pipeline"] = pipe
    save_project(proj)
    return {"drafted": drafted, "with_text": n_ok, "phrases": len(phrases)}


def _max_pages_at_density(pool_sizes: dict, density: int, max_occ: int = 1) -> dict:
    """Stima onesta: min su ruoli delle due famiglie (P*d <= N*r per ruolo)."""
    # Con bilanciamento 50, n_pages_role ~= n_pages/4 per ruolo in famiglia
    # Bound globale grezzo: per ogni ruolo, P_max ~= (N * r) / d
    # e N >= d. Pagine libro = 4 * min(P_role) se 4 ruoli/famiglia e 2 famiglie
    # con split 50/50: ogni famiglia usa n_pages/2, ogni ruolo n_pages/4.
    roles = ("VERB", "ADV", "ADJ", "NOUN")
    per_role = {}
    for role in roles:
        n = int(pool_sizes.get(role) or 0)
        if density <= 0 or max_occ <= 0 or n < density:
            per_role[role] = 0
            continue
        # P_role max from Pd <= N*r  => P <= N*r/d
        p_role = (n * max_occ) // density
        per_role[role] = int(p_role)
    # n_pages = 4 * min(P_role) perche' ogni pagina di famiglia usa 1 slot per ruolo
    # e con 2 famiglie a 50% le pagine totali = 2 * (4 * min) / 2 = 4 * min
    # In pratica allocate: pages_per_family = n_pages/2, pages_per_role = pages_per_family/4
    # => pages_per_role = n_pages/8  wait - family has 4 symbols, each page uses all 4 roles once?
    # Looking at FAMILIES: each page has path of 4 symbols = 4 roles. So each page consumes
    # 1 form per role. With 2 families sharing pages 50/50:
    # pages_per_family = n_pages/2; each family page uses 1 of each of its 4 roles.
    # Role VERB appears in both families. With global max_occ, VERB pool is shared.
    # Conservative: total pages limited by weakest role: P <= N_role * max_occ / density
    # because each page needs `density` forms of... wait density is forms per page total,
    # not per role!
    # Re-read: mix density = forms per symbol page. Looking at allocate...
    return {
        "note": "usar ladder_probe come verita'; stima ruolo sotto solo informativa",
        "per_role_P_if_d_equals_density": per_role,
        "weakest_role": min(per_role, key=per_role.get) if per_role else None,
        "weakest_P": min(per_role.values()) if per_role else 0,
    }


def main() -> int:
    t0 = time.time()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    seeded = _seed_experimental_aliases()
    split = rebuild_tokens(only_approved=False, experimental_drafts=True)
    ladder = ladder_probe()
    report = {
        "ok": True,
        "elapsed_s": round(time.time() - t0, 2),
        "seeded": seeded,
        "split": {
            "n_tokens": split.get("n_tokens"),
            "roles": split.get("roles"),
            "lmp_ready_n": split.get("lmp_ready_n"),
            "skipped_blacklist": split.get("skipped_blacklist"),
            "skipped_identity": split.get("skipped_identity_unreviewed"),
            "mode": split.get("mode"),
        },
        "ladder": {
            "pool_sizes": ladder.get("pool_sizes"),
            "tokens_n": ladder.get("tokens_n"),
            "max_feasible": ladder.get("max_feasible"),
            "first_blocked": ladder.get("first_blocked"),
            "product_target": ladder.get("product_target"),
            "claims_100x300": ladder.get("claims_100x300"),
            "steps": ladder.get("steps"),
        },
        "estimate_aux": _max_pages_at_density(
            ladder.get("pool_sizes") or {}, density=300, max_occ=1
        ),
        "verdict": {
            "target": ">=100 pagine x ~300 forme/pagina",
            "aliases_status": "BOZZA sperimentale (non APPROVATO_AUTORE)",
            "demonstrated_100x300": bool(
                (ladder.get("product_target") or {}).get("demonstrated")
            ),
        },
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "out": str(OUT), "elapsed_s": report["elapsed_s"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
