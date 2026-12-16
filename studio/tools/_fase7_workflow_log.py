import json
from pathlib import Path

from studio.bridge_ops import pipeline_op

log = []


def step(k, payload=None):
    r = pipeline_op(k, json.dumps(payload or {}))
    keep = (
        "session_id",
        "n",
        "n_accepted",
        "action",
        "proposed_text",
        "by_action",
        "by_proposal",
        "roles",
        "n_thoughts",
        "path",
        "applied",
        "n_applied",
        "ok",
        "reason",
    )
    log.append({"op": k, "summary": {x: r.get(x) for x in keep if x in r}})
    return r


def main() -> int:
    r = step(
        "f7_sanify_propose",
        {"text": "Una pe7sona nel 2026 ascolta le do nne.", "id": "demo"},
    )
    step(
        "f7_sanify_session_create",
        {
            "label": "demo",
            "rows": [{"id": "demo", "text": "Una pe7sona nel 2026 ascolta le do nne."}],
        },
    )
    sid = log[-1]["summary"].get("session_id")
    step(
        "f7_sanify_session_approve",
        {
            "session_id": sid,
            "decisions": [
                {
                    "unit_id": "demo",
                    "decision": "APPROVE",
                    "text": r.get("proposed_text"),
                }
            ],
        },
    )
    step("f7_sanify_session_apply", {"session_id": sid})
    step("f7_review_measure", {"limit": 50, "label": "demo"})
    step("f7_pilastro_import", {"into_project": False})
    step("f7_pilastro_report", {})
    out = Path("studio/out/screens_fase7_rev3/GUI_ACTIONS_LOG.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, "steps": len(log), "out": str(out)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
