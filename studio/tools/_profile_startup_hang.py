"""Profilo tempi avvio (diagnostica hang). Nessuna GUI."""
from __future__ import annotations

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

t0 = time.perf_counter()


def mark(msg: str) -> None:
    print(f"{(time.perf_counter() - t0) * 1000:8.0f} ms  {msg}", flush=True)


def main() -> int:
    mark("start")
    from studio.services.project_store import load_project

    p = load_project()
    nph = len(p.get("phrases") or [])
    mark(f"load_project phrases={nph}")

    from studio.services import exclusion_registry as EX

    keys = EX.active_form_keys()
    mark(f"active_form_keys n={len(keys)}")

    from studio.services.rastrello_cascade import black_keys, invalidate_black_cache

    invalidate_black_cache()
    bk = black_keys()
    mark(f"black_keys n={len(bk)}")

    from studio import bridge_ops as BOP

    boot = BOP.ensure_startup_seed()
    mark(f"ensure_startup_seed ok={bool(boot)}")

    from studio import bridge_ops as BOP2

    st = BOP2.vocab_stats()
    mark(f"vocab_stats remaining={st.get('remaining_n')} black={st.get('blacklist_n')}")

    page = BOP2.vocab_page(
        "", "", limit=80, offset=0, bl_filter="allowed", kind="italian_word"
    )
    mark(f"vocab_page n={len(page.get('rows') or [])} filter_n={page.get('filter_n')}")

    t_bridge = time.perf_counter()
    from studio.bridge import StudioBridge

    mark(f"import StudioBridge +{(time.perf_counter() - t_bridge) * 1000:.0f} ms")
    b = StudioBridge()
    mark("StudioBridge()")
    raw = b.listVocabFiltered("", "", 80, 0, "allowed", "italian_word")
    mark(f"bridge.listVocabFiltered bytes={len(raw)}")

    # Simula carico Libreria: text_hits su tutte le frasi (vecchio hang)
    from studio.services.rastrello_cascade import text_hits

    t_hits = time.perf_counter()
    hit_n = 0
    for row in p.get("phrases") or []:
        if text_hits(str(row.get("text") or ""), bk):
            hit_n += 1
    mark(f"text_hits_all_phrases hit={hit_n} +{(time.perf_counter() - t_hits) * 1000:.0f} ms")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
