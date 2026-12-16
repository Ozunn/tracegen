"""Comandi collaudo GUI Fase 7 via file (senza LLM; staging only)."""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
CMD = ROOT / "studio" / "data" / "fase7_ui" / "cmd.json"
ACK = ROOT / "studio" / "data" / "fase7_ui" / "ack.json"


def queue_cmd(cmd: str, **extra: Any) -> Path:
    CMD.parent.mkdir(parents=True, exist_ok=True)
    if ACK.is_file():
        ACK.unlink()
    body = {"cmd": cmd, "ts": time.time(), **extra}
    CMD.write_text(json.dumps(body, ensure_ascii=False), encoding="utf-8")
    return CMD


def poll_cmd() -> dict[str, Any]:
    """Consuma un comando se presente; altrimenti idle."""
    if not CMD.is_file():
        return {"ok": True, "idle": True}
    try:
        doc = json.loads(CMD.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "reason": str(exc)}
    try:
        CMD.unlink()
    except OSError:
        pass
    cmd = str(doc.get("cmd") or "").strip()
    out: dict[str, Any] = {"ok": True, "idle": False, "cmd": cmd}
    if cmd == "analizza":
        from studio.services.sanify_service import propose_sanify

        text = str(doc.get("text") or "")
        prop = propose_sanify(text, unit_id=str(doc.get("id") or "gui1"))
        out.update(prop)
        out["cmd"] = "analizza"
    elif cmd == "misura":
        from studio.services import library_review as LR

        lim_raw = doc.get("limit", 0)
        lim = int(lim_raw) if lim_raw is not None else 0
        m = LR.measure_library(
            limit=lim,
            label=str(doc.get("label") or "gui"),
            prefer_defects=bool(doc.get("prefer_defects", True)),
        )
        out.update(m)
        out["cmd"] = "misura"
    elif cmd == "import_p000":
        from studio.services import pilastro_import as PI
        from studio.services import pilastro_report as PR

        path = str(doc.get("path") or "") or str(PI.default_p000_path())
        imp = PI.import_pilastri_staging(
            path, mark_original_ready=False, into_project_aliases=False
        )
        out.update(imp)
        if imp.get("path"):
            out["report"] = PR.report_jsonl(str(imp["path"]))
        out["cmd"] = "import_p000"
    elif cmd == "session_apply":
        from studio.services import sanify_session as SES

        text = str(doc.get("text") or "")
        proposed = str(doc.get("proposed") or text)
        created = SES.create_session(
            [{"id": "gui1", "text": text}], label="ui_cmd"
        )
        sid = str(created.get("session_id") or "")
        SES.approve_rows(
            sid,
            [{"unit_id": "gui1", "decision": "APPROVE", "text": proposed}],
        )
        applied = SES.apply_session(sid)
        out.update(applied)
        out["session_id"] = sid
        out["cmd"] = "session_apply"
    elif cmd == "session_revert":
        from studio.services import sanify_session as SES

        out.update(SES.revert_session(str(doc.get("session_id") or "")))
        out["cmd"] = "session_revert"
    elif cmd == "goto_station":
        out["station"] = int(doc.get("station") or 0)
        out["phrase_id"] = str(doc.get("phrase_id") or "")
        out["cmd"] = "goto_station"
    elif cmd == "preview_proposal":
        # Mostra campione reale dalla sessione misura (08/09), non fixture inventate.
        prop = str(doc.get("proposal") or "").strip().upper()
        text = str(doc.get("text") or "")
        reason = str(doc.get("reason") or "")
        samples = doc.get("samples") if isinstance(doc.get("samples"), dict) else {}
        if not text and prop and isinstance(samples, dict):
            text = str(samples.get(prop) or "")
        out["proposal"] = prop
        out["text"] = text
        out["reason"] = reason
        out["cmd"] = "preview_proposal"
    elif cmd == "fill_raw":
        # Simula incolla utente nel campo Originale (controllo reale).
        out["raw"] = str(doc.get("text") or "")
        out["cmd"] = "fill_raw"
    elif cmd == "show_panel":
        # Mostra dati reali (sorgente/report) nei campi del pannello — non inventa frasi.
        out["raw"] = str(doc.get("raw") or doc.get("text") or "")
        out["proposed"] = str(doc.get("proposed") or "")
        out["action"] = str(doc.get("action") or "INFO")
        out["status"] = str(doc.get("status") or "")
        out["cmd"] = "show_panel"
    elif cmd == "grant_lock":
        from studio.services import library_lock as LL

        pid = str(doc.get("phrase_id") or "")
        out.update(LL.grant_library_lock(pid) if pid else {"ok": False, "reason": "no_id"})
        out["cmd"] = "grant_lock"
        out["phrase_id"] = pid
    else:
        out = {"ok": False, "reason": "unknown_cmd", "cmd": cmd}
    ACK.parent.mkdir(parents=True, exist_ok=True)
    ACK.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    return out


def wait_ack(timeout_s: float = 8.0) -> dict[str, Any]:
    t0 = time.time()
    while time.time() - t0 < timeout_s:
        if ACK.is_file():
            try:
                return json.loads(ACK.read_text(encoding="utf-8"))
            except Exception:  # noqa: BLE001
                pass
        time.sleep(0.2)
    return {"ok": False, "reason": "ack_timeout"}
